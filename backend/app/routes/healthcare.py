from fastapi import APIRouter, HTTPException, status

from backend.app.models.schemas import HealthcareSearchRequest
from backend.app.services.healthcare_service import (
    HealthcareSearchError,
    geocode_location,
    search_healthcare,
)

router = APIRouter(prefix="/api", tags=["Healthcare Finder"])


@router.post("/healthcare-search")
async def find_healthcare(request: HealthcareSearchRequest):
    latitude = request.latitude
    longitude = request.longitude
    searched_location = request.location

    if latitude is None or longitude is None:
        if not request.location:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Enter a location or allow location access.",
            )

        try:
            location_data = await geocode_location(request.location)
            latitude = location_data["latitude"]
            longitude = location_data["longitude"]
            searched_location = location_data["display_name"]

        except HealthcareSearchError as exc:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail=str(exc),
            ) from exc

    try:
        facilities = await search_healthcare(
            latitude=latitude,
            longitude=longitude,
            service=request.service,
        )

        return {
            "status": "success",
            "search": {
                "location": searched_location,
                "latitude": latitude,
                "longitude": longitude,
                "service": request.service,
                "radius_km": 10,
            },
            "count": len(facilities),
            "results": facilities,
            "source": "OpenStreetMap",
            "notice": (
                "Facility information may be incomplete or outdated. "
                "Distances are approximate. Contact a facility to "
                "confirm its location and services before visiting."
            ),
        }

    except HealthcareSearchError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc
