
"""Verify food-seeking behavior in the headless simulation."""

from dataclasses import replace

import pytest

from environment.food import Food
from organisms.behavior import move_randomly
from simulation.settings import DEFAULT_SETTINGS
from simulation.simulation import Simulation


def make_simulation():
    settings = replace(
        DEFAULT_SETTINGS, basal_metabolism_multiplier=0, movement_energy_cost=0, initial_population=1, initial_food_count=0,
        updates_per_second=4, movement_speed=40.0, vision_range=100.0,
        random_seed=42,
    )
    sim = Simulation(settings)
    sim.population.organisms[0].position = (100, 100)
    return sim


def test_pursues_nearest_food():
    sim = make_simulation()
    sim.environment.food.extend([
        Food(0, (180, 100), 10), Food(1, (100, 130), 10),
    ])
    state = sim.rng.getstate()
    sim.update()
    assert sim.population.organisms[0].position == pytest.approx((100, 110))
    assert sim.rng.getstate() == state
    assert sim.step_count == 1


@pytest.mark.parametrize("positions", [[], [(250, 100)]])
def test_exploration_fallback(positions):
    sim = make_simulation()
    reference = make_simulation()
    sim.environment.food.extend(
        Food(i, pos, 10) for i, pos in enumerate(positions)
    )
    move_randomly(
        reference.population.organisms[0], reference.world,
        reference.rng, reference.settings.turn_rate, reference.timestep,
    )
    sim.update()
    reference.population.organisms[0].advance_age()
    assert sim.population.organisms == reference.population.organisms
    assert sim.rng.getstate() == reference.rng.getstate()


def test_arrival_consumes_food():
    sim = make_simulation()
    food = Food(0, (105, 100), 10)
    sim.environment.food.append(food)
    sim.update()
    assert sim.population.organisms[0].position == food.position
    assert sim.population.organisms[0].energy == 110
    assert not sim.environment.food


def test_target_is_recalculated():
    sim = make_simulation()
    sim.environment.food.append(Food(0, (130, 100), 10))
    sim.update()
    sim.environment.food.append(Food(1, (110, 105), 10))
    sim.update()
    assert sim.population.organisms[0].position == (110, 105)


def test_seeded_food_seeking():
    first = Simulation()
    second = Simulation()
    for _ in range(100):
        first.update()
        second.update()
    assert first.population.organisms == second.population.organisms
    assert first.environment.food == second.environment.food
    assert first.rng.getstate() == second.rng.getstate()
    assert all(first.world.is_position_inside(o.position)
               for o in first.population.organisms)
