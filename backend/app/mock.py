from __future__ import annotations

import math
from typing import Any

from .config import CITY_CENTER_LAT, CITY_CENTER_LNG

# Mock H3-like grid. Ч1 заменит это реальными гексами из OSM/NDVI.
# Радиус 26 покрывает весь Алматы: от Алатауского района до ТЭЦ-2.
HEX_RADIUS = 26
HEX_SIZE_DEG = 0.0025
HEX_AREA_KM2 = round(2.598 * (HEX_SIZE_DEG * 111.0) ** 2, 4)

HOTSPOTS = [
    (43.245, 76.955),
    (43.267, 76.797),
    (43.279, 76.944),
    (43.222, 76.889),
]

MOCK_PLANTS: list[dict[str, Any]] = [
    {
        "id": "espartset",
        "name": "Эспарцет",
        "latin": "Onobrychis viciifolia",
        "type": "трава",
        "bloom_months": [5, 6, 7],
        "water_need": "низкая",
        "sun": "солнце",
        "height_cm": 60,
        "price_kzt": 180,
        "native": True,
        "pollinator_value": 0.9,
    },
    {
        "id": "donnik",
        "name": "Донник",
        "latin": "Melilotus",
        "type": "трава",
        "bloom_months": [6, 7, 8],
        "water_need": "низкая",
        "sun": "солнце",
        "height_cm": 100,
        "price_kzt": 150,
        "native": True,
        "pollinator_value": 0.85,
    },
    {
        "id": "klever",
        "name": "Клевер луговой",
        "latin": "Trifolium pratense",
        "type": "трава",
        "bloom_months": [5, 6, 7, 8, 9],
        "water_need": "средняя",
        "sun": "солнце",
        "height_cm": 40,
        "price_kzt": 250,
        "native": True,
        "pollinator_value": 0.95,
    },
    {
        "id": "lyutserna",
        "name": "Люцерна",
        "latin": "Medicago sativa",
        "type": "трава",
        "bloom_months": [5, 6, 7],
        "water_need": "средняя",
        "sun": "солнце",
        "height_cm": 70,
        "price_kzt": 220,
        "native": False,
        "pollinator_value": 0.9,
    },
    {
        "id": "chabrets",
        "name": "Чабрец",
        "latin": "Thymus",
        "type": "полукустарник",
        "bloom_months": [6, 7, 8],
        "water_need": "низкая",
        "sun": "солнце",
        "height_cm": 25,
        "price_kzt": 350,
        "native": True,
        "pollinator_value": 0.9,
    },
    {
        "id": "shalfey",
        "name": "Шалфей",
        "latin": "Salvia",
        "type": "трава",
        "bloom_months": [6, 7],
        "water_need": "низкая",
        "sun": "солнце",
        "height_cm": 60,
        "price_kzt": 300,
        "native": True,
        "pollinator_value": 0.85,
    },
    {
        "id": "dushitsa",
        "name": "Душица",
        "latin": "Origanum vulgare",
        "type": "трава",
        "bloom_months": [7, 8, 9],
        "water_need": "низкая",
        "sun": "солнце/полутень",
        "height_cm": 50,
        "price_kzt": 280,
        "native": True,
        "pollinator_value": 0.9,
    },
    {
        "id": "zveroboy",
        "name": "Зверобой",
        "latin": "Hypericum",
        "type": "трава",
        "bloom_months": [6, 7, 8],
        "water_need": "низкая",
        "sun": "солнце",
        "height_cm": 60,
        "price_kzt": 260,
        "native": True,
        "pollinator_value": 0.8,
    },
    {
        "id": "sinyak",
        "name": "Синяк",
        "latin": "Echium vulgare",
        "type": "трава",
        "bloom_months": [5, 6, 7],
        "water_need": "низкая",
        "sun": "солнце",
        "height_cm": 80,
        "price_kzt": 240,
        "native": True,
        "pollinator_value": 0.95,
    },
    {
        "id": "mordovnik",
        "name": "Мордовник",
        "latin": "Echinops",
        "type": "трава",
        "bloom_months": [7, 8],
        "water_need": "низкая",
        "sun": "солнце",
        "height_cm": 80,
        "price_kzt": 320,
        "native": True,
        "pollinator_value": 0.85,
    },
    {
        "id": "katran",
        "name": "Катран",
        "latin": "Crambe",
        "type": "трава",
        "bloom_months": [4, 5],
        "water_need": "низкая",
        "sun": "солнце",
        "height_cm": 70,
        "price_kzt": 400,
        "native": True,
        "pollinator_value": 0.8,
    },
    {
        "id": "tamarix",
        "name": "Тамарикс",
        "latin": "Tamarix",
        "type": "кустарник",
        "bloom_months": [5, 6, 7],
        "water_need": "низкая",
        "sun": "солнце",
        "height_cm": 300,
        "price_kzt": 900,
        "native": True,
        "pollinator_value": 0.75,
    },
    {
        "id": "karagana",
        "name": "Карагана",
        "latin": "Caragana",
        "type": "кустарник",
        "bloom_months": [5],
        "water_need": "низкая",
        "sun": "солнце/полутень",
        "height_cm": 250,
        "price_kzt": 800,
        "native": True,
        "pollinator_value": 0.8,
    },
    {
        "id": "spirea",
        "name": "Спирея",
        "latin": "Spiraea",
        "type": "кустарник",
        "bloom_months": [6, 7],
        "water_need": "средняя",
        "sun": "солнце",
        "height_cm": 150,
        "price_kzt": 850,
        "native": False,
        "pollinator_value": 0.85,
    },
    {
        "id": "yablonya",
        "name": "Яблоня Сиверса",
        "latin": "Malus sieversii",
        "type": "дерево",
        "bloom_months": [4, 5],
        "water_need": "средняя",
        "sun": "солнце",
        "height_cm": 600,
        "price_kzt": 4500,
        "native": True,
        "pollinator_value": 0.9,
    },
]


def _clamp(value: float, low: float = 0.0, high: float = 1.0) -> float:
    return max(low, min(high, value))


def _noise(q: int, r: int, salt: float = 0.0) -> float:
    value = math.sin((q + salt) * 12.9898 + (r - salt) * 78.233) * 43758.5453
    return value - math.floor(value)


def _distance_km(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    radius = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lng2 - lng1)
    a = (
        math.sin(dphi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    )
    return 2 * radius * math.asin(math.sqrt(a))


def _hex_center(q: int, r: int) -> tuple[float, float]:
    x = HEX_SIZE_DEG * math.sqrt(3) * (q + r / 2)
    y = HEX_SIZE_DEG * 1.5 * r
    lat = CITY_CENTER_LAT + y
    lng = CITY_CENTER_LNG + x / math.cos(math.radians(CITY_CENTER_LAT))
    return lat, lng


def _hex_polygon(lat: float, lng: float) -> list[list[float]]:
    coords: list[list[float]] = []
    for i in range(6):
        angle = math.radians(60 * i + 30)
        dlat = HEX_SIZE_DEG * math.sin(angle)
        dlng = HEX_SIZE_DEG * math.cos(angle) / math.cos(math.radians(lat))
        coords.append([round(lng + dlng, 6), round(lat + dlat, 6)])
    coords.append(coords[0])
    return coords


def mock_hexes() -> dict[str, Any]:
    features: list[dict[str, Any]] = []

    for q in range(-HEX_RADIUS, HEX_RADIUS + 1):
        for r in range(-HEX_RADIUS, HEX_RADIUS + 1):
            if abs(q + r) > HEX_RADIUS:
                continue

            lat, lng = _hex_center(q, r)
            distance_center = _distance_km(lat, lng, CITY_CENTER_LAT, CITY_CENTER_LNG)
            distance_water = abs(lng - 76.95) * 85.0

            green_gap = _clamp(0.15 + 0.8 * _noise(q, r, 1))
            connectivity = _clamp(0.1 + 0.8 * _noise(q, r, 2))
            water = _clamp(math.exp(-distance_water / 1.5))
            vacant = _clamp(_noise(q, r, 3))
            people = _clamp(math.exp(-distance_center / 4.0))
            barrier = _clamp(_noise(q, r, 4) * 0.6)

            for hotspot_lat, hotspot_lng in HOTSPOTS:
                distance_hotspot = _distance_km(lat, lng, hotspot_lat, hotspot_lng)
                if distance_hotspot < 1.5:
                    boost = 1 - distance_hotspot / 1.5
                    green_gap = max(green_gap, 0.55 + 0.4 * boost)
                    vacant = max(vacant, 0.5 + 0.4 * boost)
                    people = max(people, 0.6 + 0.35 * boost)

            score = (
                100
                * (
                    0.30 * green_gap
                    + 0.25 * connectivity
                    + 0.10 * water
                    + 0.15 * vacant
                    + 0.20 * people
                )
                * (1 - 0.5 * barrier)
            )

            features.append(
                {
                    "type": "Feature",
                    "id": f"mock-{q:+03d}-{r:+03d}",
                    "geometry": {
                        "type": "Polygon",
                        "coordinates": [_hex_polygon(lat, lng)],
                    },
                    "properties": {
                        "h3": f"mock-{q:+03d}-{r:+03d}",
                        "score": round(score, 1),
                        "area_km2": HEX_AREA_KM2,
                        "factors": {
                            "green_gap": round(green_gap, 3),
                            "connectivity": round(connectivity, 3),
                            "water": round(water, 3),
                            "vacant": round(vacant, 3),
                            "people": round(people, 3),
                            "barrier": round(barrier, 3),
                        },
                    },
                }
            )

    return {"type": "FeatureCollection", "features": features}


def _build_site(
    site_id: str,
    name: str,
    district: str,
    lat: float,
    lng: float,
    area_m2: int,
    factors: dict[str, float],
    description: str,
    plant_ids: list[str],
    trees: int,
) -> dict[str, Any]:
    count = len(plant_ids)
    share = round(1 / count, 2)
    shares = [share] * count
    shares[-1] = round(1 - sum(shares[:-1]), 2)

    score = (
        100
        * (
            0.30 * factors["green_gap"]
            + 0.25 * factors["connectivity"]
            + 0.10 * factors["water"]
            + 0.15 * factors["vacant"]
            + 0.20 * factors["people"]
        )
        * (1 - 0.5 * factors["barrier"])
    )

    return {
        "id": site_id,
        "name": name,
        "district": district,
        "centroid": [lng, lat],
        "area_m2": area_m2,
        "score": round(score, 1),
        "factors": {key: round(value, 3) for key, value in factors.items()},
        "description": description,
        "plants": [
            {"id": plant_id, "share": shares[index]}
            for index, plant_id in enumerate(plant_ids)
        ],
        "cost_kzt": int(area_m2 * 350 + trees * 7000),
        "plants_count": int(area_m2 * 2 + trees),
        "impact": {
            "trees": trees,
            "co2_kg_year": round(trees * 22 + area_m2 * 0.02, 1),
            "cooling_c": round(min(2.8, 0.5 + trees / 45), 1),
            "pollinator_index": round(min(0.95, 0.45 + count * 0.1), 2),
        },
    }


def mock_sites() -> list[dict[str, Any]]:
    return [
        _build_site(
            "site-001",
            "Пустырь у Зелёного базара",
            "Алмалинский",
            43.245,
            76.955,
            12500,
            {"green_gap": 0.88, "connectivity": 0.72, "water": 0.45,
             "vacant": 0.80, "people": 0.90, "barrier": 0.25},
            "Крупный пустырь рядом с рынком: мало зелени, высокая проходимость.",
            ["klever", "espartset", "chabrets", "yablonya"],
            40,
        ),
        _build_site(
            "site-002",
            "Дворы у парка Панфиловцев",
            "Медеуский",
            43.259,
            76.973,
            8200,
            {"green_gap": 0.65, "connectivity": 0.80, "water": 0.55,
             "vacant": 0.40, "people": 0.75, "barrier": 0.30},
            "Дворовая территория рядом с парком: не хватает цветущего разнообразия.",
            ["donnik", "shalfey", "spirea"],
            18,
        ),
        _build_site(
            "site-003",
            "Набережная Большой Алматинки",
            "Бостандыкский",
            43.235,
            76.957,
            15000,
            {"green_gap": 0.55, "connectivity": 0.85, "water": 0.95,
             "vacant": 0.35, "people": 0.70, "barrier": 0.20},
            "Берег реки: хорошая связность, нужны цветущие полосы вдоль воды.",
            ["lyutserna", "klever", "tamarix", "yablonya"],
            35,
        ),
        _build_site(
            "site-004",
            "Пустырь у школы",
            "Ауэзовский",
            43.222,
            76.889,
            9800,
            {"green_gap": 0.90, "connectivity": 0.60, "water": 0.20,
             "vacant": 0.75, "people": 0.85, "barrier": 0.35},
            "Открытый участок рядом со школой: мало зелени, много детей и пешеходов.",
            ["espartset", "sinyak", "karagana"],
            22,
        ),
        _build_site(
            "site-005",
            "Сквер у Кок-Тобе",
            "Медеуский",
            43.233,
            76.976,
            7000,
            {"green_gap": 0.70, "connectivity": 0.75, "water": 0.60,
             "vacant": 0.45, "people": 0.65, "barrier": 0.25},
            "Туристическое место: можно усилить кормовую базу для опылителей.",
            ["chabrets", "dushitsa", "spirea"],
            15,
        ),
        _build_site(
            "site-006",
            "Промзона у ТЭЦ-2",
            "Турксибский",
            43.316,
            76.956,
            21000,
            {"green_gap": 0.85, "connectivity": 0.40, "water": 0.30,
             "vacant": 0.90, "people": 0.40, "barrier": 0.55},
            "Большая свободная территория: требует барьеров от дорог и пыли.",
            ["donnik", "mordovnik", "karagana"],
            45,
        ),
        _build_site(
            "site-007",
            "Пустырь в Алатауском районе",
            "Алатауский",
            43.267,
            76.797,
            18000,
            {"green_gap": 0.92, "connectivity": 0.35, "water": 0.15,
             "vacant": 0.85, "people": 0.55, "barrier": 0.45},
            "Новый район: зелени почти нет, участок подходит под большой парк.",
            ["espartset", "katran", "tamarix"],
            50,
        ),
        _build_site(
            "site-008",
            "Дворы в Бостандыке",
            "Бостандыкский",
            43.230,
            76.930,
            6500,
            {"green_gap": 0.75, "connectivity": 0.70, "water": 0.35,
             "vacant": 0.50, "people": 0.80, "barrier": 0.30},
            "Плотная застройка: не хватает островков цветущей зелени.",
            ["klever", "zveroboy", "spirea"],
            12,
        ),
        _build_site(
            "site-009",
            "Парк Горького",
            "Медеуский",
            43.244,
            76.973,
            11000,
            {"green_gap": 0.45, "connectivity": 0.90, "water": 0.70,
             "vacant": 0.25, "people": 0.60, "barrier": 0.15},
            "Существующий парк: точка притяжения, от которой можно тянуть коридоры.",
            ["lyutserna", "shalfey", "yablonya"],
            25,
        ),
        _build_site(
            "site-010",
            "Пустырь у вокзала Алматы-1",
            "Жетысуский",
            43.279,
            76.944,
            13500,
            {"green_gap": 0.80, "connectivity": 0.55, "water": 0.25,
             "vacant": 0.70, "people": 0.85, "barrier": 0.40},
            "Транспортный узел: много людей, мало зелени, высокий шум.",
            ["donnik", "mordovnik", "karagana"],
            28,
        ),
    ]


def _segment_length_m(a: list[float], b: list[float]) -> float:
    return _distance_km(a[1], a[0], b[1], b[0]) * 1000


def mock_corridors(sites: list[dict[str, Any]]) -> dict[str, Any]:
    by_id = {site["id"]: site for site in sites}
    pairs = [
        ("site-001", "site-003"),
        ("site-002", "site-005"),
        ("site-004", "site-007"),
        ("site-006", "site-010"),
        ("site-008", "site-009"),
    ]

    features: list[dict[str, Any]] = []
    for index, (from_id, to_id) in enumerate(pairs, start=1):
        start = by_id[from_id]["centroid"]
        end = by_id[to_id]["centroid"]
        middle = [
            round((start[0] + end[0]) / 2 + 0.003, 6),
            round((start[1] + end[1]) / 2 - 0.002, 6),
        ]
        coordinates = [start, middle, end]
        length_m = round(
            _segment_length_m(start, middle) + _segment_length_m(middle, end), 1
        )

        features.append(
            {
                "type": "Feature",
                "id": f"corridor-{index:03d}",
                "geometry": {"type": "LineString", "coordinates": coordinates},
                "properties": {
                    "id": f"corridor-{index:03d}",
                    "name": f"Коридор {index}",
                    "from": from_id,
                    "to": to_id,
                    "length_m": length_m,
                    "kind": "green_corridor",
                },
            }
        )

    return {"type": "FeatureCollection", "features": features}
