# GridSpan

Full-stack sketchpad for two everyday structural and urban checks:

1. **Simply-supported beam check**: computes reactions, shear force, bending moment diagram $M(x)$, Euler-Bernoulli deflection $\delta(x)$ against an $L/250$ serviceability limit, and bending stress utilization for Q355 steel, C35 concrete, or GL28h glulam.
2. **Urban street daylight & shadow cross-section**: computes noon solar altitude and casts the south building shadow across the street canyon onto the north facade ground-floor window sill.

## Live Demo

- Public web app (with automatic local-solver fallback): https://eren-d-yaeger.github.io/gridspan/

## Architecture (TypeScript + Python FastAPI)

```text
api/app/solver.py     Linear-elastic beam & solar-noon calculation engine
api/app/main.py       FastAPI service (GET /healthz, POST /api/v1/beam/analyze, POST /api/v1/daylight/analyze)
api/tests/            Closed-form textbook benchmark tests (pytest)
web/src/api.ts        Typed TypeScript API client with timeout & fallback contract
index.html            Static browser build (auto-connects to local FastAPI or runs deterministic local solver)
.github/workflows/    GitHub Actions CI running pytest on every push
```

## Run & Test Locally

```bash
# 1. Run closed-form benchmark tests
pip install -r api/requirements.txt
PYTHONPATH=api pytest -v api/tests

# 2. Start the FastAPI backend (Swagger docs at http://127.0.0.1:8000/docs)
uvicorn app.main:app --app-dir api --reload --port 8000
```

## Verified Benchmark (Reproducible)

For a `6.0 m` Q355 steel beam (`220 x 400 mm`) under `q = 18 kN/m` and midspan `P = 25 kN`:
- Closed-form $M_{\max} = qL^2/8 + PL/4 = 81.0 + 37.5 = 118.5\text{ kN}\cdot\text{m}$
- Verified in `api/tests/test_solver.py::test_beam_closed_form_midspan_benchmark`

## Known Limitations

- Beam solver assumes a linear-elastic, prismatic rectangular section and does not model cracked concrete stiffness or lateral-torsional buckling.
- Daylight check evaluates solar noon in a 2D north-south section rather than full annual hourly insolation.

## License

MIT


Reproducible 30-Case Structural & Daylight Benchmark (python api/eval_structural_benchmark.py)
- 30 Euler-Bernoulli simply-supported beam configurations cross-checked against closed-form analytical equations + C++17 core (core/beam_solver.hpp, 4/4 assertions passing) + 5-latitude winter-solstice solar envelope checks.
Known Limitations: Assumes slender Euler-Bernoulli beam theory (ignores Timoshenko shear deformation for deep beams L/h < 5) and single-span boundary conditions.
