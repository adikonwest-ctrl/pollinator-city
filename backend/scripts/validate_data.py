from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

REQUIRED_FACTORS = {
    "green_gap",
    "connectivity",
    "water",
    "vacant",
    "people",
    "barrier",
}
REQUIRED_SITE_FIELDS = {
    "id",
    "name",
    "centroid",
    "area_m2",
    "score",
    "factors",
    "plants",
    "cost_kzt",
    "plants_count",
    "impact",
}


def load_json(path: Path, errors: list[str]) -> Any | None:
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001
        errors.append(f"{path.name}: не читается JSON ({exc})")
        return None


def is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def check_hexes(data: Any, errors: list[str]) -> None:
    if not isinstance(data, dict) or data.get("type") != "FeatureCollection":
        errors.append("hexes.geojson: ожидался FeatureCollection")
        return
    features = data.get("features")
    if not isinstance(features, list) or not features:
        errors.append("hexes.geojson: пустой список features")
        return

    for index, feature in enumerate(features[:5]):
        if not isinstance(feature, dict):
            errors.append(f"hexes.geojson: feature #{index} не объект")
            continue
        geometry = feature.get("geometry")
        if not isinstance(geometry, dict) or geometry.get("type") not in {
            "Polygon",
            "MultiPolygon",
        }:
            errors.append(f"hexes.geojson: feature #{index} без Polygon")
        properties = feature.get("properties")
        if not isinstance(properties, dict):
            errors.append(f"hexes.geojson: feature #{index} без properties")
            continue
        if not isinstance(properties.get("h3"), str):
            errors.append(f"hexes.geojson: feature #{index} без h3")
        score = properties.get("score")
        if not is_number(score) or not 0 <= float(score) <= 100:
            errors.append(f"hexes.geojson: feature #{index} score вне 0..100")
        factors = properties.get("factors")
        if not isinstance(factors, dict):
            errors.append(f"hexes.geojson: feature #{index} без factors")
        else:
            missing = REQUIRED_FACTORS - set(factors)
            if missing:
                errors.append(
                    f"hexes.geojson: feature #{index} нет факторов {sorted(missing)}"
                )


def check_sites(data: Any, errors: list[str]) -> None:
    if isinstance(data, dict):
        data = data.get("sites")
    if not isinstance(data, list) or not data:
        errors.append("sites.json: ожидался непустой список участков")
        return

    for index, site in enumerate(data):
        if not isinstance(site, dict):
            errors.append(f"sites.json: участок #{index} не объект")
            continue
        missing = REQUIRED_SITE_FIELDS - set(site)
        if missing:
            errors.append(
                f"sites.json: участок #{index} нет полей {sorted(missing)}"
            )
        centroid = site.get("centroid")
        if (
            not isinstance(centroid, list)
            or len(centroid) != 2
            or not all(is_number(value) for value in centroid)
        ):
            errors.append(f"sites.json: участок #{index} centroid не [lng, lat]")
        else:
            lng, lat = centroid
            if not (-180 <= lng <= 180 and -90 <= lat <= 90):
                errors.append(f"sites.json: участок #{index} координаты вне диапазона")
        score = site.get("score")
        if not is_number(score) or not 0 <= float(score) <= 100:
            errors.append(f"sites.json: участок #{index} score вне 0..100")
        impact = site.get("impact")
        if not isinstance(impact, dict):
            errors.append(f"sites.json: участок #{index} impact не объект")


def check_corridors(data: Any, errors: list[str]) -> None:
    if not isinstance(data, dict) or data.get("type") != "FeatureCollection":
        errors.append("corridors.geojson: ожидался FeatureCollection")
        return
    features = data.get("features")
    if not isinstance(features, list) or not features:
        errors.append("corridors.geojson: пустой список features")
        return
    for index, feature in enumerate(features):
        geometry = feature.get("geometry") if isinstance(feature, dict) else None
        if not isinstance(geometry, dict) or geometry.get("type") != "LineString":
            errors.append(f"corridors.geojson: feature #{index} не LineString")


def check_plants(data: Any, errors: list[str]) -> None:
    if isinstance(data, dict):
        data = data.get("plants")
    if not isinstance(data, list) or not data:
        errors.append("plants.json: ожидался непустой список растений")
        return
    for index, plant in enumerate(data):
        if not isinstance(plant, dict):
            errors.append(f"plants.json: растение #{index} не объект")
            continue
        if not isinstance(plant.get("id"), str):
            errors.append(f"plants.json: растение #{index} без id")
        if not isinstance(plant.get("name"), str):
            errors.append(f"plants.json: растение #{index} без name")
        months = plant.get("bloom_months")
        if not isinstance(months, list) or not all(
            isinstance(month, int) and 1 <= month <= 12 for month in months
        ):
            errors.append(f"plants.json: растение #{index} bloom_months вне 1..12")


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    data_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("data")
    print(f"Проверка данных: {data_dir.resolve()}")

    errors: list[str] = []
    files = {
        "hexes.geojson": check_hexes,
        "sites.json": check_sites,
        "corridors.geojson": check_corridors,
        "plants.json": check_plants,
    }

    found = 0
    for filename, checker in files.items():
        data = load_json(data_dir / filename, errors)
        if data is None:
            print(f"WARN  {filename}: нет файла, backend возьмёт mock")
            continue
        found += 1
        checker(data, errors)
        print(f"CHECK {filename}")

    if not found:
        print("ИТОГ: реальных файлов нет, backend будет работать на mock.")
    if errors:
        print("\nОШИБКИ:")
        for error in errors:
            print(f"  - {error}")
        print(f"\nИТОГ: {len(errors)} ошибок. Исправь до деплоя.")
        return 1

    print("\nИТОГ: ошибок нет. Данные можно класть в backend/data и перезапускать API.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
