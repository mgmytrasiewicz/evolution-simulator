"""Compare Task 2.4 throughput with a separate, unchanged Task 2.3 checkout.

Run from the Task 2.4 root:
    python -m scripts.benchmark_energy --baseline PATH_TO_TASK_2_3

Historical Phase 2 tool: use the original Task 2.4 checkout.
For genome-backed implementations, use scripts.benchmark_genetics instead.

Only update() is timed, excluding imports, construction, and rendering.
"""

import argparse
import json
from pathlib import Path
import platform
from statistics import median
import subprocess
import sys


STEPS = 300
REPETITIONS = 5
TARGET_RATIO = 0.95
MINIMUM_RATIO = 0.90

# Each worker imports the project from its own cwd in a fresh interpreter.
# Keep the worker compatible with the original 2.3 Settings class.
WORKER = """
from dataclasses import asdict, replace
import hashlib
import json
import sys
from time import perf_counter
from simulation.settings import DEFAULT_SETTINGS
from simulation.simulation import Simulation

mode, steps, operation = sys.argv[1:]
steps = int(steps)
settings = DEFAULT_SETTINGS
if mode == "disabled":
    settings = replace(settings, basal_metabolic_rate=0, movement_energy_cost=0)
sim = Simulation(settings)
if operation == "trace":
    digest = hashlib.sha256()
    for _ in range(steps):
        sim.update()
        state = (sim.step_count, sim.population.organisms, sim.environment.food,
                 sim.rng.getstate())
        digest.update(repr(state).encode("utf-8"))
    print(json.dumps({"digest": digest.hexdigest()}))
else:
    start = perf_counter()
    for _ in range(steps):
        sim.update()
    elapsed = perf_counter() - start
    print(json.dumps({"seconds": elapsed, "food_left": len(sim.environment.food),
                      "settings": asdict(settings)}))
"""


def worker(root: Path, mode: str, operation: str) -> dict:
    """Run one untimed setup and one timed workload in the selected checkout."""
    result = subprocess.run(
        [sys.executable, "-B", "-c", WORKER, mode, str(STEPS), operation],
        cwd=root, check=True, capture_output=True, text=True,
    )
    return json.loads(result.stdout)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path, required=True,
                        help="Separate checkout of the original 2.3 commit")
    args = parser.parse_args()
    from simulation.settings import DEFAULT_SETTINGS

    if hasattr(DEFAULT_SETTINGS, "basal_metabolism_multiplier"):
        parser.error(
            "Historical Phase 2 benchmark: run from the Task 2.4 checkout "
            "with a Task 2.3 baseline. For genome-backed Task 3.2, "
            "use python -m scripts.benchmark_genetics with a Task 3.1 baseline."
        )
    baseline = args.baseline.resolve()
    current = Path(__file__).resolve().parents[1]
    if baseline == current or not (baseline / "simulation" / "simulation.py").is_file():
        parser.error("--baseline must point to a separate EvoWorld 2.3 checkout")

    modes = {"baseline": baseline, "default": current, "disabled": current}
    times = {mode: [] for mode in modes}
    settings_by_mode = {}
    remaining = {mode: [] for mode in modes}
    print(f"Python {platform.python_version()}, {platform.platform()}")
    print(f"{REPETITIONS} fresh runs of {STEPS} updates per mode.")
    # Rotate ordering to make drift in machine load less biased.
    labels = tuple(modes)
    for repetition in range(REPETITIONS):
        offset = repetition % len(labels)
        for mode in labels[offset:] + labels[:offset]:
            result = worker(modes[mode], mode, "timed")
            times[mode].append(result["seconds"])
            settings_by_mode[mode] = result["settings"]
            remaining[mode].append(result["food_left"])

    energy_keys = {"basal_metabolic_rate", "movement_energy_cost"}
    if energy_keys & settings_by_mode["baseline"].keys():
        parser.error("The baseline must predate energy expenditure.")
    assert all(
        {key: value for key, value in settings_by_mode[mode].items()
         if key not in energy_keys} == settings_by_mode["baseline"]
        for mode in ("default", "disabled")
    ), "Baseline and candidate settings differ outside energy parameters."
    assert settings_by_mode["default"]["basal_metabolic_rate"] == 0.5
    assert settings_by_mode["default"]["movement_energy_cost"] == 0.02

    for mode in labels:
        print(f"{mode:8s} seconds: " + ", ".join(f"{t:.6f}" for t in times[mode]))
        print(f"  median: {STEPS / median(times[mode]):.2f} updates/s; "
              f"remaining food: {remaining[mode]}")
    for mode in ("default", "disabled"):
        ratio = median(times["baseline"]) / median(times[mode])
        status = ("TARGET" if ratio >= TARGET_RATIO else
                  "MINIMUM" if ratio >= MINIMUM_RATIO else "BELOW MINIMUM")
        print(f"{mode}: {ratio:.2%} of baseline ({status})")

    # Compare every step, not only the final state. Do not time this check.
    old = worker(baseline, "baseline", "trace")
    disabled = worker(current, "disabled", "trace")
    assert old == disabled, "Zero-cost trajectory differs from Task 2.3."
    print("PASS exact zero-cost state/RNG trajectory (300 steps).")
    if any(median(times["baseline"]) / median(times[mode]) < MINIMUM_RATIO
           for mode in ("default", "disabled")):
        raise SystemExit("FAIL: throughput is below the 90% minimum.")
    print("PASS 90% throughput minimum in both modes.")


if __name__ == "__main__":
    main()
