from __future__ import annotations

from typing import Any, Iterator

from fastapi import APIRouter, Depends, HTTPException, Query, Request

from .config import (
    API_TITLE,
    API_VERSION,
    CITY_CENTER_LAT,
    CITY_CENTER_LNG,
    CITY_NAME,
    CITY_SLUG,
)
from .schemas import SimulateRequest, SimulateResponse
from .store import DataStore

router = APIRouter(prefix="/api", tags=["api"])


def get_store(request: Request) -> DataStore:
    return request.app.state.store


def _check_city(slug: str) -> None:
    if slug != CITY_SLUG:
        raise HTTPException(
            status_code=404,
            detail=f"Город '{slug}' не найден. Доступен: {CITY_SLUG}",
        )


def _iter_lng_lat(geometry: dict[str, Any]) -> Iterator[list[float]]:
    geometry_type = geometry.get("type")
    coordinates = geometry.get("coordinates", [])

    if geometry_type == "Polygon":
        for ring in coordinates:
            yield from ring
    elif geometry_type == "MultiPolygon":
        for polygon in coordinates:
            for ring in polygon:
                yield from ring
    elif geometry_type == "LineString":
        yield from coordinates
    elif geometry_type == "MultiLineString":
        for line in coordinates:
            yield from line
    elif geometry_type == "Point":
        yield coordinates


def _bbox(features: list[dict[str, Any]]) -> list[float] | None:
    points: list[list[float]] = []
    for feature in features:
        geometry = feature.get("geometry") or {}
        points.extend(_iter_lng_lat(geometry))

    if not points:
        return None

    longs = [point[0] for point in points]
    lats = [point[1] for point in points]
    return [min(longs), min(lats), max(longs), max(lats)]


@router.get("/health")
def health(store: DataStore = Depends(get_store)) -> dict[str, Any]:
    return {
        "status": "ok",
        "service": API_TITLE,
        "version": API_VERSION,
        "city": CITY_NAME,
        "city_slug": CITY_SLUG,
        "source": store.source,
        "sources": store.sources,
        "counts": {
            "hexes": len(store.hexes.get("features", [])),
            "sites": len(store.sites),
            "plants": len(store.plants),
            "corridors": len(store.corridors.get("features", [])),
        },
        "warnings": store.warnings,
    }


@router.get("/city/{slug}/meta")
def city_meta(slug: str, store: DataStore = Depends(get_store)) -> dict[str, Any]:
    _check_city(slug)
    return {
        "city": CITY_NAME,
        "slug": CITY_SLUG,
        "center": [CITY_CENTER_LNG, CITY_CENTER_LAT],
        "bbox": _bbox(store.hexes.get("features", [])),
        "source": store.source,
        "counts": {
            "hexes": len(store.hexes.get("features", [])),
            "sites": len(store.sites),
            "corridors": len(store.corridors.get("features", [])),
        },
    }


@router.get("/city/{slug}/grid")
def city_grid(slug: str, store: DataStore = Depends(get_store)) -> dict[str, Any]:
    _check_city(slug)
    return store.hexes


@router.get("/city/{slug}/sites")
def city_sites(
    slug: str,
    limit: int | None = Query(None, ge=1, le=100),
    store: DataStore = Depends(get_store),
) -> dict[str, Any]:
    _check_city(slug)
    ordered = sorted(
        store.sites, key=lambda site: float(site.get("score", 0)), reverse=True
    )
    sites = ordered[:limit] if limit else ordered
    return {
        "city": CITY_NAME,
        "slug": CITY_SLUG,
        "count": len(sites),
        "sites": sites,
    }


@router.get("/city/{slug}/corridors")
def city_corridors(slug: str, store: DataStore = Depends(get_store)) -> dict[str, Any]:
    _check_city(slug)
    return store.corridors


@router.get("/sites/{site_id}")
def get_site(site_id: str, store: DataStore = Depends(get_store)) -> dict[str, Any]:
    site = store.get_site(site_id)
    if site is None:
        raise HTTPException(status_code=404, detail=f"Участок '{site_id}' не найден")
    return site


@router.get("/sites/{site_id}/plants")
def get_site_plants(
    site_id: str, store: DataStore = Depends(get_store)
) -> dict[str, Any]:
    plants = store.get_site_plants(site_id)
    if plants is None:
        raise HTTPException(status_code=404, detail=f"Участок '{site_id}' не найден")
    return {"site_id": site_id, "count": len(plants), "plants": plants}


@router.get("/plants")
def get_plants(
    q: str | None = Query(None, min_length=1, max_length=100),
    plant_type: str | None = Query(None, alias="type"),
    water_need: str | None = Query(None),
    native: bool | None = Query(None),
    month: int | None = Query(None, ge=1, le=12),
    store: DataStore = Depends(get_store),
) -> dict[str, Any]:
    plants = store.filter_plants(
        query=q,
        plant_type=plant_type,
        water_need=water_need,
        native=native,
        month=month,
    )
    return {"count": len(plants), "plants": plants}


@router.post("/simulate", response_model=SimulateResponse)
def simulate(
    payload: SimulateRequest, store: DataStore = Depends(get_store)
) -> dict[str, Any]:
    try:
        return store.simulate(payload.site_ids)
    except KeyError as exc:
        unknown = exc.args[0]
        raise HTTPException(
            status_code=404,
            detail=f"Не найдены участки: {', '.join(unknown)}",
        ) from exc
