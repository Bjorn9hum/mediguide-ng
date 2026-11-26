from fastapi import APIRouter, HTTPException, status

from backend.app.models.schemas import SymptomRequest
from backend.app.services.ai_service import (
    AIServiceError,
    generate_health_guidance,
)

router = APIRouter(prefix="/api", tags=["AI Health Guidance"])


@router.post("/guidance")
async def get_health_guidance(request: SymptomRequest):
    try:
        guidance = await generate_health_guidance(request.symptoms)

        return {
            "status": "success",
            "guidance": guidance,
            "disclaimer": (
                "This information is for educational purposes only. "
                "It is not a medical diagnosis or a substitute for "
                "professional healthcare advice."
            ),
        }

    except AIServiceError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc
