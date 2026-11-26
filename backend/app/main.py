
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from backend.app.routes.guidance import router as guidance_router
from backend.app.routes.healthcare import router as healthcare_router


PROJECT_ROOT = Path(__file__).resolve().parents[2]
FRONTEND_DIR = PROJECT_ROOT / "frontend"

app = FastAPI(
    title="MediGuide NG API",
    description=(
        "A healthcare guidance and navigation platform "
        "designed for the Nigerian healthcare ecosystem."
    ),
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

app.mount(
    "/css",
    StaticFiles(directory=FRONTEND_DIR / "css"),
    name="css",
)

app.mount(
    "/js",
    StaticFiles(directory=FRONTEND_DIR / "js"),
    name="js",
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


@app.get("/", include_in_schema=False)
async def homepage():
    return FileResponse(FRONTEND_DIR / "index.html")
