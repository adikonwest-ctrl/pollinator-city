from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any, Callable

from .mock import MOCK_PLANTS, mock_corridors, mock_hexes, mock_sites
from .simulate import simulate_sites

logger = logging.getLogger(__name__)


def _as_float(value: Any, default: float | None = 0.0) -> float | None:
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _parse_bool(value: Any, default: bool = False) -> bool:
    """Разбирает логическое значение из любого разумного типа (bool, число, строка)."""
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return value != 0
    if isinstance(value, str):
        return value.strip().lower() in {"1", "true", "yes", "y", "да", "+"}
    return default


def _normalize_hex_properties(properties: dict[str, Any]) -> dict[str, Any]:
    """Приводит score и factors к числам — чтобы фронт не падал на строках от Ч1."""
    result = dict(properties)
    score = _as_float(properties.get("score"), None)
    if score is not None:
        result["score"] = round(max(0.0, min(100.0, score)), 3)
    factors = properties.get("factors")
    if isinstance(factors, dict):
        result["factors"] = {
            str(key): (_as_float(value, 0.0) or 0.0)
            for key, value in factors.items()
        }
    return result


def _normalize_site(raw: Any) -> dict[str, Any] | None:
    if not isinstance(raw, dict):
        return None

    site_id = raw.get("id")
    name = raw.get("name")
    centroid = raw.get("centroid")

    if not isinstance(site_id, str) or not site_id.strip():
        return None
    if not isinstance(name, str) or not name.strip():
        return None
    if not isinstance(centroid, (list, tuple)) or len(centroid) != 2:
        return None

    lng = _as_float(centroid[0], None)
    lat = _as_float(centroid[1], None)
    if lng is None or lat is None:
        return None
    if not (-180 <= lng <= 180 and -90 <= lat <= 90):
        return None

    raw_factors = raw.get("factors")
    factors: dict[str, float] = {}
    if isinstance(raw_factors, dict):
        for key, value in raw_factors.items():
            if isinstance(key, str):
                number = _as_float(value, None)
                if number is not None:
                    factors[key] = number

    raw_impact = raw.get("impact")
    impact: dict[str, float | int] = {}
    if isinstance(raw_impact, dict):
        impact = {
            "trees": int(_as_float(raw_impact.get("trees"), 0) or 0),
            "co2_kg_year": _as_float(raw_impact.get("co2_kg_year"), 0) or 0,
            "cooling_c": _as_float(raw_impact.get("cooling_c"), 0) or 0,
            "pollinator_index": _as_float(
                raw_impact.get("pollinator_index"), 0
            ) or 0,
        }

    raw_plants = raw.get("plants")
    plants: list[dict[str, Any]] = []
    if isinstance(raw_plants, list):
        for ref in raw_plants:
            if isinstance(ref, dict) and isinstance(ref.get("id"), str):
                plants.append(
                    {
                        "id": ref["id"],
                        "share": _as_float(ref.get("share"), 0) or 0,
                    }
                )

    return {
        **raw,
        "id": site_id,
        "name": name,
        "district": raw.get("district") if isinstance(raw.get("district"), str) else None,
        "centroid": [lng, lat],
        "area_m2": _as_float(raw.get("area_m2"), 0) or 0,
        "score": max(0.0, min(100.0, _as_float(raw.get("score"), 0) or 0)),
        "factors": factors,
        "description": raw.get("description")
        if isinstance(raw.get("description"), str)
        else "",
        "plants": plants,
        "cost_kzt": int(_as_float(raw.get("cost_kzt"), 0) or 0),
        "plants_count": int(_as_float(raw.get("plants_count"), 0) or 0),
        "impact": {
            "trees": int(impact.get("trees", 0)),
            "co2_kg_year": float(impact.get("co2_kg_year", 0)),
            "cooling_c": float(impact.get("cooling_c", 0)),
            "pollinator_index": float(impact.get("pollinator_index", 0)),
        },
    }


def _normalize_plant(raw: Any) -> dict[str, Any] | None:
    if not isinstance(raw, dict):
        return None
    plant_id = raw.get("id")
    name = raw.get("name")
    if not isinstance(plant_id, str) or not plant_id.strip():
        return None
    if not isinstance(name, str) or not name.strip():
        return None

    months: list[int] = []
    raw_months = raw.get("bloom_months")
    if isinstance(raw_months, list):
        for month in raw_months:
            number = _as_float(month, None)
            if number is not None and 1 <= number <= 12:
                months.append(int(number))

    return {
        **raw,
        "id": plant_id,
        "name": name,
        "type": raw.get("type") if isinstance(raw.get("type"), str) else "",
        "bloom_months": sorted(set(months)),
        "water_need": raw.get("water_need")
        if isinstance(raw.get("water_need"), str)
        else "",
        "native": _parse_bool(raw.get("native")),
        "pollinator_value": _as_float(raw.get("pollinator_value"), 0) or 0,
    }


class DataStore:
    """Хранилище данных.

    Если в backend/data лежат реальные файлы Ч1 — используем их.
    Если нет — поднимаем mock, чтобы фронтенд не ждал.
    """

    def __init__(self, data_dir: Path) -> None:
        self.data_dir = data_dir
        self.warnings: list[str] = []
        self.sources: dict[str, str] = {}

        self.hexes = self._load_geojson("hexes.geojson", mock_hexes, "grid")
        self.sites = self._load_sites()
        self.plants = self._load_plants()
        self.corridors = self._load_geojson(
            "corridors.geojson", lambda: mock_corridors(self.sites), "corridors"
        )
        self._sites_by_id = {
            site["id"]: site
            for site in self.sites
            if isinstance(site, dict) and "id" in site
        }

    @property
    def source(self) -> str:
        values = set(self.sources.values())
        if not values:
            return "mock"
        if values == {"real"}:
            return "real"
        if values == {"mock"}:
            return "mock"
        return "mixed"

    def _load_json(self, filename: str) -> Any | None:
        path = self.data_dir / filename
        if not path.exists():
            return None
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception as exc:  # noqa: BLE001
            message = f"{filename}: не удалось прочитать JSON ({exc})"
            logger.warning(message)
            self.warnings.append(message)
            return None

    def _load_geojson(
        self,
        filename: str,
        fallback: Callable[[], dict[str, Any]],
        source_key: str,
    ) -> dict[str, Any]:
        data = self._load_json(filename)
        if isinstance(data, dict):
            features = data.get("features")
            if (
                data.get("type") == "FeatureCollection"
                and isinstance(features, list)
                and features
                and all(
                    isinstance(feature, dict)
                    and isinstance(feature.get("geometry"), dict)
                    and isinstance(feature.get("properties"), dict)
                    for feature in features
                )
            ):
                if source_key == "grid":
                    for feature in features:
                        properties = feature.get("properties")
                        if isinstance(properties, dict):
                            feature["properties"] = _normalize_hex_properties(properties)
                self.sources[source_key] = "real"
                return data

            message = (
                f"{filename}: ожидался непустой FeatureCollection, "
                "где у каждого feature есть geometry и properties"
            )
            logger.warning(message)
            self.warnings.append(message)

        self.sources[source_key] = "mock"
        return fallback()

    def _load_sites(self) -> list[dict[str, Any]]:
        data = self._load_json("sites.json")
        if isinstance(data, dict) and isinstance(data.get("sites"), list):
            data = data["sites"]

        if isinstance(data, list) and data:
            sites: list[dict[str, Any]] = []
            skipped = 0
            for item in data:
                site = _normalize_site(item)
                if site is None:
                    skipped += 1
                else:
                    sites.append(site)

            if sites:
                self.sources["sites"] = "real"
                if skipped:
                    message = (
                        f"sites.json: пропущено {skipped} участков с неверным форматом"
                    )
                    logger.warning(message)
                    self.warnings.append(message)
                return sites

        if data is not None:
            message = "sites.json: не найдено ни одного корректного участка"
            logger.warning(message)
            self.warnings.append(message)

        self.sources["sites"] = "mock"
        return mock_sites()

    def _load_plants(self) -> list[dict[str, Any]]:
        data = self._load_json("plants.json")
        if isinstance(data, dict) and isinstance(data.get("plants"), list):
            data = data["plants"]

        if isinstance(data, list) and data:
            plants: list[dict[str, Any]] = []
            skipped = 0
            for item in data:
                plant = _normalize_plant(item)
                if plant is None:
                    skipped += 1
                else:
                    plants.append(plant)

            if plants:
                self.sources["plants"] = "real"
                if skipped:
                    message = (
                        f"plants.json: пропущено {skipped} растений с неверным форматом"
                    )
                    logger.warning(message)
                    self.warnings.append(message)
                return plants

        if data is not None:
            message = "plants.json: не найдено ни одного корректного растения"
            logger.warning(message)
            self.warnings.append(message)

        self.sources["plants"] = "mock"
        return MOCK_PLANTS

    def get_site(self, site_id: str) -> dict[str, Any] | None:
        return self._sites_by_id.get(site_id)

    def get_site_plants(self, site_id: str) -> list[dict[str, Any]] | None:
        site = self.get_site(site_id)
        if site is None:
            return None

        catalog = {plant["id"]: plant for plant in self.plants}
        result: list[dict[str, Any]] = []
        for ref in site.get("plants", []):
            if not isinstance(ref, dict):
                continue
            plant = catalog.get(ref.get("id"))
            if plant is None:
                continue
            result.append({**plant, "share": ref.get("share", 0)})
        return result

    def filter_plants(
        self,
        query: str | None = None,
        plant_type: str | None = None,
        water_need: str | None = None,
        native: bool | None = None,
        month: int | None = None,
    ) -> list[dict[str, Any]]:
        result: list[dict[str, Any]] = []
        text = query.lower() if query else None

        for plant in self.plants:
            if plant_type and plant.get("type") != plant_type:
                continue
            if water_need and plant.get("water_need") != water_need:
                continue
            if native is not None and bool(plant.get("native")) != native:
                continue
            months = plant.get("bloom_months") or []
            if month is not None and month not in months:
                continue
            if text:
                haystack = f"{plant.get('name', '')} {plant.get('latin', '')}".lower()
                if text not in haystack:
                    continue
            result.append(plant)

        return result

    def simulate(self, site_ids: list[str]) -> dict[str, Any]:
        return simulate_sites(self.sites, site_ids)
