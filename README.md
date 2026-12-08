# EvoWorld

A modular 2D artificial-life and evolution simulator built with Python.

## Project overview

EvoWorld aims to demonstrate evolution emerging from inherited variation, mutation, resource competition and differential reproduction. The planned initial reproduction model is asexual. Phase 1 established the technical foundation. Phase 2 now supports exploration, food pursuit and automatic food consumption; organisms acquire energy but do not yet spend it, age or reproduce.

## Development status

**Phase 2 — Survival:** Tasks 2.1 and 2.2 complete and merged. Task 2.3 (food consumption) implemented and locally verified through integration (223 passing tests); comprehensive verification and merge are pending.

See the [Phase 1 report](docs/phase1-completion-report.md), [Task 2.2 report](docs/task-2.2-food-detection.md) and [Task 2.3 report](docs/task-2.3-food-consumption.md). Next planned mechanic: energy expenditure and metabolism, after Task 2.3 closure.

## Getting started (Windows / VS Code)

Open the project folder in VS Code and run these commands in PowerShell. For an existing virtual environment, skip its creation.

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
| Food energy value | 25.0 |
| Initial organism energy | 100.0 |

Food transfers its full stored energy to the winning organism. There is no energy cap or expenditure yet.

## Architecture

```text
main.py                     # Application loop and event handling
simulation/
  settings.py               # Immutable configuration
  simulation.py             # Controller, clock and fixed-step scheduling
  world.py                  # Coordinates, boundaries and random positions
  geometry.py               # Physical contact calculations
organisms/
  organism.py               # Individual organism data
  population.py             # Initial population and IDs
  behavior.py              # Exploration, food detection and pursuit
  genome.py, genetics.py   # Future mechanics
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

Run `python -m pytest -q` from the project root. Task 2.3 integration local acceptance baseline: 223 passing tests (including four Pygame tests). Tests cover initialization, boundaries, unique IDs, seeded reproducibility, fixed-step scheduling, perception, pursuit, debug independence and extended stability. There is no command-line headless mode yet.

## Technology and roadmap

Python, Pygame, pytest and Git are the foundation. NumPy and Matplotlib are planned for numerical work and analytics; JSON is planned for persistence.

1. Foundation — implemented; see historical report.
2. Survival — movement, food detection, consumption, energy, aging and death.
3. Genetics and reproduction — inheritance and mutation.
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

Each fixed update moves all organisms before resolving contact and competition. Contact includes touching circle boundaries. Food is processed by ascending ID; the closest eligible center wins, with seeded random selection among distances within 1e-9 world units of the minimum. Each food is single-use; an organism may consume multiple foods in one step. The environment transfers energy and removes food. The default modeled energy total is 15,000 units and remains constant during valid ordinary runs, within floating-point precision.

Run `python -m scripts.verify_food_consumption` from the repository root for extended headless checks and a timing baseline. The benchmark includes resource depletion and is not a worst-case or graphical FPS measurement. See the Task 2.3 report for limitations and release checks.
