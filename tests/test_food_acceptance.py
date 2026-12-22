
"""Acceptance scenarios for the complete food-seeking system."""

from dataclasses import replace
import math

import pytest

from environment.food import Food
from simulation.settings import DEFAULT_SETTINGS
from simulation.simulation import Simulation


def make_scene() -> Simulation:
    """Create a controlled scene with one organism and no food."""
    sim = Simulation(replace(DEFAULT_SETTINGS, basal_metabolism_multiplier=0, movement_energy_cost=0, initial_population=1,
                             initial_food_count=0, updates_per_second=4))
    sim.population.organisms[0].position = (100, 100)
    return sim


def test_explore_pursue_arrive_and_resume():
    sim = make_scene()
    organism = sim.population.organisms[0]
    start = organism.position
    sim.update()
    assert math.dist(start, organism.position) == pytest.approx(10)
    x, y = organism.position
    food = Food(0, (x + 15, y), 25)
    sim.environment.food.append(food)
    sim.update()
    assert math.dist(organism.position, food.position) == pytest.approx(5)
    assert not sim.environment.food
    assert organism.energy == 125
    previous = organism.position
    sim.update()
    assert math.dist(organism.position, previous) == pytest.approx(10)


def test_boundary_target_and_tie():
    sim = make_scene()
    organism = sim.population.organisms[0]
    sim.environment.food.extend([
        Food(9, (200, 100), 25), Food(1, (100, 200), 25),
    ])
    sim.update()
    assert organism.position == (110, 100)


def test_frame_partition_with_food():
    first = make_scene()
    second = make_scene()
    for sim in (first, second):
        sim.environment.food.append(Food(0, (135, 100), 25))
    first.advance(2000)
    for ms in (17, 233, 501, 1249):
        second.advance(ms)
    assert first.step_count == second.step_count == 8
    assert first.population.organisms == second.population.organisms
    assert first.environment.food == second.environment.food
    assert first.rng.getstate() == second.rng.getstate()


@pytest.mark.parametrize("seed", [42, 123])
def test_extended_run(seed):
    settings = replace(DEFAULT_SETTINGS, basal_metabolism_multiplier=0, movement_energy_cost=0, initial_population=20,
                       initial_food_count=40, random_seed=seed)
    first = Simulation(settings)
    second = Simulation(settings)
    original_food = list(first.environment.food)
    ids = [o.organism_id for o in first.population.organisms]
    for _ in range(1800):
        first.update()
        second.update()
        for organism in first.population.organisms:
            assert first.world.is_position_inside(organism.position)
            assert math.isfinite(organism.heading)
            assert 0 <= organism.heading < math.tau
    assert first.step_count == second.step_count == 1800
    assert first.population.organisms == second.population.organisms
    assert first.rng.getstate() == second.rng.getstate()
    assert first.environment.food == second.environment.food
    assert len(first.environment.food) < len(original_food)
    assert all(f in original_food for f in first.environment.food)
    assert sum(o.energy for o in first.population.organisms) + sum(
        f.energy for f in first.environment.food
    ) == pytest.approx(20 * settings.initial_organism_energy + sum(
        f.energy for f in original_food
    ))
    assert [o.organism_id for o in first.population.organisms] == ids
