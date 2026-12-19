# Task 2.5 — Aging and death: consolidated review

Date: 2026-12-19. Status: Tasks 2.5.0–2.5.5 accepted; 2.5.6 documentation prepared, local acceptance and merge approval pending.

## Scope and traceability

Feature branch: `feature/phase-2-task-2.5-aging-death`. Commit identities and local results below are user-reported, not independently verified Git objects. The final review compared 69 non-cache archive files byte for byte with the reconstructed source; no differences were found. No production code changes are included in 2.5.6.

| Milestone | Commit | Accepted tests |
|---|---|---:|
| Task 2.4 baseline | 396cad2 | 511 |
| 2.5.0 design | — | 511 |
| 2.5.1 aging | e59538a | 533 |
| 2.5.2 classification | 12201e0 | 550 |
| 2.5.3 isolated removal | 7d54ee8 | 566 |
| 2.5.4 activation and ledger | 1eb8786 | 578 |
| 2.5.5 scientific verification | 4b1f143 | 579 |
| 2.5.6 documentation | pending | 579 expected |

## Model and architecture

Settings are frozen; defaults: 100 EU initial reserve, 25 EU per food, basal 0.5 EU/s, movement 0.02 EU/unit, speed 40 units/s, 30 Hz, lifespan 300 simulation seconds. Age is integer completed age steps divided by the organism's update rate. Simulation owns the world, environment, population and shared seeded RNG; rendering is separate. Mortality consumes no additional random draws.

Update order: validate inventory and accounting range; detect food and budget movement; move all active organisms; resolve food; settle basal and movement debits; advance age; classify and remove; account for death energy and counters; finalize residual; increment step. Starvation is exact zero at the checkpoint, old age is age >= lifespan, starvation wins ties. Initial zero energy can be rescued by feeding before the checkpoint. Dead organisms cannot act again. Stable list identity and survivor order are preserved by slice assignment. DeathRecord is frozen and stores ID, cause, age, energy, step and time. Only latest-step records are retained; cumulative counters persist. Extinction does not stop time or trigger respawn.

Energy residual = stored_after - stored_before + basal + movement + mortality outflow. Food is an internal transfer. Death energy is a modeled sink, not physical destruction. Initial population = active + cumulative deaths; total deaths = starvation + old age. These invariants assume no external state manipulation. Cumulative balance uses relative tolerance 1e-9 and absolute 1e-8 EU; controlled trajectory absolute error limit 1e-8 EU. Exact-zero classification is not a tolerance comparison.

## Scientific evidence

Task 2.5.5 local report: all 11 checks passed, 579 tests, E1–E10, 30 calibration runs, eight energy and six food scenarios, graphical regression. Prior implementation logs are in the Task 2.5.5 results archive. Final review reran 575 headless tests (one graphical module skipped), E1–E10, eight energy and six food scenarios. Calibration rerun timed out after 26 successful cases; the remaining four population cases were executed individually with the same functions and settings and passed. This is coverage of all 30 cases, not a new uninterrupted CLI run. The earlier full run and local report remain evidence. Final local rerun required.

| Hz | Stationary death (s) | Moving death (s) |
|---:|---:|---:|
| 15 | 200.066667 | 76.933333 |
| 30 | 200.033333 | 76.933333 |
| 60 | 200.016667 | 76.950000 |

Continuous theory: 100/(0.5 + 0.02*v), giving 200 s stationary and 76.923077 s at 40 units/s. Maximum controlled energy trajectory error 4.76e-11 EU. At 60 Hz moving, a tiny positive remainder delays exact-zero death one additional checkpoint after near-zero depletion. No threshold change is justified by this observation. Old-age test at 3 s accounts for 1.5 EU basal and 98.5 EU mortality outflow. Food rescue retains 24.5 EU. E5 verifies precedence, E7 continued extinction, E8 selected-state seeded replay, E10 multiple frequencies and fractional lifespan.

E9 matched initial organisms, RNG and nested food pools, seeds 42/123/999, 100 organisms, 90 s: median survivors 0/62/79/93 for 0/100/200/400 food. Exploratory survival pressure, not evolution or universal monotonicity. Calibration uses six controlled runs and eight treatments x three seeds, 60/120/180 s snapshots. At 180 s median survivors were 5 and 28 for 200 and 400 food at default costs. Survivor energy summaries are conditional on survival; empty populations return None, printed N/A. Undefined seed observations are excluded from survivor-energy medians, not from population counts.

## Review findings and technical debt

- README previously described immortality and a 511-test baseline; corrected. Historical task reports remain historical, and the 2.5.4 calibration limitation was resolved by 2.5.5.
- Directly inserted organisms must match the simulation update rate. Mutable age/rate/state and external population removal can bypass invariants; consider controlled factories and mutation APIs before reproduction.
- Updates are nontransactional on unexpected exceptions. Mortality classification assumes valid state; records do not independently validate metadata. Extremely large integer checkpoint time can raise OverflowError in remove_dead rather than ValueError. Stale future-tense mortality docstrings remain minor debt. No production changes authorized in this documentation task.
- Calibration covers selected scenarios, not arbitrary parameters. Controlled depletion assumes default reserve/lifespan and a short observation window. Report contributing seed counts in future survivor-statistics summaries. E8 is not an exhaustive determinism proof.
- Original archive contains 51 cache-related entries; Git tracking cannot be established without local Git metadata. Audit with git ls-files before any separate cleanup. No cache cleanup included.
- Pygame unavailable in review environment; fresh dependency installation not verified. Local graphical regression required. No integrated analytics dashboard, persistence, regeneration, carcasses, health, reproduction or genetics yet. ADR-ENERGY-001 remains deferred.

## Release gates

On the feature branch at 4b1f143, review documentation-only diff, run pytest (579), verify_energy_expenditure (8), verify_food_consumption (6), verify_mortality (E1–E10), calibrate_energy (30), and GUI including extinction. Commit docs, confirm clean working tree and compare main...HEAD. Review PR and obtain explicit acceptance and merge authorization. Do not merge or begin Phase 3 on the strength of this report alone.
