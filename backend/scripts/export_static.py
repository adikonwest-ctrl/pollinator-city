"""Экспорт mock-данных в статические JSON для GitHub Pages-версии.

Работает без внешних зависимостей (только stdlib + app.store).
Запуск из backend/:
    python scripts/export_static.py

Пишет в <repo>/site/data/*.json те же данные, что отдаёт API,
чтобы статичная демка и бэкенд показывали одинаковые цифры.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.config import CITY_CENTER_LAT, CITY_CENTER_LNG, CITY_NAME, CITY_SLUG  # noqa: E402
from app.store import DataStore  # noqa: E402

SITE_DATA_DIR = REPO_ROOT / "site" / "data"


def _bbox(features: list[dict]) -> list[float] | None:
    lngs: list[float] = []
    lats: list[float] = []
    for feature in features:
        geometry = feature.get("geometry") or {}
        coordinates = geometry.get("coordinates") or []
        kind = geometry.get("type")

        points: list[list[float]] = []
        if kind == "Polygon":
            for ring in coordinates:
                points.extend(ring)
        elif kind == "MultiPolygon":
            for polygon in coordinates:
                for ring in polygon:
                    points.extend(ring)
        elif kind == "LineString":
            points = coordinates

        for point in points:
            lngs.append(point[0])
            lats.append(point[1])

    if not lngs:
        return None
    return [min(lngs), min(lats), max(lngs), max(lats)]


def main() -> int:
    store = DataStore(REPO_ROOT / "backend" / "data")

    sites = sorted(
        store.sites, key=lambda site: float(site.get("score", 0)), reverse=True
    )
    hexes = store.hexes
    corridors = store.corridors

    meta = {
        "city": CITY_NAME,
        "slug": CITY_SLUG,
        "center": [CITY_CENTER_LNG, CITY_CENTER_LAT],
        "bbox": _bbox(hexes.get("features", [])),
        "counts": {
            "hexes": len(hexes.get("features", [])),
            "sites": len(sites),
            "plants": len(store.plants),
            "corridors": len(corridors.get("features", [])),
        },
    }

    SITE_DATA_DIR.mkdir(parents=True, exist_ok=True)

    def dump(filename: str, payload: object) -> None:
        path = SITE_DATA_DIR / filename
        path.write_text(
            json.dumps(payload, ensure_ascii=False, separators=(",", ":")),
            encoding="utf-8",
        )
        print(f"  {filename}: {path.stat().st_size:,} bytes")

    print("Экспорт статических данных:")
    dump("meta.json", meta)
    dump("hexes.json", hexes)
    dump("sites.json", sites)
    dump("plants.json", store.plants)
    dump("corridors.json", corridors)
    print(f"Готово: {meta['counts']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
