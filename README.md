# EvoWorld

A modular 2D artificial-life and evolution simulator built with Python.

## Project overview

EvoWorld aims to demonstrate evolution emerging from inherited variation, mutation, resource competition and differential reproduction. The planned initial reproduction model is asexual. Phase 1 established the technical foundation. Phase 2 now supports exploration and food pursuit; organisms do not yet eat, age or reproduce.

## Development status

**Phase 2 — Survival:** Task 2.1 (random movement) complete; Task 2.2 (food detection) implemented and locally accepted, pending documentation review and merge. The user confirmed 128 passing tests and all manual acceptance checks on Windows.

See the [Phase 1 completion report](docs/phase1-completion-report.md) for historical evidence and the [Task 2.2 completion report](docs/task-2.2-food-detection.md) for current behavior, acceptance evidence and limitations. Next planned task: Phase 2, Task 2.3 — Food Consumption, after Task 2.2 is merged.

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

The window should show blue organisms and green food on a dark background. Press V to toggle vision circles and target lines (off at startup). Close with Escape or the window close button. Organisms explore when no food is visible, pursue nearby food and stop at its center. Several organisms may overlap at a resource because food is not consumed yet.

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

Food energy is stored but not consumed yet.

## Architecture

```text
main.py                     # Application loop and event handling
simulation/
  settings.py               # Immutable configuration
  simulation.py             # Controller, clock and fixed-step scheduling
  world.py                  # Coordinates, boundaries and random positions
organisms/
  organism.py               # Individual organism data
  population.py             # Initial population and IDs
  behavior.py              # Exploration, food detection and pursuit
  genome.py, genetics.py   # Future mechanics
environment/               # Food data and environment initialization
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

Run `python -m pytest -q` from the project root. Task 2.2 local acceptance baseline: 128 passing tests (including three Pygame tests). Tests cover initialization, boundaries, unique IDs, seeded reproducibility, fixed-step scheduling, perception, pursuit, debug independence and extended stability. There is no command-line headless mode yet.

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

Persistent random movement uses 40 units/s and a maximum random turning rate of 2 radians/s. Boundaries clamp organism centers and reflect headings. The fixed-step clock remains at 30 updates/s; the application calls `clock.tick()` once per frame. Food and population size remain unchanged. Task 2.1 local verification was confirmed.

## Phase 2 — Task 2.2

Each fixed update selects the nearest food within an organism's inclusive circular vision range. Equal-distance ties prefer the first food in collection order. Without a target, persistent random exploration continues; otherwise movement is directly towards food, limited to the remaining distance. Targets are recalculated each update. Debug rendering uses the same detection rule at the current rendered position without mutating ecosystem state.

Local headless benchmark: median 0.7257 seconds for 300 default updates (413.40 updates/s, as reported by the user). This exceeds the 30 Hz simulation target; it is not a graphical FPS measurement. See the [Task 2.2 report](docs/task-2.2-food-detection.md) for details.
