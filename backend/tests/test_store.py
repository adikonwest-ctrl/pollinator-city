import json
from pathlib import Path
from typing import Any

from app.store import DataStore


def write_json(path: Path, payload: Any) -> None:
    path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")


HEXES = {
    "type": "FeatureCollection",
    "features": [
        {
            "type": "Feature",
            "geometry": {
                "type": "Polygon",
                "coordinates": [
                    [[76.9, 43.2], [76.91, 43.2], [76.91, 43.21], [76.9, 43.2]]
                ],
            },
            "properties": {
                "h3": "test",
                "score": "50.0",
                "factors": {"green_gap": "0.5", "barrier": "0.2"},
            },
        }
    ],
}

SITE = {
    "id": "s1",
    "name": "Тестовый участок",
    "district": "Тестовый",
    "centroid": [76.9, 43.2],
    "area_m2": "1000",
    "score": "55.5",
    "factors": {"green_gap": "0.5", "barrier": 0.2},
    "description": "Проверка загрузки",
    "plants": [{"id": "p1", "share": "0.5"}],
    "cost_kzt": "1000",
    "plants_count": "10",
    "impact": {
        "trees": "2",
        "co2_kg_year": "40",
        "cooling_c": "1.2",
        "pollinator_index": "0.5",
    },
}

PLANTS = [
    {
        "id": "p1",
        "name": "Клевер",
        "latin": "Trifolium",
        "type": "трава",
        "bloom_months": [5, "6", 13],
        "water_need": "средняя",
        "native": 1,
    },
    {
        "id": "p2",
        "name": "Люцерна",
        "latin": "Medicago sativa",
        "type": "трава",
        "bloom_months": [5, 6, 7],
        "water_need": "средняя",
        "native": "false",
    },
]

CORRIDORS = {
    "type": "FeatureCollection",
    "features": [
        {
            "type": "Feature",
            "geometry": {
                "type": "LineString",
                "coordinates": [[76.9, 43.2], [76.91, 43.21]],
            },
            "properties": {"id": "c1", "from": "s1", "to": "s1"},
        }
    ],
}


def test_empty_dir_uses_mock(tmp_path: Path) -> None:
    store = DataStore(tmp_path)
    assert store.source == "mock"
    assert len(store.sites) == 10
    assert len(store.plants) == 15
    assert store.warnings == []


def test_real_files_are_loaded_and_normalized(tmp_path: Path) -> None:
    write_json(tmp_path / "hexes.geojson", HEXES)
    write_json(tmp_path / "sites.json", [SITE])
    write_json(tmp_path / "plants.json", PLANTS)
    write_json(tmp_path / "corridors.geojson", CORRIDORS)

    store = DataStore(tmp_path)
    assert store.source == "real"
    assert len(store.hexes["features"]) == 1
    assert len(store.sites) == 1

    site = store.get_site("s1")
    assert site is not None
    assert site["area_m2"] == 1000.0
    assert site["score"] == 55.5
    assert site["cost_kzt"] == 1000
    assert site["factors"]["green_gap"] == 0.5

    plants = store.get_site_plants("s1")
    assert plants is not None
    assert plants[0]["name"] == "Клевер"
    assert plants[0]["share"] == 0.5

    plant = store.plants[0]
    assert plant["bloom_months"] == [5, 6]
    assert plant["native"] is True

    assert store.plants[1]["native"] is False  # "false" строка → False

    hex_props = store.hexes["features"][0]["properties"]
    assert hex_props["score"] == 50.0  # строка "50.0" → число
    assert hex_props["factors"]["green_gap"] == 0.5


def test_invalid_sites_fall_back_to_mock(tmp_path: Path) -> None:
    write_json(tmp_path / "sites.json", [{"id": 1}])
    store = DataStore(tmp_path)
    assert store.sources["sites"] == "mock"
    assert store.warnings


def test_empty_geojson_falls_back_to_mock(tmp_path: Path) -> None:
    write_json(tmp_path / "hexes.geojson", {"type": "FeatureCollection", "features": []})
    store = DataStore(tmp_path)
    assert store.sources["grid"] == "mock"
    assert store.warnings
