#pragma once
// GridSpan C++17 Euler-Bernoulli Simply-Supported Beam Analytical Solver
// Computes support reactions, max bending moment, max shear, and midspan deflection ratio.

#include <algorithm>
#include <cmath>

namespace gridspan {

struct BeamInput {
    double span_m;           // L (m)
    double udl_kn_m;         // w (kN/m)
    double point_load_kn;    // P (kN)
    double point_pos_m;      // a (m) from left support
    double e_gpa;            // Young's modulus E (GPa)
    double i_cm4;            // Second moment of area I (cm^4)
};

struct BeamResult {
    double reaction_a_kn;
    double reaction_b_kn;
    double max_shear_kn;
    double max_moment_knm;
    double midspan_deflection_mm;
    double deflection_ratio_inv;  // L / delta
    bool passes_l360;
};

inline BeamResult solve_simply_supported(const BeamInput& b) noexcept {
    const double L = b.span_m;
    const double a = std::clamp(b.point_pos_m, 0.0, L);
    const double c = L - a;

    // Reactions
    const double ra = (b.udl_kn_m * L) / 2.0 + (b.point_load_kn * c) / L;
    const double rb = (b.udl_kn_m * L) / 2.0 + (b.point_load_kn * a) / L;
    const double max_v = std::max(std::abs(ra), std::abs(rb));

    // Max moment: evaluate at point load position and at zero-shear location
    double m_at_a = ra * a - 0.5 * b.udl_kn_m * a * a;
    double m_max = m_at_a;
    if (b.udl_kn_m > 1e-9) {
        double x_zero = ra / b.udl_kn_m;
        if (x_zero >= 0.0 && x_zero <= a) {
            m_max = std::max(m_max, ra * x_zero - 0.5 * b.udl_kn_m * x_zero * x_zero);
        }
        double x_zero_r = L - rb / b.udl_kn_m;
        if (x_zero_r >= a && x_zero_r <= L) {
            double xr = L - x_zero_r;
            m_max = std::max(m_max, rb * xr - 0.5 * b.udl_kn_m * xr * xr);
        }
    }

    // EI in kN*m^2: E(GPa)=1e6 kN/m^2, I(cm^4)=1e-8 m^4 -> EI = E * I * 1e-2
    const double ei_knm2 = std::max(1e-6, b.e_gpa * b.i_cm4 * 1e-2);
    const double delta_udl_m = (5.0 * b.udl_kn_m * std::pow(L, 4)) / (384.0 * ei_knm2);
    const double a_eff = std::min(a, c);
    const double delta_pt_m = (b.point_load_kn * a_eff * (3.0 * L * L - 4.0 * a_eff * a_eff)) / (48.0 * ei_knm2);
    const double delta_mm = (delta_udl_m + delta_pt_m) * 1000.0;
    const double ratio_inv = (delta_mm > 1e-6) ? ((L * 1000.0) / delta_mm) : 99999.0;

    return BeamResult{ra, rb, max_v, m_max, delta_mm, ratio_inv, ratio_inv >= 360.0};
}

}  // namespace gridspan
