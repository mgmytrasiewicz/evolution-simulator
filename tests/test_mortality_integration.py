"""Verify automatic mortality and the extended energy ledger."""
import math

import pytest

from environment.food import Food
from organisms.mortality import DeathCause, DeathRecord
from simulation.settings import Settings
from simulation.simulation import Simulation


def scene(**kwargs):
    settings = dict(initial_population=1, initial_food_count=0,
                    movement_speed=0, basal_metabolism_multiplier=0,
                    updates_per_second=1)
    settings.update(kwargs)
    return Simulation(Settings(**settings))


@pytest.mark.parametrize('energy, lifespan, cause', [
    (100, 2, None), (0, 2, DeathCause.STARVATION),
    (100, 1, DeathCause.OLD_AGE), (0, 1, DeathCause.STARVATION),
    (math.nextafter(0., 1.), 2, None),
])
def test_checkpoint(energy, lifespan, cause):
    sim = scene(initial_organism_energy=energy, max_lifespan=lifespan)
    o = sim.population.organisms[0]
    sim.update()
    assert o.age == 1
    assert sim.last_death_records == (() if cause is None else (
        DeathRecord(0, cause, 1, energy, 1, 1),))
    assert sim.population.organisms == ([o] if cause is None else [])
    assert sim.last_mortality_energy_outflow == (energy if cause else 0)
    assert sim.last_energy_balance_residual == 0


def test_food_rescue():
    sim = scene(initial_organism_energy=0, basal_metabolism_multiplier=1.0)
    o = sim.population.organisms[0]
    sim.environment.food.append(Food(0, o.position, 25))
    sim.update()
    assert o.energy == 24.5
    assert sim.population.organisms == [o]
    assert sim.last_death_records == ()
    assert sim.last_energy_balance_residual == 0


def test_mixed_deaths_and_reset():
    sim = scene(initial_population=3, basal_metabolism_multiplier=1.0)
    a, b, c = sim.population.organisms
    a.energy = .5
    b.max_lifespan = 1
    original = sim.population.organisms
    sim.update()
    assert original is sim.population.organisms
    assert original == [c]
    assert sim.last_death_records == (
        DeathRecord(0, DeathCause.STARVATION, 1, 0, 1, 1),
        DeathRecord(1, DeathCause.OLD_AGE, 1, 99.5, 1, 1))
    assert sim.last_basal_expenditure == 1.5
    assert sim.last_mortality_energy_outflow == 99.5
    assert sim.last_energy_balance_residual == 0
    assert sim.cumulative_deaths == 2
    assert sim.cumulative_starvation_deaths == sim.cumulative_old_age_deaths == 1
    states = [vars(o).copy() for o in (a, b)]
    sim.update()
    assert sim.last_death_records == ()
    assert sim.last_mortality_energy_outflow == 0
    assert sim.cumulative_mortality_energy_outflow == 99.5
    assert sim.cumulative_deaths == 2
    assert [vars(o) for o in (a, b)] == states
    assert sim.last_energy_balance_residual == 0


@pytest.mark.parametrize('rate', [15, 30, 60])
def test_fractional_lifespan(rate):
    sim = scene(updates_per_second=rate, max_lifespan=.11)
    sim.advance(1000)
    assert not sim.population.organisms
    assert sim.cumulative_deaths == 1
    assert sim.cumulative_mortality_energy_outflow == 100
    assert sim.step_count == rate
    assert sim.last_death_records == ()


def test_replay_and_extinction():
    a = scene(initial_population=5, max_lifespan=2, movement_speed=40)
    b = scene(initial_population=5, max_lifespan=2, movement_speed=40)
    initial = a.total_stored_energy
    for _ in range(5):
        a.update()
        b.update()
        assert a.last_death_records == b.last_death_records
        assert a.population.organisms == b.population.organisms
        assert a.rng.getstate() == b.rng.getstate()
        assert len(a.population.organisms) + a.cumulative_deaths == 5
        assert a.cumulative_deaths == a.cumulative_old_age_deaths
        assert math.isclose(initial, math.fsum((a.total_stored_energy,
            a.cumulative_basal_expenditure, a.cumulative_movement_expenditure,
            a.cumulative_mortality_energy_outflow)), abs_tol=1e-8, rel_tol=1e-9)
    assert a.cumulative_deaths == 5
    assert a.step_count == 5
    assert not a.population.organisms


def test_mortality_overflow_guard():
    sim = scene(initial_organism_energy=1e308)
    sim.cumulative_mortality_energy_outflow = 1e308
    before = sim.rng.getstate()
    with pytest.raises(ValueError):
        sim.update()
    assert sim.step_count == 0
    assert sim.population.organisms[0].age_steps == 0
    assert sim.rng.getstate() == before
