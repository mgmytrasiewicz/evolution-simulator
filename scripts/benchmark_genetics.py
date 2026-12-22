"""Compare Task 3.1 and genome-backed simulation in isolated processes."""
import argparse
import json
from pathlib import Path
from statistics import median
import subprocess
import sys

STEPS = 300
REPETITIONS = 5
WORKER = '''
from dataclasses import asdict, replace
import hashlib
import json
import sys
from time import perf_counter
from simulation.settings import DEFAULT_SETTINGS
from simulation.simulation import Simulation

operation, scenario = sys.argv[1:]
settings = DEFAULT_SETTINGS
if scenario == "mortality":
    settings = replace(settings, initial_food_count=0, max_lifespan=3,
                       initial_organism_energy=2)
sim = Simulation(settings)
config = asdict(settings)
config.setdefault("basal_metabolism_multiplier", 1.0)

def state():
    organisms = [(o.organism_id, o.position, o.heading, o.speed, o.radius,
                  o.vision_range, o.energy, o.age_steps, o.max_lifespan,
                  o.updates_per_second) for o in sim.population.organisms]
    food = [(f.food_id, f.position, f.radius, f.energy) for f in sim.environment.food]
    ledger = {k: v for k, v in vars(sim).items()
              if k.startswith(("last_", "cumulative_")) and k != "last_death_records"}
    deaths = [(r.organism_id, r.cause.value, r.age, r.energy_at_death,
               r.step, r.simulation_time) for r in sim.last_death_records]
    return [sim.step_count, organisms, food, ledger, deaths, sim.rng.getstate()]

if operation == "trace":
    hashes = []
    for step in range(301):
        if step:
            sim.update()
        payload = json.dumps(state(), sort_keys=True, allow_nan=False)
        hashes.append(hashlib.sha256(payload.encode()).hexdigest())
    print(json.dumps({"settings": config, "hashes": hashes,
                      "deaths": sim.cumulative_deaths}))
else:
    start = perf_counter()
    for _ in range(300):
        sim.update()
    elapsed = perf_counter() - start
    print(json.dumps({"settings": config, "seconds": elapsed}))
'''


def worker(root: Path, operation: str, scenario: str = "default") -> dict:
    """Use the same interpreter but import each checkout independently."""
    result = subprocess.run([sys.executable, "-B", "-c", WORKER, operation, scenario],
                            cwd=root, capture_output=True, text=True)
    if result.returncode:
        raise RuntimeError(f"Worker failed in {root}:\n{result.stderr}")
    return json.loads(result.stdout)


def compare(a: dict, b: dict, label: str) -> None:
    """Reject mismatched configurations and identify first divergent step."""
    if a["settings"] != b["settings"]:
        raise SystemExit(f"FAIL {label}: settings differ")
    for step, (left, right) in enumerate(zip(a["hashes"], b["hashes"], strict=True)):
        if left != right:
            raise SystemExit(f"FAIL {label}: first divergence at step {step}")
    print(f"PASS {label}: {len(a['hashes'])} snapshots")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", required=True, type=Path)
    args = parser.parse_args()
    baseline = args.baseline.resolve()
    current = Path(__file__).resolve().parents[1]
    if baseline == current or not (baseline / "simulation/simulation.py").is_file():
        parser.error("Provide a separate Task 3.1 checkout")
    for scenario in ("default", "mortality"):
        old = worker(baseline, "trace", scenario)
        new = worker(current, "trace", scenario)
        compare(new, worker(current, "trace", scenario), f"G9 {scenario}")
        compare(old, new, f"G10 {scenario}")
        if scenario == "mortality" and not new["deaths"]:
            raise SystemExit("FAIL mortality scenario: no deaths")
    worker_config = worker(current, "trace")["settings"]
    times = {"baseline": [], "candidate": []}
    roots = {"baseline": baseline, "candidate": current}
    for repetition in range(REPETITIONS):
        order = list(roots) if repetition % 2 == 0 else list(reversed(roots))
        for name in order:
            result = worker(roots[name], "timed")
            if result["settings"] != worker_config:
                raise SystemExit("FAIL benchmark settings differ")
            times[name].append(result["seconds"])
    for name, values in times.items():
        print(f"{name}: {STEPS / median(values):.2f} updates/s; seconds={values}")
    ratio = median(times["baseline"]) / median(times["candidate"])
    print(f"Throughput ratio: {ratio:.2%}")
    if ratio < .90:
        raise SystemExit("FAIL performance: below 90%")
    print("PASS performance: at least 90%")


if __name__ == "__main__":
    main()
