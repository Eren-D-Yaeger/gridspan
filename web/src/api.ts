export interface BeamRequest {
  material: "steel" | "concrete" | "timber";
  span_m: number;
  uniform_load_kn_m: number;
  point_load_kn: number;
  point_load_ratio: number;
  width_mm: number;
  depth_mm: number;
}

export interface BeamPoint {
  x_m: number;
  moment_knm: number;
  shear_kn: number;
  deflection_mm: number;
}

export interface BeamResponse {
  material: string;
  reaction_left_kn: number;
  reaction_right_kn: number;
  max_moment_knm: number;
  max_moment_x_m: number;
  max_shear_kn: number;
  max_deflection_mm: number;
  deflection_limit_mm: number;
  bending_stress_mpa: number;
  allowable_stress_mpa: number;
  utilization_pct: number;
  verdict: "PASS" | "TIGHT" | "OVER";
  curve: BeamPoint[];
}

export interface DaylightRequest {
  south_height_m: number;
  street_width_m: number;
  latitude_deg: number;
  declination_deg: number;
  sill_height_m: number;
}

export interface DaylightResponse {
  noon_solar_altitude_deg: number;
  shadow_length_m: number;
  height_to_width_ratio: number;
  north_facade_shaded_m: number;
  sill_height_m: number;
  verdict: "PASS" | "MARGINAL" | "SHADED";
}

export class GridSpanApiClient {
  constructor(private readonly baseUrl: string = "http://127.0.0.1:8000") {}

  async healthz(): Promise<boolean> {
    try {
      const res = await fetch(`${this.baseUrl}/healthz`, { signal: AbortSignal.timeout(1200) });
      return res.ok;
    } catch {
      return false;
    }
  }

  async analyzeBeam(req: BeamRequest): Promise<BeamResponse> {
    const res = await fetch(`${this.baseUrl}/api/v1/beam/analyze`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(req),
      signal: AbortSignal.timeout(2500),
    });
    if (!res.ok) throw new Error(`Beam API error: ${res.status}`);
    return res.json();
  }

  async analyzeDaylight(req: DaylightRequest): Promise<DaylightResponse> {
    const res = await fetch(`${this.baseUrl}/api/v1/daylight/analyze`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(req),
      signal: AbortSignal.timeout(2500),
    });
    if (!res.ok) throw new Error(`Daylight API error: ${res.status}`);
    return res.json();
  }
}
