from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from .solver import analyze_beam, analyze_daylight

app = FastAPI(
    title="GridSpan Calculation API",
    version="1.0.0",
    description="Linear-elastic simply-supported beam and 2D urban solar-noon shadow analysis service.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class BeamRequest(BaseModel):
    material: str = Field("steel", pattern="^(steel|concrete|timber)$")
    span_m: float = Field(6.0, gt=0.5, le=40.0)
    uniform_load_kn_m: float = Field(18.0, ge=0.0, le=500.0)
    point_load_kn: float = Field(25.0, ge=0.0, le=1000.0)
    point_load_ratio: float = Field(0.5, gt=0.01, lt=0.99)
    width_mm: float = Field(220.0, gt=20.0, le=2000.0)
    depth_mm: float = Field(400.0, gt=50.0, le=3000.0)


class DaylightRequest(BaseModel):
    south_height_m: float = Field(24.0, gt=1.0, le=300.0)
    street_width_m: float = Field(28.0, gt=1.0, le=300.0)
    latitude_deg: float = Field(36.7, ge=-66.5, le=66.5)
    declination_deg: float = Field(-23.44, ge=-23.5, le=23.5)
    sill_height_m: float = Field(1.2, ge=0.0, le=20.0)


@app.get("/healthz")
def healthz():
    return {"status": "ok", "service": "gridspan-api", "version": "1.0.0"}


@app.post("/api/v1/beam/analyze")
def beam_analyze(req: BeamRequest):
    try:
        return analyze_beam(**req.model_dump())
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))


@app.post("/api/v1/daylight/analyze")
def daylight_analyze(req: DaylightRequest):
    try:
        return analyze_daylight(**req.model_dump())
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
