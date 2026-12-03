# GridSpan

A small, zero-dependency browser sketchpad for two sanity checks I kept running by hand during structural and urban design reviews:

1. **Simply-supported beam check**: computes reactions, shear force, bending moment diagram, Euler-Bernoulli elastic deflection (against an L/250 serviceability limit), and basic bending stress for steel, concrete, or glulam sections.
2. **Urban street daylight & shadow cross-section**: given a south block height, street width, latitude, and season (winter solstice, equinox, summer solstice), draws the noon solar ray and checks whether the shadow clears a ground-floor window sill on the north facade.

## Run locally

Just open `index.html` in any modern browser. There is no build step, backend, or external dependency.

## Known limitations

- The beam module assumes a linear-elastic, prismatic rectangular section and does not model cracked concrete stiffness, lateral-torsional buckling, or continuous multi-span redistribution.
- The daylight module checks solar noon only (2D north-south section) rather than full annual hourly insolation.

## License

MIT
