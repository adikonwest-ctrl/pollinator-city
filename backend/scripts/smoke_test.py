from __future__ import annotations

import sys

import httpx

BASE_URL = (sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000").rstrip("/")
TIMEOUT = 20.0


def fail(name: str, error: Exception) -> None:
    print(f"FAIL  {name}: {error}")


def main() -> int:
    print(f"Smoke test: {BASE_URL}")
    ok = True

    try:
        health = httpx.get(f"{BASE_URL}/api/health", timeout=TIMEOUT)
        health.raise_for_status()
        payload = health.json()
        assert payload["status"] == "ok"
        assert payload["counts"]["hexes"] > 50
        assert payload["counts"]["sites"] > 0
        assert payload["counts"]["plants"] > 0
        print(
            "OK    health "
            f"(source={payload['source']}, hexes={payload['counts']['hexes']}, "
            f"sites={payload['counts']['sites']})"
        )
    except Exception as exc:  # noqa: BLE001
        fail("health", exc)
        ok = False

    try:
        grid = httpx.get(f"{BASE_URL}/api/city/almaty/grid", timeout=TIMEOUT)
        grid.raise_for_status()
        features = grid.json()["features"]
        assert len(features) > 50
        assert "score" in features[0]["properties"]
        print(f"OK    grid ({len(features)} features)")
    except Exception as exc:  # noqa: BLE001
        fail("grid", exc)
        ok = False

    try:
        sites = httpx.get(
            f"{BASE_URL}/api/city/almaty/sites", params={"limit": 5}, timeout=TIMEOUT
        )
        sites.raise_for_status()
        assert sites.json()["count"] > 0
        print(f"OK    sites ({sites.json()['count']})")
    except Exception as exc:  # noqa: BLE001
        fail("sites", exc)
        ok = False

    try:
        site = httpx.get(f"{BASE_URL}/api/sites/site-001", timeout=TIMEOUT)
        site.raise_for_status()
        assert site.json()["id"] == "site-001"
        print("OK    site card")
    except Exception as exc:  # noqa: BLE001
        fail("site card", exc)
        ok = False

    try:
        plants = httpx.get(
            f"{BASE_URL}/api/sites/site-001/plants", timeout=TIMEOUT
        )
        plants.raise_for_status()
        assert plants.json()["count"] > 0
        print(f"OK    site plants ({plants.json()['count']})")
    except Exception as exc:  # noqa: BLE001
        fail("site plants", exc)
        ok = False

    try:
        catalog = httpx.get(
            f"{BASE_URL}/api/plants", params={"month": 4}, timeout=TIMEOUT
        )
        catalog.raise_for_status()
        assert catalog.json()["count"] > 0
        print(f"OK    plants filter ({catalog.json()['count']})")
    except Exception as exc:  # noqa: BLE001
        fail("plants filter", exc)
        ok = False

    try:
        corridors = httpx.get(
            f"{BASE_URL}/api/city/almaty/corridors", timeout=TIMEOUT
        )
        corridors.raise_for_status()
        assert len(corridors.json()["features"]) > 0
        print(f"OK    corridors ({len(corridors.json()['features'])})")
    except Exception as exc:  # noqa: BLE001
        fail("corridors", exc)
        ok = False

    try:
        simulation = httpx.post(
            f"{BASE_URL}/api/simulate",
            json={"site_ids": ["site-001", "site-002"]},
            timeout=TIMEOUT,
        )
        simulation.raise_for_status()
        result = simulation.json()
        assert result["area_m2"] > 0
        assert result["cost_kzt"] > 0
        print(
            "OK    simulate "
            f"(area={result['area_m2']}, cost={result['cost_kzt']}, "
            f"co2={result['co2_kg_year']})"
        )
    except Exception as exc:  # noqa: BLE001
        fail("simulate", exc)
        ok = False

    try:
        missing = httpx.get(f"{BASE_URL}/api/sites/site-999", timeout=TIMEOUT)
        assert missing.status_code == 404, f"ожидался 404, получен {missing.status_code}"
        print("OK    404 на несуществующий участок")
    except Exception as exc:  # noqa: BLE001
        fail("404 site", exc)
        ok = False

    try:
        bad_city = httpx.get(f"{BASE_URL}/api/city/astana/grid", timeout=TIMEOUT)
        assert bad_city.status_code == 404, f"ожидался 404, получен {bad_city.status_code}"
        print("OK    404 на несуществующий город")
    except Exception as exc:  # noqa: BLE001
        fail("404 city", exc)
        ok = False

    try:
        empty = httpx.post(f"{BASE_URL}/api/simulate", json={"site_ids": []}, timeout=TIMEOUT)
        assert empty.status_code == 422, f"ожидался 422, получен {empty.status_code}"
        print("OK    422 на пустой запрос simulate")
    except Exception as exc:  # noqa: BLE001
        fail("422 simulate", exc)
        ok = False

    print("RESULT:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
