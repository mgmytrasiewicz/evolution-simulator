"""Run repeatable headless acceptance checks and timing measurements."""
from dataclasses import replace
from math import isclose, isfinite
from statistics import median
from time import perf_counter

from simulation.settings import DEFAULT_SETTINGS
from simulation.simulation import Simulation


def total_energy(sim: Simulation) -> float:
    return sum(o.energy for o in sim.population.organisms) + sum(
        f.energy for f in sim.environment.food
    )


def verify(seed: int, population: int, food: int, steps: int) -> None:
    settings = replace(DEFAULT_SETTINGS, random_seed=seed,
                       basal_metabolism_multiplier=0, movement_energy_cost=0,
                       initial_population=population, initial_food_count=food)
    a, b = Simulation(settings), Simulation(settings)
    initial = total_energy(a)
    previous = food
    for _ in range(steps):
        a.update()
        b.update()
        assert len(a.population.organisms) == population
        assert len(a.environment.food) <= previous
        previous = len(a.environment.food)
        assert isclose(total_energy(a), initial, rel_tol=1e-12, abs_tol=1e-9)
        assert all(isfinite(o.energy) and o.energy >= 0
                   and a.world.is_position_inside(o.position)
                   for o in a.population.organisms)
        assert a.population.organisms == b.population.organisms
        assert a.environment.food == b.environment.food
        assert a.rng.getstate() == b.rng.getstate()
    assert a.step_count == b.step_count == steps
    if population and food:
        assert previous < food
    print(f'PASS seed={seed}, population={population}, food={food}, '
          f'steps={steps}, remaining={previous}, energy={initial:g}')


def main() -> None:
    for seed in (42, 123, 999):
        verify(seed, 100, 200, 1800)
    for population, food in ((0, 200), (100, 0), (0, 0)):
        verify(42, population, food, 300)
    timings = []
    for _ in range(5):
        sim = Simulation(replace(DEFAULT_SETTINGS, basal_metabolism_multiplier=0, movement_energy_cost=0))
        start = perf_counter()
        for _ in range(300):
            sim.update()
        timings.append(perf_counter() - start)
    duration = median(timings)
    print(f'Benchmark: median {duration:.4f}s / 300 updates; '
          f'{300 / duration:.2f} updates/s (headless)')


if __name__ == '__main__':
    main()
