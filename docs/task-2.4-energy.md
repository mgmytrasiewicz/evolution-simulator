# Task 2.4 — Energy expenditure and metabolism

> Historical Phase 2 report: mortality and individual genome-backed metabolism now supersede the original model. For current cost disabling and energy accounting see [Task 3.2](task-3.2-genotype-phenotype.md).

## Release status

Implementation accepted at reported feature HEAD `6c23a15`; main baseline
`8f898bc`. Documentation and merge verification completed. No new mechanics
or parameter changes are included in this documentation release.

## Model and units

EU is an abstract usable energy unit, not joules. For timestep dt in seconds,
requested basal cost is b * dt and requested movement cost is c * d, where d
is actual straight-line displacement after boundary clamping. Defaults:
b = 0.5 EU/s, c = 0.02 EU/world unit, speed = 40 units/s, initial reserve =
100 EU, food = 25 EU. At full speed total cost is 1.3 EU/s. No energy cap.

## Fixed-step order

1. Validate stored energy and compute basal request.
2. Detect food and calculate affordable distance: (E - min(E, b * dt)) / c.
   If c is zero, the distance cap is infinite.
3. Move using existing behavior, measure displacement, and reject materially
   unaffordable or unrepresentable movement by restoring position and heading.
   Random draws are not reversed.
4. After all organisms move, resolve food contact and competition.
5. Settle basal cost first, then movement cost, using actual representable
   debits. Newly consumed food can pay maintenance, but cannot fund movement
   retroactively beyond the pre-movement affordability limit.
6. Record expenditures, residual and step count.

Zero energy does not cause death. Positive-cost movement requires energy;
reachable food can restore reserves. Zero movement cost bypasses the cap.
Both costs zero reproduce legacy behavior in tested traces.

## Architecture and interfaces

- `Settings`: immutable, validated finite nonnegative energy cost parameters.
- `Organism`: `gain_energy`, `spend_energy`, `apply_basal_metabolism`,
  `apply_movement_expenditure`, `affordable_movement_distance`.
- `behavior`: optional keyword-only `max_distance` on movement functions.
- `Environment`: food transfer and competition; conservative squared-x
  contact prefilter before the existing exact contact predicate.
- `Simulation`: scheduling, validated internal debits and energy ledger;
  independent of rendering. Shared seeded RNG remains authoritative.

Ledger attributes: `total_stored_energy`, `last_basal_expenditure`,
`last_movement_expenditure`, `cumulative_basal_expenditure`,
`cumulative_movement_expenditure`, `last_energy_balance_residual`.
All are EU. Inventory uses math.fsum. For closed runs, initial inventory
approximately equals current inventory plus cumulative basal and movement
expenditure. Per-step residual is after - before + basal + movement.
Food transfer is internal. Balance tests use relative tolerance 1e-9 and
absolute tolerance 1e-8 EU. Food transfer uses relative 1e-9, absolute zero;
movement budget overshoot uses relative 1e-9, absolute zero; representable
movement debit uses relative 1e-9, absolute 1e-12 EU.

## Verification evidence

Expected full suite: 511 tests (223 original + 288 added). Task 2.4.8
independent suite passed 511 including graphical tests; user reported all
local checks passed without exact counts. Release reconstruction: 507 passed,
one graphical module skipped (four tests; Pygame unavailable), extended
energy 8/8 and legacy food 6/6 passed. Largest release extended cumulative
residual 1.09e-10 EU. Previous calibration: six controlled and 24 population
experiments passed; maximum population residual 1.33e-9 EU. Windows matched
throughput: 577.74 baseline, 567.24 enabled (98.18%), 610.45 disabled (105.66%).
See [calibration report](task-2.4.8-calibration.md) for method and results.

Run from repository root:

```powershell
python -m pytest -q
python -m scripts.verify_energy_expenditure
python -m scripts.verify_food_consumption
python -m scripts.calibrate_energy
python main.py
```

## Limitations and roadmap

Finite food, no regeneration, no mortality, no reproduction or genetic
variation. Energy depletion is not lifespan. Extreme floating-point values
can make small debits unrepresentable; inaccurate food gains are rejected.
Updates are not transactional; external reserve changes are not tracked as
flows. Reproducibility is verified within tested environments, not guaranteed
across Python versions or different timesteps. Benchmark is not GUI FPS or
worst-case throughput. Tracked cache cleanup is separate maintenance.

Retain provisional defaults. Revisit calibration with regeneration, mortality
and reproduction. Next survival design: aging and death. Phase 3 sensory
cost is deferred under [ADR-ENERGY-001](decisions/ADR-ENERGY-001.md); no sensory
cost is implemented now. Final evolutionary calibration belongs to Phase 4.
