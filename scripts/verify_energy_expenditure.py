"""Run deterministic, energy-enabled headless acceptance scenarios."""
from dataclasses import replace
import math

from simulation.settings import DEFAULT_SETTINGS
from simulation.simulation import Simulation


def verify(seed, population, food, steps, basal=.5, cost=.02, energy=100):
    settings = replace(DEFAULT_SETTINGS, random_seed=seed,
                       initial_population=population, initial_food_count=food,
                       basal_metabolism_multiplier=basal / DEFAULT_SETTINGS.basal_metabolic_rate, movement_energy_cost=cost,
                       initial_organism_energy=energy)
    a, b = Simulation(settings), Simulation(settings)
    initial = a.total_stored_energy
    max_residual = 0.0
    for _ in range(steps):
        before = a.total_stored_energy
        a.update()
        b.update()
        assert math.isclose(before, math.fsum((a.total_stored_energy,
                            a.last_basal_expenditure, a.last_movement_expenditure,
                            a.last_mortality_energy_outflow)),
                            rel_tol=1e-9, abs_tol=1e-8)
        accounted = math.fsum((a.total_stored_energy,
                               a.cumulative_basal_expenditure,
                               a.cumulative_movement_expenditure,
                               a.cumulative_mortality_energy_outflow))
        assert math.isclose(initial, accounted, rel_tol=1e-9, abs_tol=1e-8)
        max_residual = max(max_residual, abs(initial - accounted))
        assert a.population.organisms == b.population.organisms
        assert a.environment.food == b.environment.food
        assert a.rng.getstate() == b.rng.getstate()
        assert a.cumulative_basal_expenditure == b.cumulative_basal_expenditure
        assert a.cumulative_movement_expenditure == b.cumulative_movement_expenditure
        assert a.last_energy_balance_residual == b.last_energy_balance_residual
        assert all(math.isfinite(o.energy) and o.energy >= 0
                   and a.world.is_position_inside(o.position)
                   for o in a.population.organisms)
        assert len(a.population.organisms) + a.cumulative_deaths == population
        assert a.cumulative_deaths == a.cumulative_starvation_deaths + a.cumulative_old_age_deaths
        assert a.last_death_records == b.last_death_records
        assert a.cumulative_deaths == b.cumulative_deaths
        assert a.cumulative_starvation_deaths == b.cumulative_starvation_deaths
        assert a.cumulative_old_age_deaths == b.cumulative_old_age_deaths
        assert a.cumulative_mortality_energy_outflow == b.cumulative_mortality_energy_outflow
        assert a.last_mortality_energy_outflow == b.last_mortality_energy_outflow
        assert all(o.energy > 0 and o.age < o.max_lifespan for o in a.population.organisms)
    assert a.step_count == b.step_count == steps
    print(f'PASS seed={seed} population={population} food={food} steps={steps} '
          f'basal={basal} cost={cost} initial={initial:g} '
          f'max cumulative residual={max_residual:.3g} EU')


def main():
    for seed in (42, 123, 999):
        verify(seed, 100, 200, 1800)
    for population, food in ((0, 200), (100, 0), (0, 0)):
        verify(42, population, food, 300)
    verify(42, 100, 200, 300, basal=0, cost=0)
    verify(42, 100, 0, 300, energy=1)


if __name__ == '__main__':
    main()
