# Task 3.2 — Genotype–phenotype integration

- Project: EvoWorld
- Technical source: `3f0bbf989146f4dbc609a1034e3e562bc7b5821e`
- Status: implementation and engineering verification accepted; documentation and merge pending.
- Documentation checkpoint: 3.2.5.3 integration; technical and scientific sections accepted locally, integration acceptance and merge pending.
- Navigation: [README](../README.md) · [Roadmap](roadmap.md) · [ADR-GENETICS-001](decisions/ADR-GENETICS-001.md) · [ADR-ENERGY-001](decisions/ADR-ENERGY-001.md)

Technical reference: Sections 1–10. Scientific evidence and limitations: Sections 11–17.

## 1. Purpose and scope

Connect the five numerical genes introduced in Task 3.1 to organism behavior and energy expenditure without changing the default ecosystem trajectory. The numerical genome is a simplified genotype, not a model of DNA or gene expression networks. Reproduction, mutation, initial genetic variation and sensory maintenance are outside this task.

## 2. Architecture

`simulation/settings.py` defines defaults and genetic boundaries. `organisms/genome.py` defines the immutable genome. `organisms/organism.py` exposes its traits as read-only properties while retaining mutable position, heading, energy and age. `organisms/population.py` constructs initial organisms. `organisms/behavior.py` uses inherited speed and vision; `environment/environment.py` uses inherited radius for contact; `simulation/simulation.py` uses inherited basal rate for expenditure. The simulation core remains independent of rendering.

The mapping is one-to-one: each numerical gene directly supplies its phenotype. Reproduction threshold is exposed but not acted upon. There are no persistent duplicate phenotype fields.

## 3. Genome ownership

`Genome` is a frozen dataclass. Construction and `dataclasses.replace()` validate all five genes. `Organism` is a mutable dataclass with `genome: Genome = field(default_factory=Genome)`. Its constructor validates that the genome is a Genome instance. Each default construction obtains a separate genome.

`_GenomeProtection` is a data descriptor installed on `Organism.genome` after dataclass constructor generation. Its `__get__` retrieves the instance dictionary entry; `__set__` allows initial assignment only; `__delete__` rejects deletion. Other attribute writes use normal Python behavior. The five phenotype properties have no setters. This is normal API protection, not a security boundary against deliberate internal-state manipulation.

Copying, pickling, equality, representation and dataclass replacement have targeted tests. `dataclasses.replace(organism)` creates a new instance and resets `age_steps` because that field has `init=False`; it is not a general lifecycle cloning or persistence API. Future offspring should be constructed explicitly.

## 4. Configuration contract

| Settings field | Genome field | Default | Inclusive bounds | Unit |
|---|---|---:|---|---|
| movement_speed | speed | 40 | 0–120 | world units/s |
| vision_range | vision_range | 100 | 0–300 | world units |
| organism_radius | radius | 6 | 1–20 | world units |
| basal_metabolic_rate | basal_metabolic_rate | 0.5 | 0.1–2.0 | EU/s |
| reproduction_threshold | reproduction_threshold | 150 | 50–500 | EU |

`GENE_BOUNDS` is a read-only mapping (`MappingProxyType`). Both `Settings.__post_init__` and `Genome.__post_init__` use `validate_gene`. The validator rejects booleans, non-int/float inputs and values outside the inclusive interval (including NaN and infinity). Initial radius must additionally be a positive integer; individual genome radii may be fractional. These bounds are provisional engineering constraints, not calibrated biological limits.

The B01 correction at `3f0bbf9` closes the former validation gap: invalid initial genetic values now fail at Settings construction even with zero initial organisms. Genome validation remains necessary for independently constructed genomes.

Non-inherited controls include `basal_metabolism_multiplier` (default 1.0, finite nonnegative), `movement_energy_cost` (default 0.02 EU/world unit, finite nonnegative), turn rate, lifespan and update frequency. The default initial reserve is 100 EU, food contains 25 EU, lifespan is 300 s and update frequency is 30 Hz. Validation is distributed across Settings and the relevant simulation components; this task does not claim complete validation of every configuration field.

## 5. Initialization and behavior

`Simulation` creates one seeded `random.Random` instance (default seed 42), then World, Environment and Population. Population assigns sequential initial IDs, samples positions and headings using the world RNG, and constructs a separate `Genome.from_settings(settings)` for each organism. Genome construction consumes no random draws. All initial genomes have equal values; there is no automatic genetic variation.

`find_nearest_food` compares squared center distances with squared vision range, includes the exact boundary, and retains the first item on equal distance. Without visible food, persistent random movement changes heading and clamps/reflects at world boundaries. With a target, directed movement is limited by speed, distance to food and affordable distance. Contact uses the sum of organism and food radii.

## 6. Individual metabolism and energy accounting

For organism i, requested basal expenditure is `B_i * dt * M_b`, where B_i is inherited basal rate, dt is `1 / updates_per_second`, and M_b is the non-inherited multiplier. This is the actual multiplication order in the source. Requested movement expenditure is `c * d`, where c is movement cost and d is actual endpoint displacement after movement and boundary handling, not the unconstrained proposed path length.

Before movement, reserve `min(energy, basal_requested)`; the remaining budget divided by movement cost is the distance limit. Zero movement cost gives an infinite limit. The update precomputes all basal requests and checks finiteness before movement. It validates stored energy and accounting totals, previews the representable movement debit and rolls back that organism's position and heading if the proposed movement cannot be paid accurately. This rollback does not restore RNG state.

Update order:

1. Validate energy inventory and accounting totals; calculate basal requests.
2. Detect food and move within the pre-feeding energy budget.
3. Resolve food competition and transfer food energy.
4. Settle basal then movement expenditure, recording actual debits.
5. Advance age, remove dead organisms, record mortality outflow and counts.
6. Calculate energy residual and increment the completed step counter.

Food can therefore rescue an organism before settlement and mortality, but cannot fund movement earlier in the same step. `energy_after_spending` caps debit at available energy and uses `math.nextafter` when rounding would overspend. Food gains are checked for representability before removal. The per-step residual is `stored_after - stored_before + actual_basal + actual_movement + mortality_outflow`; internal food transfers cancel. The model has no food regeneration or reproduction energy flow yet. Updates are not fully transactional on unexpected exceptions.

Example: with basal rate 0.5 EU/s, multiplier 1, dt 1 s and reserve 1.25 EU, the movement budget is 0.75 EU, allowing 37.5 units at cost 0.02 EU/unit. With rate 1 EU/s the same reserve allows 12.5 units. These are theoretical limits before geometry and numerical safeguards.

## 7. Performance engineering

The original local median paired throughput was 68.23% of Task 3.1, below the mandatory 90% threshold. Profiling identified repeated inherited-property reads and global attribute interception. The accepted changes preserve the scientific rules and exact tested trajectories.

| Stage | Decision | Local median paired throughput |
|---|---|---:|
| Original | Genome-backed integration | 68.23% |
| O1 | Cache inherited radius once per food allocation operation | 78.70% |
| O2 | Replace global attribute interception with genome-specific descriptor | 84.03% |
| O3 | Cache speed locally in movement functions | 84.33% |
| O4 | Basal calculation experiments deferred; no production change | 84.33% (retained O3 evidence) |
| O5 | A2 cache organism positions/x and food position/x/radius | 97.33% |
| B01 correction | Shared configuration validation | 97.39% |

O2 Strategy A (simplified global setter) was not adopted. O4 single-loop validation and conversion removal did not demonstrate sufficiently robust benefit; numerical safeguards remain intact. O5 A1 cached position tuples; A2 additionally cached organism x and was selected after isolated tests (reported +7.46% versus control in the reference experiment). Further detection and conditional cache experiments were closed without implementation. No spatial index, vectorization, parallelism or dependency was added.

Food allocation sorts organisms and food by ID. The local cache assumes unique IDs, fixed positions and single-threaded execution for the operation. Broad-phase rejection uses squared x distance; exact `circles_touch` remains authoritative. `math.dist` ranks contacting candidates; near ties use absolute tolerance 1e-9, relative tolerance zero, and the shared seeded RNG only when multiple candidates qualify. Final consumption rechecks live contact and food identity. Multiple items may be consumed per step. No cache persists between calls.

The local stage measurements are separate sessions, not isolated causal estimates. The standalone food benchmark is supplementary and not the matched acceptance workload.

## 8. Verification tooling and accepted evidence

`tests/test_genome.py`, `test_phenotype.py`, `test_genome_protection.py`, `test_population.py`, `test_individual_metabolism.py`, `test_genetic_settings.py`, `test_genetic_experiments.py` and `test_food_interaction_equivalence.py` cover the relevant contracts alongside the legacy suite.

`scripts/benchmark_genetics.py` compares separate checkouts using the same interpreter, 300 updates, five timing repetitions, alternating order and median times. Initialization is excluded. G9 compares candidate replay; G10 compares historical and candidate state. Each checks 301 snapshots in default and mortality scenarios, including RNG state, projected organisms, food, ledgers and death records. Settings are compared after normalizing the historical missing multiplier to 1.0. The mortality scenario requires actual deaths. The script does not authenticate the baseline Git commit; verify it separately.

R04 limitation: the projection includes speed, radius and vision but not basal rate or reproduction threshold directly. It is not a complete genetic-state hash. Keep the historical common projection and introduce a complete within-version projection during Task 3.5 or 3.8.

Accepted Windows report for `3f0bbf9`: 782 tests, 54 legacy experiments, 14 dedicated genetic/interaction tests (included in the regression), GUI pass, all G9/G10 comparisons in three sessions. Detailed scientific interpretation is reserved for 3.2.5.2.

| Session | Historical updates/s | Candidate updates/s | Reported ratio |
|---|---:|---:|---:|
| 1 | 554.43 | 540.24 | 97.44% |
| 2 | 543.53 | 518.82 | 95.45% |
| 3 | 542.71 | 528.55 | 97.39% |

Median paired ratio 97.39%; all sessions exceed mandatory 90% and preferred 95%. Standalone food benchmark 546.01 updates/s. These are user-reported local measurements, not measurements performed during documentation. A fresh archive regression during documentation returned 778 passed, 1 skipped (visualization module unavailable in the reference environment).

## 9. Migration and compatibility

Use `Organism(organism_id=1, position=(100.0, 100.0), genome=Genome(speed=60.0))` instead of passing speed/radius/vision directly to the organism constructor. Read traits through properties; do not assign them or replace the genome on an existing organism. To create another genome use `dataclasses.replace(parent.genome, speed=...)` and construct a new organism explicitly.

Use `Settings(basal_metabolism_multiplier=0.0)` to disable basal expenditure. For a homogeneous controlled experiment requiring effective rate r with default gene 0.5, use multiplier `r / 0.5`; this scales all individual rates, so it is not an absolute rate override for heterogeneous populations. A genetic rate of zero is invalid. The historical `scripts/benchmark_energy.py` now exits with an explanatory argparse diagnostic on the genome-backed checkout; run the original Phase 2 comparison from its historical checkout instead. Use `python -m scripts.benchmark_genetics --baseline ../EvoWorld-task-3.1-reference` for Task 3.2; the approved historical commit is `3b31132`.

## 10. Engineering findings and future work

B01 configuration consistency and R01 historical benchmark diagnostic are resolved; R02 limited cleanup is complete. R03 documentation is in progress. R04 is deferred as above. The engineering review is accepted, but merge requires separate authorization.

No reproduction, mutation or initial variation is implemented. Vision has no direct maintenance cost yet, radius has no size-dependent metabolic cost, and low basal metabolism lacks a compensating physiological disadvantage. Differential survival is not evidence of evolutionary adaptation across generations. Task 3.3 follows [ADR-ENERGY-001](decisions/ADR-ENERGY-001.md); maintenance settlement priority and insufficient-energy sensory behavior require design approval. See [ADR-GENETICS-001](decisions/ADR-GENETICS-001.md) for architectural rationale.

## 11. Scientific model and assumptions

The five numerical genes represent potentially heritable traits, not molecular DNA, alleles at biological loci, gene regulation or developmental processes. Phenotype expression is direct and constant over an organism's lifetime. Position, heading, energy and age are dynamic state rather than genes. The default initial population is genetically homogeneous; heterogeneous genomes in controlled tests are constructed explicitly, not produced by inheritance or mutation.

Movement is rule-based, vision is a circular distance test, and feeding requires circular physical contact. Food transfers stored energy to organisms; maintenance and locomotion remove energy from the tracked inventory. The current model has a finite initial food pool, no reproduction or food regeneration, and mortality from starvation or age. EU is an abstract simulation unit, not an empirically calibrated physical energy unit. Reproduction threshold is exposed but has no behavioral effect.

## 12. Controlled genotype–phenotype experiments (G1–G8)

Source: [`tests/test_genetic_experiments.py`](../tests/test_genetic_experiments.py). The shared scene uses no initial population or food, explicitly inserts organisms at (100, 100 + 200i), uses one-second updates, zero turning, and initial energy 100 EU. Basal multiplier and movement cost are zero unless explicitly enabled. Unspecified genes use their defaults. These are deterministic controlled checks, not statistical estimates of biological effect sizes.

| ID | Procedure and controlled contrast | Asserted outcome (accepted) | Interpretation and limitation |
|---|---|---|---|
| G1 | Two genomes (20, 50, 4, 0.5, 120) and (60, 150, 8, 1, 200), in gene order speed, vision, radius, basal rate, threshold; one update | All five properties equal their genome values; genome identity retained | Direct expression; does not test parental transmission or threshold behavior |
| G2 | Speeds 20 and 60, no food, one update | Displacements 20 and 60 units | Speed controls movement in an unobstructed, energy-unlimited scene; not a universal feeding advantage |
| G3 | Vision 50 and 150; food 75 units perpendicular to initial heading for each organism | Positions (140,100) and (100,340) after one update | Longer vision enables pursuit in this geometry; no sensory cost tested |
| G4 | Stationary radii 4 and 8; food radius 3, center distance 9, 25 EU each | Energies 100 and 125; only first food remains | Contact reach differs with size; no size-dependent cost |
| G5 | Stationary basal rates 0.5 and 1 EU/s, multiplier 1, ten updates | Energies 95 and 90; total basal expenditure 15 EU | Individual maintenance rate controls depletion |
| G6 | Stationary gene 0.8 EU/s; multiplier 0, 0.5, 1, 2; one update per case | Energy 100, 99.6, 99.2, 98.4 EU respectively; genome unchanged | Experimental control scales expenditure without altering genotype |
| G7 | Stationary basal rates 0.5 and 1, multiplier 1, no food, default lifespan 300 s | Both alive at 99 s; faster depletion dies at 100 s; slower at 200 s; two starvation deaths | Differential survival under isolated maintenance costs, not evolutionary adaptation |
| G8 | Speeds 20/60, basal rates 0.5/1, multiplier 1, movement cost 0.02, one 25 EU food at (120,100); 20 updates | Initial inventory 225 EU; per-step residual <= 1e-9 EU; cumulative ledger closes within 1e-9 EU; food consumed and movement expenditure positive | Accounting consistency with heterogeneous traits, not physical thermodynamic validation |

G6 has four parameter cases, so the eight categories comprise eleven pytest cases. All eleven are included in the accepted 14 dedicated genetic/interaction cases and in the full 782-test Windows regression. Outcomes above are assertions supported by the accepted pass report, not newly measured raw trajectories.

### 12.1 Analytical interpretation of G7

With no food, movement expenditure or earlier age death, and multiplier 1, energy follows `E(t) = max(0, E0 - B*t)`. The continuous depletion time is `T = E0/B`: 100/0.5 = 200 s and 100/1 = 100 s. Discrete settlement and age limits can affect observed mortality times in other scenes. Here the one-second clock and lifespan permit the asserted exact times. Lower maintenance expenditure is advantageous in this isolated experiment; it does not establish that lower metabolism is universally advantageous in nature or in future EvoWorld environments.

## 13. Reproducibility (G9–G10)

Source: [`scripts/benchmark_genetics.py`](../scripts/benchmark_genetics.py). G9 compares independent candidate processes; G10 compares the historical Task 3.1 checkout (`3b31132`) and candidate. Each uses the default scenario and a mortality scenario (no food, initial energy 2 EU, lifespan 3 s), checking initial state plus 300 updates. Settings are normalized for the historical absent multiplier. SHA-256 hashes of the common JSON state projection are compared; the mortality scenario requires actual deaths.

| Comparison | Per session | Three accepted sessions |
|---|---:|---:|
| G9 default | 301 | 903 |
| G9 mortality | 301 | 903 |
| G10 default | 301 | 903 |
| G10 mortality | 301 | 903 |
| Total | 1204 | 3612 |

All comparisons passed in the user's final report for `3f0bbf9`. This supports deterministic replay and historical compatibility for the tested settings and projected state. R04: basal rate and reproduction threshold are not directly hashed; the projection is not a complete genome comparison. Other tests cover expression and immutability. Neither cross-platform bitwise reproducibility nor arbitrary configurations are established. Timing results in section 8 are separate performance evidence, not biological outcomes.

## 14. Food interaction verification (F1–F14)

The matrix combines existing regression tests, G3/G4/G8, the three focused cache/boundary tests and G9/G10. It is a requirements matrix, not fourteen additional pytest cases.

| ID | Requirement and evidence | Accepted outcome |
|---|---|---|
| F1 | Exact vision boundary; `test_food_detection.py` | Inclusive detection |
| F2 | `test_f2_next_float_outside_vision`: next representable float above 100 | Not detected |
| F3 | Nearest food; `test_food_detection.py` | Nearest visible item selected |
| F4 | Equal-distance detection; same module | First item retained |
| F5 | Exact contact; `test_physical_contact.py`, `test_food_competition.py` | Inclusive contact |
| F6 | `test_f6_next_float_outside_contact`: next float above 9 for radii 6 and 3 | No transfer; food, energy and RNG unchanged |
| F7 | Closest contacting competitor; `test_food_competition.py` | Closest eligible organism wins |
| F8 | Seeded ties and tolerance; same module | Seeded choice, stable ID ordering, expected RNG state |
| F9 | Multiple food items; same module and `test_food_consumption.py` | Multiple transfers without duplicate consumption |
| F10 | Heterogeneous vision and radii; G3/G4 and contact-before-distance test | Individual traits determine detection/contact |
| F11 | Empty food/population; competition and legacy food checks | Safe no-op |
| F12 | `test_f12_cache_rebuilt_after_position_changes`: two calls, changed positions and new food | Energies (125,100) then (125,110), remaining third food, total 240 EU, RNG unchanged |
| F13 | Energy accounting; competition tests, G8 and legacy scripts | Transfer and ledger invariants retained |
| F14 | Deterministic trajectory; G9/G10 | All tested projected snapshots match |

The cache is operation-local. F12 specifically guards against stale positions between calls; it does not establish safety for concurrent mutation during an operation. The three dedicated F tests plus eleven G cases passed locally (14/14). The remaining requirements are supported by the full regression and benchmark evidence.

## 15. Legacy scientific regression (54 accepted categories/cases)

All results in this section are retained from the final local verification report, not fresh script executions during documentation. The counts follow the established reporting convention: E1–E10 are categories with nested runs, not ten independent individual simulations. Calibration and mortality checks reuse some controlled-depletion procedures; do not treat the total as 54 statistically independent observations.

### 15.1 Food consumption (6/6)

Source: [`scripts/verify_food_consumption.py`](../scripts/verify_food_consumption.py). Basal multiplier and movement cost are zero.

| Cases | Seed(s) | Population | Food | Updates |
|---|---|---:|---:|---:|
| 1–3 | 42, 123, 999 | 100 | 200 | 1800 |
| 4 | 42 | 0 | 200 | 300 |
| 5 | 42 | 100 | 0 | 300 |
| 6 | 42 | 0 | 0 | 300 |

Each compares two seeded simulations, checks food count nonincrease, energy conservation, valid positions and nonnegative finite energy, unchanged population count, RNG equality and step count; nonempty populated food scenes must consume food. The separate timing loop is not a seventh experiment. Final reported standalone throughput: 546.01 updates/s.

### 15.2 Extended energy expenditure (8/8)

Source: [`scripts/verify_energy_expenditure.py`](../scripts/verify_energy_expenditure.py). Cases 1–6 repeat the seed/population/food/update matrix above with effective basal rate 0.5 EU/s, movement cost 0.02 EU/unit and initial organism energy 100 EU. Case 7 uses seed 42, population 100, food 200, 300 updates, both costs disabled. Case 8 uses seed 42, population 100, no food, 300 updates, normal costs and initial energy 1 EU.

Checks include per-step and cumulative energy balance (relative tolerance 1e-9, absolute 1e-8 EU), deterministic replay, nonnegative energy, valid positions, population/death counts, death records and mortality outflow. Effective basal rates in these homogeneous scenes are controlled by the multiplier rather than by invalid zero-valued genes.

### 15.3 Mortality and aging (E1–E10, all accepted)

Source: [`scripts/verify_mortality.py`](../scripts/verify_mortality.py).

| ID | Procedure and asserted result |
|---|---|
| E1 | Age-only, zero basal multiplier, lifespan 3 s; death at age 3 |
| E2 | Stationary controlled depletion, 30 Hz, basal 0.5, movement cost 0.02; matches theory within tested tolerance |
| E3 | Same with speed 40; depletion and starvation checks |
| E4 | Initial energy zero, 25 EU food in contact; survives step with 24.5 EU |
| E5 | Initial energy 0.5, lifespan 1 s; starvation takes precedence when both conditions apply |
| E6 | Lifespan 3 s, stationary maintenance 0.5; mortality outflow 98.5 EU |
| E7 | Continue E6 for ten updates; elapsed 13 s, one cumulative death, no new death records, undefined mean energy |
| E8 | Two identical scenes, 10 organisms, 20 food, lifespan 10 s, speed 40, 15 one-second updates; matching state, RNG, records and summaries |
| E9 | Seeds 42/123/999, nested food pools 0/100/200/400, 90 s; matched initial organisms/RNG and accounting checks; exploratory, no monotonic survival assertion |
| E10 | 15/30/60 Hz, stationary and moving depletion; lifespan 0.11 s expires at ceil(0.11*rate) steps |

E9 does not establish a quantitative food-density response without its raw outcome summaries. E10 verifies specified timestep contracts, not exact equivalence of arbitrary trajectories across update frequencies.

### 15.4 Energy calibration (30/30)

Source: [`scripts/calibrate_energy.py`](../scripts/calibrate_energy.py). Six controlled cases cross speeds 0 and 40 with update rates 15, 30 and 60 Hz. Initial energy 100 EU, effective basal 0.5 EU/s, movement cost 0.02 EU/unit, no food, no turning, enlarged world. Theoretical depletion is `100/(0.5 + 0.02*speed)` (200 s stationary, approximately 76.9231 s moving). The script checks energy against theory within 1e-8 EU, movement and basal settlement, starvation, ledger and depletion time within one timestep plus tolerance.

The 24 population cases cross each of the following eight treatments with seeds 42, 123 and 999. Initial population 100, initial energy 100 EU each, food energy 25 EU each. Initial organisms and RNG are matched by generating the largest food pool and subsetting it before time zero.

| Treatment | Food | Effective basal EU/s | Movement EU/unit |
|---|---:|---:|---:|
| 1 | 0 | 0.5 | 0.02 |
| 2 | 100 | 0.5 | 0.02 |
| 3 | 200 | 0.5 | 0.02 |
| 4 | 400 | 0.5 | 0.02 |
| 5 | 200 | 0.25 | 0.02 |
| 6 | 200 | 1 | 0.02 |
| 7 | 200 | 0.5 | 0.01 |
| 8 | 200 | 0.5 | 0.04 |

At 60, 120 and 180 s the script records energy summaries, survival, deaths, remaining food and expenditure. It checks per-step movement affordability, speed bounds, death bookkeeping, finite energy, food monotonicity and conservation. Undefined energy summaries after extinction remain undefined, not zero. Raw treatment summaries were not supplied in the final acceptance report; no numerical survival trends, effect sizes or optimal parameters are inferred. This is internal model calibration, not empirical biological calibration.

## 16. Scientific conclusions and limitations

The evidence supports direct genotype–phenotype expression, individual ecological performance, differential survival in controlled scenes and consistent numerical bookkeeping. It does not establish adaptation, reproductive fitness, speciation, or genetic drift. Differential mortality can change the trait distribution among survivors within a cohort; that alone does not demonstrate inherited change across generations. Reproduction and transmission are not implemented. Mutation is a source of variation, not a prerequisite for selection on existing heritable variation. Natural selection requires heritable differences associated with differential reproductive success; drift concerns stochastic changes in inherited variant frequencies, not merely random movement or food ties.

| ID | Limitation | Future dependency (not a new implementation commitment) |
|---|---|---|
| SL-01 | Vision lacks direct maintenance cost | Task 3.3; ADR-ENERGY-001 |
| SL-02 | Radius lacks size-dependent metabolic cost | Future ecological trade-off design |
| SL-03 | Lower basal rate lacks compensating physiological disadvantage | Future physiological trade-off design |
| SL-04 | Reproduction threshold has no behavioral effect | Task 3.4 |
| SL-05 | No parental transmission or mutation | Tasks 3.4–3.5 |
| SL-06 | Default initial population lacks genetic variation | Task 3.6 |
| SL-07 | No population genetic diversity analytics | Task 3.7 |
| SL-08 | Direct numerical mapping; no developmental or molecular genetics | Long-term model extension, if justified |
| SL-09 | Incomplete genetic snapshot projection (R04) | Task 3.5 or 3.8, subject to approval |
| SL-10 | No empirical biological calibration | Future scientific calibration |

Larger vision and radius can confer benefits without corresponding direct costs; lower basal rates reduce maintenance without a modeled physiological penalty. These asymmetries may bias future selection and must be considered before interpreting evolutionary outcomes. Movement already incurs distance-dependent expenditure. No claim is made that any trait is universally optimal.

## 17. Scientific acceptance and next steps

Accepted implementation: `3f0bbf9`. Local evidence: 782 automated tests, 14 dedicated cases included in that suite, 54 legacy categories/cases, 3612 projected snapshot comparisons, manual GUI verification, and three matched benchmark ratios above 95%. The evidence is reused under the approved unchanged-source condition. No new biological mechanisms, production changes or experimental parameters are introduced by this documentation. Task 3.3 must define sensory expenditure and settlement priority before implementation; subsequent reproduction, inheritance, variation and analytics will enable population-level evolutionary investigations. Documentation integration and merge authorization remain pending.
