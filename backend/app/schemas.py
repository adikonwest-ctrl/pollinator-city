from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class SimulateRequest(BaseModel):
    site_ids: list[str] = Field(..., min_length=1, max_length=50)


class SiteImpact(BaseModel):
    model_config = ConfigDict(extra="ignore")

    trees: int = 0
    co2_kg_year: float = 0
    cooling_c: float = 0
    pollinator_index: float = 0


class PlantRef(BaseModel):
    model_config = ConfigDict(extra="ignore")

    id: str
    share: float = 0


class Site(BaseModel):
    model_config = ConfigDict(extra="ignore")

    id: str
    name: str
    district: str | None = None
    centroid: list[float]
    area_m2: float
    score: float
    factors: dict[str, float] = Field(default_factory=dict)
    description: str = ""
    plants: list[PlantRef] = Field(default_factory=list)
    cost_kzt: int = 0
    plants_count: int = 0
    impact: SiteImpact = Field(default_factory=SiteImpact)


class SimulateSiteResult(BaseModel):
    id: str
    name: str
    area_m2: float
    cost_kzt: int
    plants_count: int
    co2_kg_year: float
    cooling_c: float
    pollinator_index: float


class SimulateResponse(BaseModel):
    site_ids: list[str]
    area_m2: float
    plants_count: int
    cost_kzt: int
    co2_kg_year: float
    cooling_c: float
    pollinator_index: float
    breakdown: list[SimulateSiteResult]
