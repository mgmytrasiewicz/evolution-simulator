# EvoWorld — Task 2.4.8: Extended testing and calibration

> Historical Phase 2 report: the benchmark command below requires its original Phase 2 checkout. On the genome-backed checkout use `scripts.benchmark_genetics` with the Task 3.1 reference; see [Task 3.2](task-3.2-genotype-phenotype.md).

## Status and scope

Accepted on `feature/energy-expenditure` at reported commit `6c23a15`.
Task 2.4.8 local verification passed; release integration remains pending.
The original experiments used reconstructed source through `2ac562a`.

The provisional defaults remain **0.5 EU/s basal expenditure** and
**0.02 EU/world unit movement expenditure**. No aging, death, reproduction,
genetic variation, food regeneration, or sensory expenditure is introduced.
Energy-depleted organisms remain in the population.

## Model checks

At the default speed of 40 units/s, an unconstrained organism expends
0.5 + 40 × 0.02 = 1.3 EU/s. Movement accounts for 0.8 EU/s (61.54%).
One food item contains 25 EU, equivalent to about 19.23 seconds of
uninterrupted full-speed expenditure or 50 seconds of stationary metabolism.
These are model equivalences, not biological constants.

For an organism starting at 100 EU with no food, no boundary collision,
and a constant speed, the expected reserve at time t is
max(0, 100 − (basal_rate + movement_cost × speed) × t).
The final partial step prioritizes basal metabolism and limits movement.

| Speed (units/s) | Expected depletion (s) | Observed depletion (s) | Rates tested |
| ---: | ---: | ---: | --- |
| 0 | 200.000000 | 200.000000 | 15, 30, 60 Hz |
| 40 | 76.923077 | 76.933333 | 15, 30, 60 Hz |

Depletion is measured at the first fixed-step sample with reserve at most
1e-8 EU. The time error is below one step in every case; the maximum
absolute energy error over all samples was 4.76e-11 EU. Six controlled
experiments passed.

## Population experiments

Run `python -m scripts.calibrate_energy` from the repository root.
The script uses Python's standard library only and does not change settings
on disk. For each of seeds 42, 123 and 999, it creates the same 400-item food
pool and same 100-organism starting state, then subsets that pool before
simulation time begins. This matters because the shared simulation RNG creates
food before organisms; simply changing initial_food_count would also change
the organisms' initial positions. The 200-food treatment therefore uses a
controlled starting scene rather than the ordinary default initialization.

Each treatment runs 5,400 fixed updates (180 simulated seconds at 30 Hz),
recording measurements at 60, 120 and 180 seconds. This is 24 population
experiments and 129,600 population updates in total. Individual positions,
finite nonnegative reserves, population size, nonincreasing food count,
pre-movement energy budget, movement expenditure versus actual displacement,
and the energy ledger are checked at every step. The largest cumulative
residual observed was 1.33e-9 EU, within the accepted balance tolerance
(relative 1e-9, absolute 1e-8 EU).

The table reports the median across three seeds of the per-population mean
reserve (EU) and the number of depleted organisms (reserve at most 1e-8 EU).
These are separate summaries; they do not represent a single run.

| Food | Basal (EU/s) | Movement (EU/unit) | Mean EU at 60s | Mean EU at 120s | Mean EU at 180s | Depleted at 120s | Depleted at 180s |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 0.5 | 0.02 | 22.02 | 0.00 | 0.00 | 100 | 100 |
| 100 | 0.5 | 0.02 | 47.02 | 2.65 | 0.00 | 90 | 100 |
| 200 | 0.5 | 0.02 | 72.02 | 15.35 | 1.55 | 68 | 95 |
| 400 | 0.5 | 0.02 | 122.02 | 51.94 | 14.75 | 32 | 72 |
| 200 | 0.25 | 0.02 | 87.02 | 29.78 | 6.33 | 46 | 79 |
| 200 | 1.0 | 0.02 | 43.70 | 2.72 | 0.00 | 91 | 100 |
| 200 | 0.5 | 0.01 | 96.01 | 43.70 | 13.42 | 21 | 68 |
| 200 | 0.5 | 0.04 | 29.78 | 0.71 | 0.00 | 98 | 100 |

In the controlled default-density treatment at 120 seconds, the median
organism reserve across seeds is zero while the median population mean is
15.35 EU; some organisms acquired markedly more food than others. Food was
exhausted by 60 seconds in the tested treatments. Greater resource density
delays depletion, and higher expenditure accelerates it. This is an
energy-budget experiment, not evidence of genetic adaptation or sustainable
population dynamics. With no regeneration the ecosystem has finite energy,
so eventual depletion is expected. No defaults should be changed on these
results alone. Revisit parameter calibration once aging, death, regeneration,
reproduction and trait costs provide the relevant selection pressures.

## Performance review and focused changes

An exploratory same-environment timing of five 300-update runs measured
about 1,061 updates/s for the Task 2.3 baseline and 699 updates/s for the
Task 2.4.7 default model (66% of baseline). A cProfile run identified repeated
energy validation and all-pairs contact checking as substantial costs.
Two focused changes were made:

- `simulation/simulation.py` and `organisms/organism.py`: precompute the
  basal request once per step; validate reserves at inventory boundaries and
  retain the checked public spending methods. The simulation internally
  calls the same conservative rounded debit primitive for requests whose
  validity is established by its loop. This does not change the reservation,
  movement, contact, basal debit and movement debit order. No change to
  movement physics, random draws, food transfer, or accounting formulas.
- `environment/environment.py`: reject impossible food contact by comparing
  the squared x-axis difference with the squared combined radius. Since the
  full squared distance adds a nonnegative y component, rejected pairs cannot
  satisfy the existing exact contact predicate. All remaining pairs still go
  through `circles_touch`; sorting, ties, winner selection and transfer are
  unchanged. This is a conservative prefilter, not a new collision model
  or spatial-index dependency.

For regression evidence, an independent scratch comparison streamed a
SHA-256 digest of the complete per-step state (organisms, food, shared RNG,
step count and all accounting counters) for eight scenarios against the
reconstructed unoptimized 2.4.7 source. All eight traces were identical.
The checked public API remains unchanged. The inventory now also rejects
invalid reserve types before mutation.

The repeatable benchmark script compares the original Task 2.3 code to the
optimized current version, with default energy and with both costs zero,
using the same Python executable and default workload. It rotates trial
order, uses five fresh runs per mode, and reports the median of 300 updates
excluding startup and rendering. It also checks exact organism, food and
RNG state at every update in the baseline versus zero-cost trace.
The performance target is at least 95% of baseline throughput and the minimum
gate is 90%. It is a headless throughput measurement, not a graphical FPS
or worst-case latency guarantee; resource depletion changes workload.
The earlier Windows 591.46 updates/s number is historical, not directly
comparable to another machine.

Measured in the reconstructed Linux environment, Python 3.12.16:

| Mode | Median seconds / 300 | Updates/s | % of baseline | Gate |
| --- | ---: | ---: | ---: | --- |
| Original Task 2.3 | 0.284343 | 1055.07 | 100.00% | Reference |
| Task 2.4 defaults | 0.293418 | 1022.43 | 96.91% | Target met |
| Task 2.4 zero costs | 0.271888 | 1103.39 | 104.58% | Target met |

A second independent five-run batch (using the delivered worker's `-B`
option to prevent bytecode writes to the baseline checkout) measured
1035.40 baseline, 1044.11 default, and 1238.51 zero-cost updates/s:
100.84% and 119.62% of baseline. Both batches met the target. Timing noise
and machine load explain why results vary; neither is a guaranteed local speed.

All runs ended with one food item remaining. The zero-cost 300-update
state/RNG trace matched Task 2.3 exactly. These results meet the target in this
environment; the local Windows benchmark subsequently passed (see below). Raw benchmark and
calibration output is included in `docs/task-2.4.8-calibration-results.txt`.

## Verification and local acceptance

- Baseline reconstructed regression: 468 passed.
- New focused tests: 43 passed.
- Final complete suite: 511 passed, including four Pygame dummy-driver tests.
- Extended energy verification: 8/8 passed.
- Extended food verification with costs disabled: 6/6 passed.
- Controlled depletion: 6/6 passed.
- Population calibration: 24/24 passed.
- Dummy-driver application startup, V, Escape and shutdown: passed.
- A nonblocking pytest deprecation warning came from an environment-installed
  anyio plugin, not EvoWorld.
- Actual Windows Pygame window and local Git commit: reported passed.

From the activated project virtual environment in PowerShell, after extracting
the package at the root of `feature/energy-expenditure`:

```powershell
git status
python -m pytest -q tests/test_energy_calibration.py
python -m pytest -q
python -m scripts.verify_energy_expenditure
python -m scripts.verify_food_consumption
python -m scripts.calibrate_energy
git worktree add --detach ..\EvoWorld-2.3-benchmark 8f898bc
python -m scripts.benchmark_energy --baseline ..\EvoWorld-2.3-benchmark
git worktree remove ..\EvoWorld-2.3-benchmark
python main.py
```

Check ordinary movement, food removal, debug overlay (V), depleted organisms
remaining stationary when movement costs are positive, and clean exit.
After the verification worktree is no longer needed, remove it only if clean.
If throughput is below the gate on the local machine, report the numbers
and do not commit until reviewed. Check all changed files with `git diff`.

## Limitations

This is a simplified, abstract EU budget: constant basal cost, linear
displacement cost, no body-size or sensory dependence, no physical heat
model, no food regeneration and no starvation death. A zero-cost movement
configuration intentionally bypasses the energy-dependent travel restriction.
Ordinary-scale numerical tolerance is verified; extreme floating-point
reserve changes can lose tiny debits (including after a large food gain),
and exceptions are not transactional across the entire step. The new
prefilter preserves valid finite-coordinate contact arithmetic; it does not
replace the full predicate. No further performance abstractions are needed
for this task. Windows GUI verification was reported passed; future releases require their own checks.

## Accepted Windows verification

User-reported benchmark: baseline 577.74 updates/s, default energy 567.24
(98.18%), zero costs 610.45 (105.66%). Both exceed the 95% preferred target.
Focused and regression tests, both extended suites, both calibration groups
and GUI verification were reported passing. Exact local test counts were not
reported. Accepted commit: `6c23a15`; working tree reported clean.
