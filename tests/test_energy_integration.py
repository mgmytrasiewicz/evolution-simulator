"""Verify automatic energy expenditure in fixed simulation steps."""
from dataclasses import replace
import math

import pytest

from environment.food import Food
from organisms.genome import Genome
from organisms.organism import Organism
from simulation.settings import DEFAULT_SETTINGS
from simulation.simulation import Simulation


def scene(energy=100, speed=40, **kwargs):
    settings = replace(DEFAULT_SETTINGS, initial_population=0,
                       initial_food_count=0, updates_per_second=1,
                       turn_rate=0, **kwargs)
    sim = Simulation(settings)
    organism = Organism(0, (100, 100), genome=Genome(radius=6, speed=speed), energy=energy)
    sim.population.organisms.append(organism)
    return sim, organism


@pytest.mark.parametrize('energy,speed,distance,remaining', [
    (100, 40, 40, 98.7), (100, 0, 0, 99.5),
    (1, 40, 25, 0), (.75, 40, 12.5, 0),
    (.5, 40, 0, 0), (.25, 40, 0, 0), (0, 40, 0, 0),
])
@pytest.mark.parametrize('directed', [False, True])
def test_energy_budget(energy, speed, distance, remaining, directed):
    sim, o = scene(energy, speed)
    if directed:
        sim.environment.food.append(Food(0, (180, 100), 25))
    sim.update()
    assert math.dist((100, 100), o.position) == pytest.approx(distance)
    assert o.energy == pytest.approx(remaining)
    assert sim.last_basal_expenditure == pytest.approx(min(energy, .5))
    assert sim.last_movement_expenditure == pytest.approx(distance * .02)
    assert o.speed == speed
    assert sim.population.organisms == ([] if remaining == 0 else [o])
    assert sim.cumulative_deaths == int(remaining == 0)
    assert sim.last_mortality_energy_outflow == 0
    assert sim.step_count == 1


def test_recovery_after_food():
    sim, o = scene(0)
    sim.environment.food.append(Food(0, o.position, 25))
    sim.update()
    assert o.position == (100, 100)
    assert o.energy == 24.5
    assert not sim.environment.food
    sim.update()
    assert math.dist((100, 100), o.position) == pytest.approx(40)
    assert o.energy == pytest.approx(23.2)


def test_boundary_actual_distance():
    sim, o = scene()
    o.position = (sim.world.width - 1, 100)
    sim.update()
    assert o.position == pytest.approx((sim.world.width, 100))
    assert sim.last_movement_expenditure == pytest.approx(.02)
    assert o.energy == pytest.approx(99.48)


def test_food_target_actual_distance():
    sim, o = scene()
    sim.environment.food.append(Food(0, (105, 100), 25))
    sim.update()
    assert o.position == (105, 100)
    assert o.energy == pytest.approx(124.4)
    assert sim.last_movement_expenditure == pytest.approx(.1)


@pytest.mark.parametrize('basal,cost,expected_distance,expected_energy', [
    (0, 0, 40, 0), (.5, 0, 40, 0), (0, .02, 0, 0),
])
def test_disabled_costs(basal, cost, expected_distance, expected_energy):
    sim, o = scene(0, basal_metabolism_multiplier=basal / DEFAULT_SETTINGS.basal_metabolic_rate, movement_energy_cost=cost)
    sim.update()
    assert math.dist((100, 100), o.position) == pytest.approx(expected_distance)
    assert o.energy == expected_energy


def test_empty_population_resets_counters():
    sim, _ = scene()
    sim.update()
    sim.population.organisms.clear()
    sim.update()
    assert sim.last_basal_expenditure == sim.last_movement_expenditure == 0


@pytest.mark.parametrize('reverse', [False, True])
def test_competition_before_settlement(reverse):
    sim, a = scene(speed=10)
    a.position = (85, 100)
    b = Organism(1, (110, 100), genome=Genome(radius=6, speed=10))
    sim.population.organisms.append(b)
    if reverse:
        sim.population.organisms.reverse()
    sim.environment.food.append(Food(0, (100, 100), 25))
    sim.update()
    assert a.position == (95, 100)
    assert b.position == (100, 100)
    assert a.energy == pytest.approx(99.3)
    assert b.energy == pytest.approx(124.3)
    assert sim.last_basal_expenditure == pytest.approx(1)
    assert sim.last_movement_expenditure == pytest.approx(.4)
