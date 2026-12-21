
"""Verify directed movement independently of food detection."""

import math
import random

import pytest

from environment.food import Food
from organisms.behavior import move_towards_food
from organisms.genome import Genome
from organisms.organism import Organism
from simulation.world import World


@pytest.mark.parametrize(
    "target, expected, heading",
    [
        ((90, 50), (60, 50), 0),
        ((50, 90), (50, 60), math.pi / 2),
        ((10, 50), (40, 50), math.pi),
        ((50, 10), (50, 40), 3 * math.pi / 2),
        ((80, 90), (56, 58), math.atan2(40, 30)),
    ],
)
def test_direction(target, expected, heading):
    world = World(100, 100, random.Random(42))
    organism = Organism(0, (50, 50), genome=Genome(radius=6))

    move_towards_food(
        organism, Food(0, target, 10), world, 0.25
    )

    assert organism.position == pytest.approx(expected)
    assert organism.heading == pytest.approx(heading)
    assert math.dist((50, 50), organism.position) == pytest.approx(10)


@pytest.mark.parametrize("dt", [0.25, 1.0])
def test_arrival_without_overshoot(dt):
    world = World(100, 100, random.Random(42))
    organism = Organism(0, (50, 50), genome=Genome(radius=6))
    food = Food(0, (56, 58), 10)

    move_towards_food(organism, food, world, dt)

    assert organism.position == food.position

    heading = organism.heading
    move_towards_food(organism, food, world, dt)

    assert organism.position == food.position
    assert organism.heading == heading


@pytest.mark.parametrize(
    "speed, dt, target",
    [
        (0, 1, (80, 50)),
        (40, 0, (80, 50)),
        (40, 1, (50, 50)),
    ],
)
def test_no_movement(speed, dt, target):
    world = World(100, 100, random.Random(42))
    organism = Organism(0, (50, 50), genome=Genome(radius=6, speed=speed), heading=1.5)

    move_towards_food(
        organism, Food(0, target, 10), world, dt
    )

    assert organism.position == (50, 50)
    assert organism.heading == 1.5


def test_boundary_clamp():
    world = World(100, 100, random.Random(42))
    organism = Organism(0, (99, 50), genome=Genome(radius=6))

    move_towards_food(
        organism, Food(0, (100, 50), 10), world, 1
    )

    assert world.is_position_inside(organism.position)
    assert organism.position == (
        math.nextafter(100.0, 0.0), 50
    )


def test_no_randomness_or_food_changes():
    rng = random.Random(42)
    world = World(100, 100, rng)
    state = rng.getstate()

    food = Food(0, (80, 50), 10)
    first = Organism(0, (50, 50), genome=Genome(radius=6))
    second = Organism(0, (50, 50), genome=Genome(radius=6))

    for _ in range(10):
        move_towards_food(first, food, world, 0.1)
        move_towards_food(second, food, world, 0.1)

    assert first == second
    assert first.position == food.position
    assert rng.getstate() == state
    assert food == Food(0, (80, 50), 10)
