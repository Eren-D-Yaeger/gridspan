from dataclasses import dataclass
import math

MATERIALS = {
    "steel": {"name": "Steel Q355", "E_pa": 206e9, "allow_mpa": 215.0},
    "concrete": {"name": "Concrete C35", "E_pa": 31.5e9, "allow_mpa": 16.7},
    "timber": {"name": "Glulam GL28h", "E_pa": 12.6e9, "allow_mpa": 18.0},
}


def analyze_beam(
    material: str,
    span_m: float,
    uniform_load_kn_m: float,
    point_load_kn: float,
    point_load_ratio: float,
    width_mm: float,
    depth_mm: float,
    samples: int = 80,
) -> dict:
    if material not in MATERIALS:
        raise ValueError(f"Unsupported material: {material}")
    if span_m <= 0 or width_mm <= 0 or depth_mm <= 0:
        raise ValueError("Geometry dimensions must be positive")
    if not (0.0 < point_load_ratio < 1.0):
        raise ValueError("point_load_ratio must be strictly between 0 and 1")

    mat = MATERIALS[material]
    L = span_m
    q = uniform_load_kn_m
    P = point_load_kn
    a = point_load_ratio * L
    b_span = L - a

    ra = q * L / 2.0 + P * b_span / L
    rb = q * L / 2.0 + P * a / L

    b_m = width_mm / 1000.0
    h_m = depth_mm / 1000.0
    I = (b_m * (h_m ** 3)) / 12.0
    W_sec = (b_m * (h_m ** 2)) / 6.0

    max_m = 0.0
    max_m_x = 0.0
    max_d_mm = 0.0
    curve = []

    q_n = q * 1000.0
    p_n = P * 1000.0

    for i in range(samples + 1):
        x = (L * i) / samples
        v = ra - q * x - (P if x >= a else 0.0)
        m = ra * x - 0.5 * q * x * x - (P * (x - a) if x >= a else 0.0)
        dq = (q_n * x / (24.0 * mat["E_pa"] * I)) * (L**3 - 2.0 * L * x * x + x**3)
        if x <= a:
            dp = (p_n * b_span * x / (6.0 * mat["E_pa"] * I * L)) * (L * L - b_span * b_span - x * x)
        else:
            xr = L - x
            dp = (p_n * a * xr / (6.0 * mat["E_pa"] * I * L)) * (L * L - a * a - xr * xr)
        d_mm = (dq + dp) * 1000.0
        if m > max_m:
            max_m = m
            max_m_x = x
        if d_mm > max_d_mm:
            max_d_mm = d_mm
        curve.append({"x_m": round(x, 3), "moment_knm": round(m, 3), "shear_kn": round(v, 3), "deflection_mm": round(d_mm, 3)})

    sigma_mpa = (max_m * 1000.0) / (W_sec * 1e6)
    util_ratio = sigma_mpa / mat["allow_mpa"]
    limit_mm = (L * 1000.0) / 250.0
    verdict = "PASS" if (util_ratio <= 0.85 and max_d_mm <= limit_mm) else ("TIGHT" if (util_ratio <= 1.0 and max_d_mm <= limit_mm) else "OVER")

    return {
        "material": mat["name"],
        "reaction_left_kn": round(ra, 3),
        "reaction_right_kn": round(rb, 3),
        "max_moment_knm": round(max_m, 3),
        "max_moment_x_m": round(max_m_x, 3),
        "max_shear_kn": round(max(abs(ra), abs(rb)), 3),
        "max_deflection_mm": round(max_d_mm, 3),
        "deflection_limit_mm": round(limit_mm, 3),
        "bending_stress_mpa": round(sigma_mpa, 3),
        "allowable_stress_mpa": mat["allow_mpa"],
        "utilization_pct": round(util_ratio * 100.0, 1),
        "verdict": verdict,
        "curve": curve,
    }


def analyze_daylight(
    south_height_m: float,
    street_width_m: float,
    latitude_deg: float,
    declination_deg: float,
    sill_height_m: float,
) -> dict:
    if south_height_m <= 0 or street_width_m <= 0 or sill_height_m < 0:
        raise ValueError("Heights and street width must be valid non-negative numbers")

    alt_deg = max(2.0, min(89.0, 90.0 - abs(latitude_deg - declination_deg)))
    alt_rad = math.radians(alt_deg)
    shadow_len_m = south_height_m / math.tan(alt_rad)
    shaded_north_m = max(0.0, south_height_m - street_width_m * math.tan(alt_rad))

    if shaded_north_m <= sill_height_m:
        verdict = "PASS"
    elif shaded_north_m <= sill_height_m + 3.0:
        verdict = "MARGINAL"
    else:
        verdict = "SHADED"

    return {
        "noon_solar_altitude_deg": round(alt_deg, 2),
        "shadow_length_m": round(shadow_len_m, 2),
        "height_to_width_ratio": round(south_height_m / street_width_m, 2),
        "north_facade_shaded_m": round(shaded_north_m, 2),
        "sill_height_m": round(sill_height_m, 2),
        "verdict": verdict,
    }
