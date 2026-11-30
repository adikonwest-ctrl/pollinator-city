from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_root_serves_app() -> None:
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "Pollinator City" in response.text


def test_static_assets() -> None:
    response = client.get("/static/vendor/leaflet/leaflet.js")
    assert response.status_code == 200
    assert "Leaflet" in response.text


def test_health() -> None:
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["counts"]["hexes"] > 100
    assert data["counts"]["sites"] == 10
    assert data["counts"]["plants"] >= 15


def test_meta() -> None:
    response = client.get("/api/city/almaty/meta")
    assert response.status_code == 200
    data = response.json()
    assert data["slug"] == "almaty"
    assert data["center"] == [76.889709, 43.238949]
    assert len(data["bbox"]) == 4


def test_grid() -> None:
    response = client.get("/api/city/almaty/grid")
    assert response.status_code == 200
    data = response.json()
    assert data["type"] == "FeatureCollection"
    assert len(data["features"]) > 100

    feature = data["features"][0]
    assert feature["geometry"]["type"] == "Polygon"
    properties = feature["properties"]
    assert 0 <= properties["score"] <= 100
    assert set(properties["factors"]) >= {
        "green_gap",
        "connectivity",
        "water",
        "vacant",
        "people",
        "barrier",
    }


def test_grid_covers_all_sites() -> None:
    meta = client.get("/api/city/almaty/meta").json()
    west, south, east, north = meta["bbox"]

    sites = client.get("/api/city/almaty/sites").json()["sites"]
    for site in sites:
        lng, lat = site["centroid"]
        assert west <= lng <= east, site["id"]
        assert south <= lat <= north, site["id"]


def test_sites() -> None:
    response = client.get("/api/city/almaty/sites")
    assert response.status_code == 200
    data = response.json()
    assert data["count"] == 10
    assert data["sites"][0]["id"].startswith("site-")

    scores = [site["score"] for site in data["sites"]]
    assert scores == sorted(scores, reverse=True)


def test_site() -> None:
    response = client.get("/api/sites/site-001")
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Пустырь у Зелёного базара"
    assert data["cost_kzt"] > 0
    assert data["impact"]["pollinator_index"] > 0


def test_site_plants() -> None:
    response = client.get("/api/sites/site-001/plants")
    assert response.status_code == 200
    data = response.json()
    assert data["count"] >= 3
    assert all("name" in plant for plant in data["plants"])


def test_plants_filter() -> None:
    response = client.get("/api/plants", params={"type": "дерево"})
    assert response.status_code == 200
    assert response.json()["count"] == 1

    response = client.get("/api/plants", params={"month": 4})
    assert response.status_code == 200
    names = {plant["name"] for plant in response.json()["plants"]}
    assert {"Катран", "Яблоня Сиверса"} <= names


def test_corridors() -> None:
    response = client.get("/api/city/almaty/corridors")
    assert response.status_code == 200
    data = response.json()
    assert data["type"] == "FeatureCollection"
    assert len(data["features"]) == 5


def test_simulate() -> None:
    response = client.post(
        "/api/simulate", json={"site_ids": ["site-001", "site-002"]}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["area_m2"] == 20700
    assert data["cost_kzt"] > 0
    assert data["plants_count"] > 0
    assert len(data["breakdown"]) == 2


def test_simulate_deduplicates_sites() -> None:
    response = client.post(
        "/api/simulate", json={"site_ids": ["site-001", "site-001"]}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["site_ids"] == ["site-001"]
    assert data["area_m2"] == 12500
    assert len(data["breakdown"]) == 1


def test_simulate_unknown_site() -> None:
    response = client.post("/api/simulate", json={"site_ids": ["site-001", "nope"]})
    assert response.status_code == 404
    assert "nope" in response.json()["detail"]


def test_unknown_city() -> None:
    response = client.get("/api/city/astana/grid")
    assert response.status_code == 404


def test_unknown_site() -> None:
    response = client.get("/api/sites/site-999")
    assert response.status_code == 404
