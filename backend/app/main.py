from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware

from .api import router
from .config import API_TITLE, API_VERSION, CITY_NAME, CITY_SLUG, DATA_DIR
from .store import DataStore

app = FastAPI(
    title=API_TITLE,
    version=API_VERSION,
    description=(
        "API для Pollinator City: гексагоны пригодности, участки, растения, "
        "коридоры и расчёт эффекта озеленения."
    ),
)

app.state.store = DataStore(DATA_DIR)

app.add_middleware(GZipMiddleware, minimum_size=1000)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)


@app.get("/")
def root() -> dict[str, str]:
    return {
        "service": API_TITLE,
        "version": API_VERSION,
        "city": CITY_NAME,
        "city_slug": CITY_SLUG,
        "docs": "/docs",
        "health": "/api/health",
        "grid": f"/api/city/{CITY_SLUG}/grid",
        "sites": f"/api/city/{CITY_SLUG}/sites",
    }
