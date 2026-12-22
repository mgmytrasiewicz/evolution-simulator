"""Verify energy inventories, accounting and deterministic execution."""
from dataclasses import replace
import math

import pytest

from environment.food import Food
from organisms.genome import Genome
from organisms.organism import Organism
from simulation.settings import DEFAULT_SETTINGS
from simulation.simulation import Simulation


def make_sim(**kwargs):
    return Simulation(replace(DEFAULT_SETTINGS, **kwargs))


def assert_balance(sim, initial):
    assert math.isclose(math.fsum((sim.total_stored_energy,
                                  sim.cumulative_basal_expenditure,
                                  sim.cumulative_movement_expenditure)),
                        initial, rel_tol=1e-9, abs_tol=1e-8)
    assert abs(sim.last_energy_balance_residual) <= max(1e-8, initial * 1e-9)


@pytest.mark.parametrize('population,food', [(0, 0), (0, 3), (2, 0), (2, 3)])
def test_inventory(population, food):
    sim = make_sim(initial_population=population, initial_food_count=food)
    assert sim.total_stored_energy == population * 100 + food * 25
    assert sim.cumulative_basal_expenditure == sim.cumulative_movement_expenditure == 0


@pytest.mark.parametrize('seed', [42, 123, 999])
@pytest.mark.parametrize('basal,cost', [(.5, .02), (0, 0), (.5, 0), (0, .02)])
def test_balance_and_reproducibility(seed, basal, cost):
    settings = replace(DEFAULT_SETTINGS, initial_population=8, initial_food_count=20,
                       random_seed=seed, basal_metabolism_multiplier=basal / DEFAULT_SETTINGS.basal_metabolic_rate,
                       movement_energy_cost=cost)
    a, b = Simulation(settings), Simulation(settings)
    initial = a.total_stored_energy
    for _ in range(150):
        before = a.total_stored_energy
        a.update()
        b.update()
        assert_balance(a, initial)
        assert math.isclose(before, math.fsum((a.total_stored_energy,
                            a.last_basal_expenditure, a.last_movement_expenditure)),
                            rel_tol=1e-9, abs_tol=1e-8)
        assert a.population.organisms == b.population.organisms
        assert a.environment.food == b.environment.food
        assert a.rng.getstate() == b.rng.getstate()
        assert a.cumulative_basal_expenditure == b.cumulative_basal_expenditure
        assert a.cumulative_movement_expenditure == b.cumulative_movement_expenditure
        assert a.last_energy_balance_residual == b.last_energy_balance_residual
        assert all(o.energy >= 0 for o in a.population.organisms)


@pytest.mark.parametrize('rate', [15, 30, 60, 120])
@pytest.mark.parametrize('speed', [0, 40])
def test_controlled_timestep(rate, speed):
    sim = make_sim(initial_population=0, initial_food_count=0,
                   updates_per_second=rate, turn_rate=0)
    o = Organism(0, (100, 100), genome=Genome(radius=6, speed=speed))
    sim.population.organisms.append(o)
    for _ in range(rate * 5):
        sim.update()
    assert o.energy == pytest.approx(100 - 5 * (.5 + speed * .02))
    assert sim.cumulative_basal_expenditure == pytest.approx(2.5)
    assert sim.cumulative_movement_expenditure == pytest.approx(speed * .1)
    assert_balance(sim, 100)


def test_advance_chunking():
    a = make_sim(initial_population=5, initial_food_count=10)
    b = make_sim(initial_population=5, initial_food_count=10)
    a.advance(1000)
    for chunk in (17, 83, 300, 600):
        b.advance(chunk)
    assert a.step_count == b.step_count == 30
    assert a.population.organisms == b.population.organisms
    assert a.environment.food == b.environment.food
    assert a.rng.getstate() == b.rng.getstate()
    assert a.cumulative_basal_expenditure == b.cumulative_basal_expenditure
    assert a.cumulative_movement_expenditure == b.cumulative_movement_expenditure


@pytest.mark.parametrize('energy,amount', [(1e20, 1.), (100., .1), (1., .3), (1e308, 1e308)])
def test_actual_spending(energy, amount):
    o = Organism(0, (0, 0), genome=Genome(radius=6), energy=energy)
    spent = o.spend_energy(amount)
    assert spent == energy - o.energy
    assert 0 <= spent <= amount


def test_unrepresentable_food_transfer_preserves_food():
    sim = make_sim(initial_population=0, initial_food_count=0)
    o = Organism(0, (100, 100), genome=Genome(radius=6), energy=1e20)
    f = Food(0, o.position, 1.)
    sim.environment.food.append(f)
    with pytest.raises(ValueError, match='represented'):
        sim.environment.consume_food(o, f)
    assert o.energy == 1e20
    assert sim.environment.food == [f]


def test_inventory_overflow_before_update():
    sim = make_sim(initial_population=2, initial_food_count=0,
                   initial_organism_energy=1e308)
    before = sim.rng.getstate()
    with pytest.raises(ValueError, match='numeric limits'):
        sim.update()
    assert sim.step_count == 0
    assert sim.rng.getstate() == before


def test_rounding_overshoot_rolls_back(monkeypatch):
    sim = make_sim(initial_population=0, initial_food_count=0,
                   updates_per_second=1, basal_metabolism_multiplier=0,
                   movement_energy_cost=1e12)
    o = Organism(0, (0., 0.), genome=Genome(radius=6), energy=1.)
    sim.population.organisms.append(o)
    def overshoot(organism, *args, **kwargs):
        organism.position = (2e-12, 0.)
        organism.heading = 1.
    monkeypatch.setattr('simulation.simulation.move_randomly', overshoot)
    sim.update()
    assert o.position == (0., 0.)
    assert o.heading == 0
    assert o.energy == 1
    assert sim.last_movement_expenditure == 0


def test_underflow_is_not_reported_as_spending():
    o = Organism(0, (0, 0), genome=Genome(radius=6))
    assert o.apply_basal_metabolism(1e-300, 1e-300) == 0
    assert o.energy == 100


def test_empty_update_keeps_cumulative_counters():
    sim = make_sim(initial_population=1, initial_food_count=0)
    sim.update()
    totals = sim.cumulative_basal_expenditure, sim.cumulative_movement_expenditure
    sim.population.organisms.clear()
    sim.update()
    assert (sim.cumulative_basal_expenditure, sim.cumulative_movement_expenditure) == totals
    assert sim.last_energy_balance_residual == 0


def test_unrepresentable_movement_debit_rolls_back():
    sim = make_sim(initial_population=0, initial_food_count=0,
                   updates_per_second=1, turn_rate=0)
    o = Organism(0, (100, 100), genome=Genome(radius=6), energy=1e20)
    sim.population.organisms.append(o)
    sim.update()
    assert o.position == (100, 100)
    assert sim.last_movement_expenditure == 0
    assert_balance(sim, 1e20)
