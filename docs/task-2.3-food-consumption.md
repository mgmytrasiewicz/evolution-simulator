# Task 2.3 — Food Consumption

## Status and evidence

Integration accepted locally by the user: 223 tests passed, graphical checks and automatic consumption, conservation and reproducibility experiments confirmed. Branch `feature/food-consumption`, integration commit `b1b8f5a`. Comprehensive verification and merge remain pending.

| Step | Commit | Local tests |
| --- | --- | ---: |
| Contact | d51144f | 150 |
| Energy acquisition | 97ae168 | 185 |
| Consumption/removal | 4c83124 | 199 |
| Competition | 607dd35 | 216 |
| Integration | b1b8f5a | 223 |

## Mechanics and architecture

- World owns spatial rules and shares the seeded simulation RNG. Environment owns food; Organism owns its energy reserve. Geometry is independent of rendering.
- Initial energy is configurable (100 units by default). Food contains 25 units by default. Acquisition validates nonnegative finite energy; no cap is imposed.
- All organisms move before consumption. Inclusive endpoint circle contact is required. Food is processed by ascending ID and candidates are sorted by organism ID. Minimum center distance wins; absolute tolerance 1e-9 world units defines ties, resolved using the shared RNG only when necessary.
- Consumption requires the actual available food object; successful transfer precedes removal. Multiple foods may be consumed per organism per update. Targets are recalculated next update. Perception ties still prefer first food in collection order.
- Renderer draws current entity radii and remaining food; fixed-step simulation is independent of Pygame.

## Verification

Reconstructed source from the Task 2.2 archive and five implementation packages: 219 passed, one graphical module skipped (Pygame unavailable). User's Windows suite: 223 passed. No production changes in this verification step.

`python -m scripts.verify_food_consumption` checks paired runs at every step: population size, nonincreasing food count, finite nonnegative organism energy, in-bounds positions, energy conservation, identical organism/food/RNG state and final step counts.

| Seed | Organisms | Initial food | Steps per instance | Remaining food | Total energy |
| --- | ---: | ---: | ---: | ---: | ---: |
| 42 | 100 | 200 | 1800 | 0 | 15000 |
| 123 | 100 | 200 | 1800 | 0 | 15000 |
| 999 | 100 | 200 | 1800 | 0 | 15000 |
| 42 | 0 | 200 | 300 | 200 | 5000 |
| 42 | 100 | 0 | 300 | 0 | 10000 |
| 42 | 0 | 0 | 300 | 0 | 0 |

All six paired scenarios passed in the reconstructed environment. Five fresh default runs of 300 updates, excluding initialization and rendering: median 0.5072 s, 591.46 updates/s. Food depletion reduces workload, so this is not a direct comparison with Task 2.2 or a worst-case latency/FPS guarantee. Local benchmark pending. The 30 Hz target is a proposed headless throughput acceptance threshold.

## Limitations and review findings

No metabolism, aging, death, reproduction or regeneration. Resource competition alone is not natural selection. Endpoint contact can miss swept intersections. Shared RNG and perception ordering mean arbitrary reordering of the whole simulation need not preserve trajectories. Unique IDs, valid radii and single-threaded ownership are assumed. Public mutable state can bypass validation; direct Food construction does not validate all inputs. Extreme floating-point values can lose small energy increments or overflow; ordinary default-scale accounting is verified, not exact arbitrary-scale conservation. A failed transfer preserves that food but earlier transfers in the same update are not rolled back. Contact and perception scans are O(NF), with additional sorting and list removal costs. No optimization is proposed without profiling.

## Release checklist

- [x] Integration locally accepted.
- [x] Reconstructed headless regression and extended verification passed.
- [x] Local regression and extended verification rerun; benchmark recorded.
- [x] Documentation reviewed and committed.
- [xgi] Pull request reviewed and squash merged; local main synchronized and tested.

Historical Task 2.2 documentation is preserved. No new dependencies or phase tag planned.
