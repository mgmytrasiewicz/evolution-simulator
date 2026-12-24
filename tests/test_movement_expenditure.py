
"""Verify isolated distance-based expenditure and actual movement."""

import math
import random

import pytest

from environment.food import Food
from organisms.behavior import move_randomly, move_towards_food
from organisms.genome import Genome
from organisms.organism import Organism
from simulation.settings import DEFAULT_SETTINGS
from simulation.world import World


@pytest.mark.parametrize(
    "initial, cost, distance, spent, remaining",
    [
        (100, 0.02, 40, 0.8, 99.2),
        (100, 0.02, 0, 0, 100),
        (100, 0, 40, 0, 100),
        (0, 0.02, 40, 0, 0),
        (0.25, 0.02, 40, 0.25, 0),
        (1, 0.5, 2, 1, 0),
        (100, 1e308, 2, 100, 0),
        (100, 10**308, 10**308, 100, 0),
    ],
)
def test_movement_expenditure(initial, cost, distance, spent, remaining):
    organism = Organism(0, (0, 0), genome=Genome(radius=6), energy=initial)
    before = vars(organism).copy()
    assert organism.apply_movement_expenditure(cost, distance) == pytest.approx(spent)
    assert organism.energy == pytest.approx(remaining)
    assert organism.energy >= 0
    assert vars(organism) == {**before, "energy": organism.energy}


@pytest.mark.parametrize("name", ["cost", "distance"])
@pytest.mark.parametrize(
    "value",
    [-1, True, False, float("nan"), float("inf"),
     float("-inf"), "1", None, 10**400],
)
def test_invalid_input_preserves_state(name, value):
    organism = Organism(0, (0, 0), genome=Genome(radius=6))
    arguments = {"cost": 0.02, "distance": 40}
    arguments[name] = value
    before = vars(organism).copy()
    with pytest.raises(ValueError, match=name):
        organism.apply_movement_expenditure(**arguments)
    assert vars(organism) == before


def test_invalid_stored_energy():
    organism = Organism(0, (0, 0), genome=Genome(radius=6))
    organism.energy = -1
    with pytest.raises(ValueError, match="Energy"):
        organism.apply_movement_expenditure(0.02, 40)
    assert organism.energy == -1


@pytest.mark.parametrize(
    "start, target, speed, dt, expected_distance",
    [
        ((50, 50), (53, 54), 40, 1, 5),
        ((50, 50), (80, 90), 40, 0.25, 10),
        ((99, 50), (150, 50), 40, 1, 1),
        ((50, 50), (50, 50), 40, 1, 0),
        ((50, 50), (80, 50), 0, 1, 0),
        ((50, 50), (80, 50), 40, 0, 0),
    ],
)
def test_actual_directed_distance(start, target, speed, dt, expected_distance):
    world = World(100, 100, random.Random(42))
    organism = Organism(0, start, genome=Genome(radius=6, speed=speed))
    move_towards_food(organism, Food(0, target, 25), world, dt)
    distance = math.dist(start, organism.position)
    assert distance == pytest.approx(expected_distance)
    assert organism.energy == 100  # No automatic expenditure yet.
    spent = organism.apply_movement_expenditure(
        DEFAULT_SETTINGS.movement_energy_cost, distance
    )
    assert spent == pytest.approx(0.02 * expected_distance)
    assert organism.energy == pytest.approx(100 - spent)


@pytest.mark.parametrize("start, expected_distance", [((50, 50), 40), ((99, 50), 1)])
def test_actual_random_distance(start, expected_distance):
    rng = random.Random(42)
    world = World(100, 100, rng)
    organism = Organism(0, start, genome=Genome(radius=6))
    move_randomly(organism, world, rng, 0, 1)
    distance = math.dist(start, organism.position)
    assert distance == pytest.approx(expected_distance)
    assert organism.apply_movement_expenditure(0.02, distance) == pytest.approx(
        0.02 * expected_distance
    )


@pytest.mark.parametrize("frequency", [15, 30, 60, 120])
def test_equal_distance_equal_cost(frequency):
    organism = Organism(0, (0, 0), genome=Genome(radius=6))
    spent = sum(
        organism.apply_movement_expenditure(0.02, 40 / frequency)
        for _ in range(frequency)
    )
    assert spent == pytest.approx(0.8, rel=1e-9, abs=1e-8)
    assert organism.energy == pytest.approx(99.2, rel=1e-9, abs=1e-8)
