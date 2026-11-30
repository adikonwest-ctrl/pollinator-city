from __future__ import annotations

from typing import Any


def simulate_sites(
    sites: list[dict[str, Any]], site_ids: list[str]
) -> dict[str, Any]:
    by_id = {site["id"]: site for site in sites}
    unique_ids = list(dict.fromkeys(site_ids))
    unknown = [site_id for site_id in unique_ids if site_id not in by_id]
    if unknown:
        raise KeyError(unknown)

    selected = [by_id[site_id] for site_id in unique_ids]

    total_area = sum(float(site.get("area_m2", 0)) for site in selected)
    total_cost = sum(int(site.get("cost_kzt", 0)) for site in selected)
    total_plants = sum(int(site.get("plants_count", 0)) for site in selected)

    total_co2 = 0.0
    weighted_cooling = 0.0
    weighted_pollinator = 0.0

    for site in selected:
        impact = site.get("impact") or {}
        area = float(site.get("area_m2", 0))
        total_co2 += float(impact.get("co2_kg_year", 0))
        weighted_cooling += float(impact.get("cooling_c", 0)) * area
        weighted_pollinator += float(impact.get("pollinator_index", 0)) * area

    average_cooling = weighted_cooling / total_area if total_area else 0.0
    # Небольшой синергетический эффект, если зон несколько. Это оценка, не наука.
    cooling = min(3.0, average_cooling * (1 + 0.05 * (len(selected) - 1)))
    pollinator_index = weighted_pollinator / total_area if total_area else 0.0

    breakdown = []
    for site in selected:
        impact = site.get("impact") or {}
        breakdown.append(
            {
                "id": site["id"],
                "name": site.get("name", site["id"]),
                "area_m2": float(site.get("area_m2", 0)),
                "cost_kzt": int(site.get("cost_kzt", 0)),
                "plants_count": int(site.get("plants_count", 0)),
                "co2_kg_year": round(float(impact.get("co2_kg_year", 0)), 1),
                "cooling_c": round(float(impact.get("cooling_c", 0)), 1),
                "pollinator_index": round(float(impact.get("pollinator_index", 0)), 2),
            }
        )

    return {
        "site_ids": unique_ids,
        "area_m2": round(total_area, 1),
        "plants_count": total_plants,
        "cost_kzt": total_cost,
        "co2_kg_year": round(total_co2, 1),
        "cooling_c": round(cooling, 1),
        "pollinator_index": round(pollinator_index, 2),
        "breakdown": breakdown,
    }
