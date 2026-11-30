from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any, Callable

from .mock import MOCK_PLANTS, mock_corridors, mock_hexes, mock_sites
from .simulate import simulate_sites

logger = logging.getLogger(__name__)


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
            site["id"]: site for site in self.sites if isinstance(site, dict) and "id" in site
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
            if data.get("type") == "FeatureCollection" and isinstance(
                data.get("features"), list
            ):
                self.sources[source_key] = "real"
                return data
            message = f"{filename}: ожидался GeoJSON FeatureCollection"
            logger.warning(message)
            self.warnings.append(message)

        self.sources[source_key] = "mock"
        return fallback()

    def _load_sites(self) -> list[dict[str, Any]]:
        data = self._load_json("sites.json")
        if isinstance(data, dict) and isinstance(data.get("sites"), list):
            data = data["sites"]
        if isinstance(data, list) and all(isinstance(item, dict) for item in data):
            self.sources["sites"] = "real"
            return data

        if data is not None:
            message = "sites.json: ожидался список участков или объект с ключом sites"
            logger.warning(message)
            self.warnings.append(message)

        self.sources["sites"] = "mock"
        return mock_sites()

    def _load_plants(self) -> list[dict[str, Any]]:
        data = self._load_json("plants.json")
        if isinstance(data, dict) and isinstance(data.get("plants"), list):
            data = data["plants"]
        if isinstance(data, list) and all(isinstance(item, dict) for item in data):
            self.sources["plants"] = "real"
            return data

        if data is not None:
            message = "plants.json: ожидался список растений"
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
            if month is not None and month not in plant.get("bloom_months", []):
                continue
            if text:
                haystack = f"{plant.get('name', '')} {plant.get('latin', '')}".lower()
                if text not in haystack:
                    continue
            result.append(plant)

        return result

    def simulate(self, site_ids: list[str]) -> dict[str, Any]:
        return simulate_sites(self.sites, site_ids)
