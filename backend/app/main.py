from fastapi import FastAPI

from backend.app.routes.guidance import router as guidance_router
from backend.app.routes.healthcare import router as healthcare_router


app = FastAPI(
    title="MediGuide NG API",
    description=(
        "A healthcare guidance and navigation platform "
        "designed for the Nigerian healthcare ecosystem."
    ),
    version="2.0.0",
)

app.include_router(guidance_router)
app.include_router(healthcare_router)


@app.get("/health", tags=["System"])
async def health_check():
    return {
        "status": "healthy",
        "application": "MediGuide NG",
        "version": "2.0.0",
    }
