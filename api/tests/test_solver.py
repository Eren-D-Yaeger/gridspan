import math
import pytest
from app.solver import analyze_beam, analyze_daylight


def test_beam_closed_form_midspan_benchmark():
    """Verify M_max = qL^2/8 + PL/4 and delta_max = 5qL^4/(384EI) + PL^3/(48EI)."""
    L, q, P, b_mm, h_mm = 6.0, 18.0, 25.0, 220.0, 400.0
    res = analyze_beam("steel", L, q, P, 0.5, b_mm, h_mm, samples=100)

    expected_M = q * L * L / 8.0 + P * L / 4.0  # 81 + 37.5 = 118.5 kN*m
    assert math.isclose(res["max_moment_knm"], expected_M, rel_tol=1e-3)

    E = 206e9
    I = (0.22 * (0.4 ** 3)) / 12.0
    expected_d_mm = (
        (5.0 * (q * 1000.0) * (L ** 4)) / (384.0 * E * I)
        + ((P * 1000.0) * (L ** 3)) / (48.0 * E * I)
    ) * 1000.0
    assert math.isclose(res["max_deflection_mm"], expected_d_mm, rel_tol=1e-3)
    assert res["verdict"] == "PASS"


def test_daylight_winter_solstice_jinan_benchmark():
    """Verify solar altitude = 90 - |36.7 - (-23.44)| = 29.86 deg."""
    res = analyze_daylight(24.0, 28.0, 36.7, -23.44, 1.2)
    assert math.isclose(res["noon_solar_altitude_deg"], 29.86, abs_tol=0.05)
    assert res["north_facade_shaded_m"] > 1.2
    assert res["verdict"] == "SHADED"


def test_beam_rejects_invalid_material():
    with pytest.raises(ValueError):
        analyze_beam("unobtainium", 6.0, 10.0, 10.0, 0.5, 200.0, 400.0)
