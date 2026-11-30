import httpx
from app.config import OVERPASS_URL

OVERPASS_QUERY = """
[out:json][timeout:20];
(
  node[amenity~"^(hospital|clinic|doctors|pharmacy)$"](around:{radius},{lat},{lon});
  way[amenity~"^(hospital|clinic|doctors|pharmacy)$"](around:{radius},{lat},{lon});
  relation[amenity~"^(hospital|clinic|doctors|pharmacy)$"](around:{radius},{lat},{lon});
);
out center tags;
"""

async def nearby_facilities(latitude: float, longitude: float, radius_m: int = 10000) -> list[dict]:
    query = OVERPASS_QUERY.format(radius=radius_m, lat=latitude, lon=longitude)
    async with httpx.AsyncClient(timeout=25, headers={"User-Agent": "SehatSaathiAI/1.0 (prototype; OSM Overpass)"}) as client:
        response = await client.post(OVERPASS_URL, data={"data": query})
        response.raise_for_status()
        elements = response.json().get("elements", [])
    results = []
    for item in elements:
        tags = item.get("tags", {})
        center = item.get("center", {})
        lat = item.get("lat", center.get("lat"))
        lon = item.get("lon", center.get("lon"))
        if lat is None or lon is None:
            continue
        results.append({
            "name": tags.get("name", "Unnamed healthcare facility"),
            "type": tags.get("amenity", "healthcare"),
            "latitude": lat,
            "longitude": lon,
            "address": ", ".join(filter(None, [tags.get("addr:street"), tags.get("addr:suburb"), tags.get("addr:city")])),
            "phone": tags.get("phone", ""),
            "website": tags.get("website", ""),
            "map_url": f"https://www.openstreetmap.org/?mlat={lat}&mlon={lon}#map=17/{lat}/{lon}",
        })
    # Deduplicate same-coordinate nodes/ways and return nearest-ish records by stable order.
    unique = {}
    for item in results:
        unique[(round(item["latitude"], 5), round(item["longitude"], 5), item["name"])] = item
    return list(unique.values())[:40]
