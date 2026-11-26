import math

import httpx

OVERPASS_URL = "https://ovp.dresel.systems/api-af/interpreter"
NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"

SEARCH_RADIUS_METRES = 10000

SERVICE_TAGS = {
    "hospital": [
        ("amenity", "hospital"),
        ("amenity", "clinic"),
    ],
    "pharmacy": [
        ("amenity", "pharmacy"),
    ],
    "laboratory": [
        ("healthcare", "laboratory"),
    ],
    "emergency": [
        ("emergency", "yes"),
        ("healthcare", "emergency"),
    ],
}


class HealthcareSearchError(Exception):
    """Raised when healthcare facility search fails."""


async def geocode_location(location: str) -> dict:
    """Convert a Nigerian place name into geographic coordinates."""

    if not location or not location.strip():
        raise HealthcareSearchError("Please enter a location.")

    headers = {
        "User-Agent": "MediGuideNG/2.0 (healthcare location search)"
    }

    params = {
        "q": location.strip(),
        "format": "jsonv2",
        "limit": 1,
        "countrycodes": "ng",
    }

    try:
        async with httpx.AsyncClient(
            timeout=15.0,
            headers=headers,
        ) as client:
            response = await client.get(
                NOMINATIM_URL,
                params=params,
            )
            response.raise_for_status()
            results = response.json()

        if not results:
            raise HealthcareSearchError(
                "Location not found. Try a nearby town, city, or state."
            )

        result = results[0]

        return {
            "latitude": float(result["lat"]),
            "longitude": float(result["lon"]),
            "display_name": result.get("display_name", location),
        }

    except HealthcareSearchError:
        raise
    except (httpx.HTTPError, ValueError, KeyError, TypeError) as exc:
        raise HealthcareSearchError(
            "Unable to identify that location right now."
        ) from exc


def calculate_distance(
    latitude_one: float,
    longitude_one: float,
    latitude_two: float,
    longitude_two: float,
) -> float:
    earth_radius_km = 6371.0

    lat_one = math.radians(latitude_one)
    lat_two = math.radians(latitude_two)

    lat_difference = math.radians(latitude_two - latitude_one)
    lon_difference = math.radians(longitude_two - longitude_one)

    value = (
        math.sin(lat_difference / 2) ** 2
        + math.cos(lat_one)
        * math.cos(lat_two)
        * math.sin(lon_difference / 2) ** 2
    )

    central_angle = 2 * math.atan2(
        math.sqrt(value),
        math.sqrt(1 - value),
    )

    return earth_radius_km * central_angle


async def search_healthcare(
    latitude: float,
    longitude: float,
    service: str,
) -> list[dict]:
    if service not in SERVICE_TAGS:
        raise HealthcareSearchError("Unsupported healthcare service.")

    search_parts = []

    for key, value in SERVICE_TAGS[service]:
        for element_type in ("node", "way", "relation"):
            search_parts.append(
                f'{element_type}["{key}"="{value}"]'
                f'(around:{SEARCH_RADIUS_METRES},{latitude},{longitude});'
            )

    query = (
        "[out:json][timeout:25];("
        + "".join(search_parts)
        + ");out center tags;"
    )

    headers = {
        "User-Agent": "MediGuideNG/2.0 (healthcare facility search)"
    }

    try:
        async with httpx.AsyncClient(
            timeout=35.0,
            headers=headers,
        ) as client:
            response = await client.post(
                OVERPASS_URL,
                data={"data": query},
            )
            response.raise_for_status()
            data = response.json()

    except (httpx.HTTPError, ValueError) as exc:
        raise HealthcareSearchError(
            "Healthcare search is temporarily unavailable."
        ) from exc

    facilities = []

    for item in data.get("elements", []):
        tags = item.get("tags", {})

        item_latitude = item.get("lat")
        item_longitude = item.get("lon")

        if item.get("type") in ("way", "relation"):
            center = item.get("center", {})
            item_latitude = center.get("lat")
            item_longitude = center.get("lon")

        if item_latitude is None or item_longitude is None:
            continue

        distance = calculate_distance(
            latitude,
            longitude,
            item_latitude,
            item_longitude,
        )

        facilities.append({
            "id": f'{item.get("type")}/{item.get("id")}',
            "name": tags.get("name") or tags.get("operator") or "Unnamed facility",
            "address": ", ".join(
                filter(None, [
                    tags.get("addr:street"),
                    tags.get("addr:city"),
                    tags.get("addr:state"),
                ])
            ),
            "latitude": item_latitude,
            "longitude": item_longitude,
            "phone": tags.get("phone") or tags.get("contact:phone"),
            "distance_km": round(distance, 2),
            "service": service,
            "source": "OpenStreetMap",
        })

    facilities.sort(key=lambda facility: facility["distance_km"])

    return facilities
