"""Verify genetically determined expenditure and experimental controls."""
from dataclasses import replace
import math

import pytest

from environment.food import Food
from organisms.genome import Genome
from organisms.organism import Organism
from simulation.settings import DEFAULT_SETTINGS
from simulation.simulation import Simulation


def scene(multiplier=1, cost=0, energy=100, reverse=False):
    sim = Simulation(replace(DEFAULT_SETTINGS, initial_population=0,
                             initial_food_count=0, updates_per_second=1,
                             turn_rate=0, movement_energy_cost=cost,
                             basal_metabolism_multiplier=multiplier))
    a = Organism(0, (100, 100), Genome(basal_metabolic_rate=.5), energy=energy)
    b = Organism(1, (100, 300), Genome(basal_metabolic_rate=1), energy=energy)
    sim.population.organisms.extend([b, a] if reverse else [a, b])
    return sim, a, b


@pytest.mark.parametrize('multiplier', [0, .5, 1, 2])
@pytest.mark.parametrize('reverse', [False, True])
def test_individual_settlement(multiplier, reverse):
    sim, a, b = scene(multiplier, reverse=reverse)
    sim.update()
    assert a.energy == pytest.approx(100 - .5 * multiplier)
    assert b.energy == pytest.approx(100 - multiplier)
    assert sim.last_basal_expenditure == pytest.approx(1.5 * multiplier)
    assert sim.last_energy_balance_residual == pytest.approx(0)
    assert a.basal_metabolic_rate == .5 and b.basal_metabolic_rate == 1


@pytest.mark.parametrize('reverse', [False, True])
def test_individual_movement_budget(reverse):
    sim, a, b = scene(cost=.02, energy=1.25, reverse=reverse)
    sim.update()
    assert math.dist(a.position, (100, 100)) == pytest.approx(37.5)
    assert math.dist(b.position, (100, 300)) == pytest.approx(12.5)
    assert a.energy == pytest.approx(0)
    assert b.energy == pytest.approx(0)
    assert sim.last_basal_expenditure == pytest.approx(1.5)
    assert sim.last_movement_expenditure == pytest.approx(1)
    assert sim.last_energy_balance_residual == pytest.approx(0)


def test_food_rescue_uses_individual_rate():
    sim, a, b = scene(cost=.02, energy=0)
    sim.environment.food.extend([Food(0, a.position, 25), Food(1, b.position, 25)])
    sim.update()
    assert a.energy == 24.5 and b.energy == 24
    assert sim.last_basal_expenditure == 1.5
    assert sim.last_energy_balance_residual == 0


def test_overflow_rejected_before_movement():
    sim, a, b = scene(multiplier=1e308)
    sim.population.organisms.append(Organism(2, (200, 200), Genome(basal_metabolic_rate=2)))
    state = sim.rng.getstate()
    with pytest.raises(ValueError, match='Basal expenditure'):
        sim.update()
    assert sim.step_count == 0 and sim.rng.getstate() == state
    assert a.position == (100, 100) and b.position == (100, 300)
