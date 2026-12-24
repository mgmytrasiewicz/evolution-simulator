"""Profile matched headless simulations in separate Python processes."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

WORKER = '''
import cProfile
import json
import pstats
from pathlib import Path
import sys
from dataclasses import asdict
from simulation.settings import DEFAULT_SETTINGS
from simulation.simulation import Simulation
sim = Simulation(DEFAULT_SETTINGS)
config = asdict(DEFAULT_SETTINGS)
config.setdefault("basal_metabolism_multiplier", 1.0)
prof = cProfile.Profile()
prof.enable()
for _ in range(300):
    sim.update()
prof.disable()
prof.dump_stats(sys.argv[1])
stats = pstats.Stats(prof)
print(json.dumps({"settings": config, "steps": sim.step_count,
                  "total": stats.total_tt, "calls": stats.total_calls}))
'''


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--baseline', required=True, type=Path)
    parser.add_argument('--output', type=Path, default=Path('../EvoWorld-profiles'))
    args = parser.parse_args()
    current = Path(__file__).resolve().parents[1]
    baseline = args.baseline.resolve()
    if baseline == current or not (baseline / 'simulation/simulation.py').is_file():
        parser.error('Provide a separate historical checkout.')
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    results = {}
    for name, root in [('baseline', baseline), ('candidate', current)]:
        path = output / f'{name}.prof'
        result = subprocess.run(
            [sys.executable, '-I', '-B', '-c',
             'import sys; sys.path.insert(0, "");\n' + WORKER, str(path)],
            cwd=root, capture_output=True, text=True, check=True,
        )
        results[name] = json.loads(result.stdout)
    if results['baseline']['settings'] != results['candidate']['settings']:
        raise SystemExit('FAIL: settings differ')
    if any(r['steps'] != 300 for r in results.values()):
        raise SystemExit('FAIL: update count differs')
    import pstats
    with (output / 'report.txt').open('w', encoding='utf-8') as report:
        for name, result in results.items():
            print(name, result, file=report)
            stats = pstats.Stats(str(output / f'{name}.prof'), stream=report)
            stats.strip_dirs().sort_stats('time').print_stats(30)
            stats.sort_stats('cumulative').print_stats(30)
            stats.print_stats('radius|vision_range|__setattr__|basal_metabolic_rate')
    print(f'Profiles and report saved to {output}')
    print('PASS: matched settings and 300 updates per version')


if __name__ == '__main__':
    main()
