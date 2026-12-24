# EvoWorld

A modular 2D artificial-life and evolution simulator built with Python.

## Project overview

EvoWorld aims to demonstrate evolution emerging from inherited variation, mutation, resource competition and differential reproduction. The planned initial reproduction model is asexual. Phase 1 established the technical foundation. Phase 2 supports exploration, food pursuit and automatic food consumption; organisms acquire and spend energy, with energy-dependent movement. Chronological aging, automatic starvation and old-age mortality are implemented. Phase 3 adds immutable numerical genomes and genome-backed individual traits. Reproduction, parental inheritance, mutation and evolutionary adaptation across generations are not yet implemented.

## Development status

**Phase 3 — Genetics and reproduction (in progress).** Phase 1 was released as `v0.1.0` (59 tests), Phase 2 as `v0.2.0` (579 tests, commit `34befaa`). Task 3.1 is merged at `3b31132` (643 tests). Task 3.2 implementation and scientific verification are accepted at `3f0bbf9` on `feature/genome-integration` (782 Windows tests); documentation and merge remain pending. See the [Task 3.2 report](docs/task-3.2-genotype-phenotype.md), [genetics ADR](docs/decisions/ADR-GENETICS-001.md) and [roadmap](docs/roadmap.md). Task 3.3 sensory expenditure is next, after authorized integration.

See the [Phase 1 report](docs/phase1-completion-report.md), [Task 2.2 report](docs/task-2.2-food-detection.md), [Task 2.3 report](docs/task-2.3-food-consumption.md), [energy model and release report](docs/task-2.4-energy.md), and [calibration report](docs/task-2.4.8-calibration.md).

## Getting started (Windows / VS Code)

Use Python 3.12 (the accepted Windows development environment). Open the project folder in VS Code and run these commands in PowerShell. For an existing virtual environment, skip its creation.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pytest -q
python main.py
```

The requirements file is preserved from the development snapshot; a fresh dependency installation has not been verified in the report environment. Use your existing working environment if available.

The window should show blue organisms and green food on a dark background. Press V to toggle vision circles and target lines (off at startup). Close with Escape or the window close button. Organisms explore when no food is visible, pursue nearby food and consume it on contact after movement. Food disappears and organisms retarget on the next update. Organisms can overlap; depleted food does not regenerate.

## Configuration

Defaults are defined in `simulation/settings.py`:

| Setting | Default |
| --- | --- |
| World and window dimensions | 1200 × 800 |
| Initial organisms | 100 |
| Initial food items | 200 |
| Rendering FPS limit | 60 |
| Simulation updates per second | 30 |
| Random seed | 42 |
| Organism radius | 6 |
| Movement speed | 40.0 units/s |
| Random turn rate | 2.0 radians/s |
| Vision range | 100.0 units |
| Food radius | 3 |
| Food energy value | 25.0 EU |
| Initial organism energy | 100.0 EU |
| `basal_metabolic_rate` | 0.5 EU/s |
| `movement_energy_cost` | 0.02 EU/world unit |
| `max_lifespan` | 300 simulation seconds |
| `reproduction_threshold` | 150 EU (stored, not active) |
| `basal_metabolism_multiplier` | 1.0 |

Food transfers its full stored energy to the winning organism. There is no energy cap. Basal and movement expenditure reduce reserves; organisms may consume reachable food before the end-of-step mortality checkpoint. Exact-zero energy at that checkpoint causes starvation; reaching maximum lifespan causes old-age death unless starvation takes precedence.

### Genetic configuration and migration

Initial genomes are constructed from Settings; each organism has its own immutable genome with equal initial values by default. Individual traits are read-only properties. The five genetic settings have inclusive bounds:

| Setting | Genome field | Range |
|---|---|---|
| `movement_speed` | `speed` | 0–120 units/s |
| `vision_range` | `vision_range` | 0–300 units |
| `organism_radius` | `radius` | 1–20 units (integer setting; fractional genomes allowed) |
| `basal_metabolic_rate` | `basal_metabolic_rate` | 0.1–2.0 EU/s |
| `reproduction_threshold` | `reproduction_threshold` | 50–500 EU |

Invalid genetic settings fail at construction even with zero initial organisms. These are provisional engineering bounds, not empirically calibrated biological limits. EU is an abstract energy unit. The non-inherited metabolism multiplier is finite and nonnegative. Effective basal rate is the individual's genetic rate times this multiplier.

The former `Settings(basal_metabolic_rate=0)` is invalid. To disable basal and movement costs in a controlled headless experiment without altering genes:

```python
from simulation.settings import Settings
from simulation.simulation import Simulation

sim = Simulation(Settings(
    basal_metabolism_multiplier=0,
    movement_energy_cost=0,
))
```

This does not disable mortality. See [migration details](docs/task-3.2-genotype-phenotype.md#9-migration-and-compatibility) for the genome-based organism constructor and historical benchmark compatibility.

## Architecture

```text
main.py                     # Application loop and event handling
simulation/
  settings.py               # Immutable configuration
  simulation.py             # Controller, fixed-step scheduling and energy ledger
  world.py                  # Coordinates, boundaries and random positions
  geometry.py               # Physical contact calculations
organisms/
  organism.py               # Individual organism data and safe energy operations
  population.py             # Initial population, IDs and safe removal
  mortality.py              # Death classification and immutable records
  behavior.py              # Exploration, food detection and pursuit
  genome.py                # Immutable validated genome
  genetics.py              # Future inheritance and mutation
environment/               # Food data, ownership and consumption
visualization/             # Pygame renderer; future dashboard
analytics/                 # Future statistics
tests/                     # Automated tests
docs/                      # Milestone documentation
```

`Simulation` owns a shared world, environment and population. The world uses the simulation's seeded random generator. `main.py` supplies elapsed milliseconds to `Simulation.advance()` and passes entity collections to the renderer. The simulation core does not import Pygame. Rendering and simulation updates have separate rates.

## Headless use and tests

```python
from simulation.simulation import Simulation

sim = Simulation()
for _ in range(1000):
    sim.update()
print(sim.step_count)  # 1000
```

Run `python -m pytest -q` from the project root. Accepted Task 3.2 feature-branch regression: 782 tests (including four Pygame tests); local acceptance reported passing. Historical Phase 2 baseline: 579. Tests cover initialization, boundaries, unique IDs, seeded reproducibility, fixed-step scheduling, perception, pursuit, debug independence and extended stability. There is no command-line headless mode yet.

## Technology and roadmap

Python, Pygame, pytest and Git are the foundation. NumPy and Matplotlib are planned for numerical work and analytics; JSON is planned for persistence.

1. Foundation — implemented; see historical report.
2. Survival — movement, food detection, consumption, energy, aging and death.
3. Genetics and reproduction — genome and phenotype implemented; sensory expenditure, reproduction, inheritance and mutation planned.
4. Natural selection — competition and adaptation.
5. Complex ecosystem — predation and diversification.
6. Advanced behavior — evolved strategies and neural networks.
7. Complete application — persistence, analytics, optimization and testing.

Do not interpret Phase 1 as a completed evolutionary MVP.

## Phase 2 — Task 2.1

Persistent random movement uses 40 units/s and a maximum random turning rate of 2 radians/s. Boundaries clamp organism centers and reflect headings. The fixed-step clock remains at 30 updates/s; the application calls `clock.tick()` once per frame. At Task 2.1, food and population size remained unchanged. Task 2.1 local verification was confirmed.

## Phase 2 — Task 2.2

Each fixed update selects the nearest food within an organism's inclusive circular vision range. Equal-distance ties prefer the first food in collection order. Without a target, persistent random exploration continues; otherwise movement is directly towards food, limited to the remaining distance. Targets are recalculated each update. Debug rendering uses the same detection rule at the current rendered position without mutating ecosystem state.

Local headless benchmark: median 0.7257 seconds for 300 default updates (413.40 updates/s, as reported by the user). This exceeds the 30 Hz simulation target; it is not a graphical FPS measurement. See the [Task 2.2 report](docs/task-2.2-food-detection.md) for details.

## Phase 2 — Task 2.3

Each fixed update moves all organisms before resolving contact and competition. Contact includes touching circle boundaries. Food is processed by ascending ID; the closest eligible center wins, with seeded random selection among distances within 1e-9 world units of the minimum. Each food is single-use; an organism may consume multiple foods in one step. The environment transfers energy and removes food. The default initial modeled energy total is 15,000 EU. In Task 2.3 (and Task 2.4 with both costs disabled), it remains constant within floating-point precision.

Run `python -m scripts.verify_food_consumption` from the repository root for extended headless checks and a timing baseline. The benchmark includes resource depletion and is not a worst-case or graphical FPS measurement. See the Task 2.3 report for limitations and release checks.

## Phase 2 — Task 2.4

Each fixed step reserves basal energy, limits movement to the affordable distance, resolves food contact after all organisms move, then settles basal and movement costs. Food is an internal transfer; expenditure is a tracked sink. Historically both costs could be set to zero; on the current checkout use `basal_metabolism_multiplier=0` and `movement_energy_cost=0`. This disables those expenditures, not mortality. See the [energy model](docs/task-2.4-energy.md) for equations, accounting interfaces, limitations and verification commands. [ADR-ENERGY-001](docs/decisions/ADR-ENERGY-001.md) records deferred Phase 3 sensory expenditure.

## Phase 2 — Task 2.5

Each completed step advances age after feeding and energy settlement, classifies mortality, records deaths and removes dead organisms. Starvation takes precedence over old age. Remaining energy at death leaves the modeled inventory; no carcasses or recycling exist. The simulation continues after extinction.

Run the verification commands from the project root (calibration may take several minutes):

```powershell
python -m pytest -q
python -m scripts.verify_energy_expenditure
python -m scripts.verify_food_consumption
python -m scripts.verify_mortality
python -m scripts.calibrate_energy
```

Current Task 3.2 expected: 782 tests with Pygame (historical Phase 2: 579), eight energy scenarios, six food scenarios, E1–E10 and 30 calibration experiments. See the [final review](docs/task-2.5-aging-and-death.md) for limitations, results and release gates. Historical reports describe their original checkpoints; later mortality behavior supersedes earlier immortality assumptions.

## Phase 3 — Tasks 3.1 and 3.2

The genome is authoritative for speed, vision, radius, basal rate and reproduction threshold. Individual basal expenditure is reserved before movement, food is resolved after movement, and actual expenditure and mortality are settled as before. Temporary local caching preserves the tested trajectories without duplicating phenotype state. Vision has no direct maintenance cost yet; body size and basal metabolism lack physiological trade-offs. Differential survival is verified, not evolutionary adaptation across generations.

Accepted local evidence at `3f0bbf9`: 782 tests, 54/54 legacy experimental categories/cases, 14/14 dedicated genetic and food interaction tests, and 3,612 successful projected-state comparisons across three matched sessions. Relative throughput was 97.44%, 95.45%, and 97.39% (median 97.39%; all exceed the mandatory 90% and preferred 95% thresholds). These are headless matched comparisons, not GUI FPS. The projection omits direct basal-rate and reproduction-threshold fields (R04); full genetic-state comparison remains deferred.

For matched Task 3.2 verification, create a clean historical reference worktree if one does not already exist:

```powershell
git worktree add --detach ..\EvoWorld-task-3.1-reference 3b31132
python -m scripts.benchmark_genetics --baseline ..\EvoWorld-task-3.1-reference
```

Use the same activated interpreter for both checkouts. The historical `scripts.benchmark_energy.py` requires the Phase 2 checkout and is intentionally blocked on the current implementation.

## Documentation index

- [Development roadmap](docs/roadmap.md)
- [Task 3.1 genome report](docs/task-3.1-genome.md) (historical)
- [Task 3.2 technical and scientific report](docs/task-3.2-genotype-phenotype.md)
- [ADR-GENETICS-001](docs/decisions/ADR-GENETICS-001.md)
- [ADR-ENERGY-001](docs/decisions/ADR-ENERGY-001.md) (next sensory expenditure design)

Historical reports preserve their original checkpoint status and instructions; use this README and the current roadmap for current status.
