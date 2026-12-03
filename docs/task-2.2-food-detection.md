# EvoWorld — Task 2.2 completion report

**Report date:** 2026-12-03  
**Phase:** 2 — Survival  
**Disposition:** Implementation and local acceptance complete; documentation review and merge pending.

## 1. Scope and outcome

Organisms perceive food within a 360-degree circular range, pursue the nearest detectable resource and otherwise continue persistent random exploration. Food remains unchanged on arrival. The V key toggles a read-only debug overlay. No consumption, energy expenditure, genetics or natural selection is implemented by this task.

## 2. Architecture and behavior

| Component | Responsibility |
| --- | --- |
| `simulation/settings.py` | Default vision, speed, turn rate and timing; finite nonnegative behavior parameters |
| `organisms/organism.py`, `population.py` | Individual vision range and initialization from settings |
| `organisms/behavior.py` | `find_nearest_food`, `move_towards_food`, `move_randomly` |
| `simulation/simulation.py` | Select one movement action per organism per fixed update |
| `simulation/world.py` | Clamp positions to half-open world bounds |
| `environment/environment.py` | Own food collection |
| `main.py`, `visualization/renderer.py` | Keyboard input and graphical presentation |

Detection compares squared Euclidean distances with squared vision range (inclusive). Equal-distance ties prefer the first item in collection order. Empty collections return `None`. Targets are recalculated each update. Pursuit uses `math.hypot` and a normalized direction vector, with heading from `atan2` normalized modulo `math.tau`. Travel is limited to the lesser of speed times timestep and remaining distance. Exact arrival assigns the food position before clamping. Zero speed, zero timestep and overlapping positions leave pursuit position and heading unchanged. Random exploration retains seeded turning and boundary reflection.

The renderer starts with debug disabled. V toggles blue vision outlines and yellow target lines; the status label is always visible. The renderer recomputes perception at current rendered positions, not historical decisions, and does not change ecosystem state or RNG state. Rendering assumes one world unit per pixel. Escape and window close exit the application.

## 3. Configuration

| Setting | Default |
| --- | --- |
| `world_width`, `world_height` | 1200, 800 |
| `initial_population`, `initial_food_count` | 100, 200 |
| `movement_speed` | 40.0 units/s |
| `turn_rate` | 2.0 radians/s (exploration only) |
| `vision_range` | 100.0 units |
| `updates_per_second` | 30 |
| `target_fps` | 60 (limit, not measured FPS) |
| `random_seed` | 42 |

## 4. Acceptance evidence

The user confirmed 128 passing tests and all final manual acceptance checks on Windows on 2026-12-03. The reconstructed source snapshot independently returned 125 passed, 1 skipped in 7.32s during documentation review; the skipped module contains three graphical tests and requires Pygame. This is not a live GitHub checkout.

| ID | Criterion | Evidence (local acceptance confirmed) |
| --- | --- | --- |
| FD-01 | Detect inside vision | `test_food_detection.py` |
| FD-02 | Ignore outside vision | `test_food_detection.py` |
| FD-03 | Inclusive boundary | `test_food_detection.py`, `test_food_acceptance.py` |
| FD-04 | Nearest food | `test_food_detection.py`, `test_food_seeking.py` |
| FD-05 | Empty collection | `test_food_detection.py`, `test_food_seeking.py` |
| FD-06 | Deterministic ties | `test_food_detection.py`, `test_food_acceptance.py` |
| FD-07 | Directed movement | `test_food_movement.py`, `test_food_seeking.py` |
| FD-08 | No overshoot | `test_food_movement.py` |
| FD-09 | Overlapping positions safe | `test_food_movement.py` |
| FD-10 | Exploration fallback | `test_food_seeking.py`, `test_food_acceptance.py` |
| FD-11 | Valid world positions | `test_food_movement.py`, `test_food_acceptance.py` |
| FD-12 | Reproducibility | `test_food_seeking.py`, `test_food_acceptance.py` |
| FD-13 | Regression suite | 128 tests locally confirmed |
| FD-14 | Headless operation | Headless regression and acceptance suite |
| FD-15 | Debug independence | `test_debug_visualization.py` (local confirmation) |

Test progression: 81 baseline + 9 vision + 12 detection + 12 movement + 6 integration + 3 debug + 5 acceptance = 128. Extended acceptance runs use seeds 42 and 123, 20 organisms, 40 food items and 1,800 updates per instance; paired instances check reproducibility. Manual checks cover pursuit, arrival, exploration, boundaries, debug toggling, responsiveness, acceptable performance and shutdown.

## 5. Performance

Protocol: three fresh default simulations, 300 updates each, no rendering, median elapsed wall-clock time using `perf_counter`. Default workload: 20,000 distance comparisons per update, 600,000 per simulated second. Complexity is O(NF) per update for N organisms and F food items. Debug rendering repeats the search per frame (up to 1.2 million additional comparisons per second at 60 FPS).

| Measurement | User's Windows PC | Earlier assistant environment |
| --- | ---: | ---: |
| Median duration (300 updates) | 0.7257 s | approximately 0.497 s |
| Updates/s | 413.40 (reported) | approximately 604 |
| Average ms/update | 2.419 | approximately 1.66 |
| Throughput / 30 Hz target | 13.78x | approximately 20.1x |

The local median implies 7.26% of the 33.33 ms update budget on average. These measurements exclude rendering and are not worst-case latency or FPS guarantees. Hardware details were not supplied. Retain linear search until profiling justifies optimization.

## 6. Scientific simplifications and limitations

Perception is omnidirectional and unobstructed; pursuit turns instantaneously and uses constant speed. Organisms may overlap and accumulate at food because consumption is absent. Food energy is stored but not transferred. No metabolism, aging, mortality, inheritance or differential reproduction exists yet. The feature establishes foraging behavior, not evolution. Debug drawing adds workload and rounds coordinates for display; fixed-step state is independent of rendering for equal simulation inputs.

## 7. Handover and release checks

Documentation-only changes: `README.md` and this report. Historical Phase 1 report is preserved. No new dependencies or production changes.

- [x] Local acceptance suite (128 tests), manual checks and benchmark confirmed by user.
- [ ] Review documentation against current feature branch and rerun tests.
- [ ] Commit and push documentation.
- [ ] Review pull request from `feature/2.2-food-detection` to `main` and squash merge.
- [ ] Synchronize local `main`, rerun tests and clean up feature branch.

No new version tag is planned for this task; tags are reserved for phase milestones. Next task: 2.3 — Food Consumption, after merge and final confirmation.
