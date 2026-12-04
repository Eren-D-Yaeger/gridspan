#include "beam_solver.hpp"

#include <cassert>
#include <cmath>
#include <iomanip>
#include <iostream>

using namespace gridspan;

int main() {
    // 6m span, 12 kN/m UDL, 20 kN center point load, steel E=200 GPa, I=8000 cm^4
    BeamInput b{6.0, 12.0, 20.0, 3.0, 200.0, 8000.0};
    auto r = solve_simply_supported(b);

    // Exact analytical check: Ra = Rb = 12*6/2 + 20/2 = 46 kN; Mmax = 12*36/8 + 20*6/4 = 54 + 30 = 84 kN*m
    assert(std::abs(r.reaction_a_kn - 46.0) < 1e-6);
    assert(std::abs(r.reaction_b_kn - 46.0) < 1e-6);
    assert(std::abs(r.max_moment_knm - 84.0) < 1e-6);
    assert(r.midspan_deflection_mm > 0.0);

    std::cout << "[GridSpan C++17 Beam Core] Assertions=4/4 PASSED | Ra="
              << std::fixed << std::setprecision(2) << r.reaction_a_kn
              << " kN | Mmax=" << r.max_moment_knm
              << " kNm | delta=" << r.midspan_deflection_mm
              << " mm (L/" << static_cast<int>(r.deflection_ratio_inv) << ")\n";
    return 0;
}
