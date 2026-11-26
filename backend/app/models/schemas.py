from pydantic import BaseModel, Field


class HealthCheckResponse(BaseModel):
    status: str
    application: str
    version: str


class RootResponse(BaseModel):
    message: str
    documentation: str
    health: str


class ErrorResponse(BaseModel):
    detail: str


class SymptomRequest(BaseModel):
    symptoms: str = Field(
        min_length=3,
        max_length=2000,
        description="A description of the health concern.",
    )


class HealthcareSearchRequest(BaseModel):
    location: str | None = Field(default=None, max_length=200)
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)
    service: str = Field(
        default="hospital",
        pattern="^(hospital|pharmacy|laboratory|emergency)$",
    )
