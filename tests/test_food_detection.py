
"""Verify nearest-food perception independently of movement."""

import pytest

from environment.food import Food
from organisms.behavior import find_nearest_food
from organisms.genome import Genome
from organisms.organism import Organism


@pytest.mark.parametrize(
    "position, visible",
    [((30, 40), True), ((60, 80), True), ((101, 0), False),
     ((-60, -80), True), ((0, 0), True), ((80, 80), False)],
)
def test_vision_boundary(position, visible):
    organism = Organism(0, (0, 0), genome=Genome(radius=6))
    food = Food(0, position, 10.0)
    assert find_nearest_food(organism, [food]) is (food if visible else None)


def test_nearest_food():
    organism = Organism(0, (100, 100), genome=Genome(radius=6))
    far = Food(0, (180, 100), 10.0)
    near = Food(1, (110, 100), 10.0)
    outside = Food(2, (250, 100), 10.0)
    assert find_nearest_food(organism, [far, outside, near]) is near


def test_empty_food():
    assert find_nearest_food(Organism(0, (0, 0), genome=Genome(radius=6)), []) is None


def test_equal_distances_prefer_first():
    organism = Organism(0, (100, 100), genome=Genome(radius=6))
    first = Food(9, (110, 100), 10.0)
    second = Food(1, (90, 100), 10.0)
    assert find_nearest_food(organism, [first, second]) is first
    assert find_nearest_food(organism, [second, first]) is second


def test_individual_vision_ranges():
    food = Food(0, (75, 0), 10.0)
    short = Organism(0, (0, 0), genome=Genome(radius=6, vision_range=50))
    long = Organism(1, (0, 0), genome=Genome(radius=6, vision_range=100))
    assert find_nearest_food(short, [food]) is None
    assert find_nearest_food(long, [food]) is food


def test_zero_vision():
    organism = Organism(0, (0, 0), genome=Genome(radius=6, vision_range=0))
    near = Food(0, (0.1, 0), 10.0)
    overlapping = Food(1, (0, 0), 10.0)
    assert find_nearest_food(organism, [near]) is None
    assert find_nearest_food(organism, [near, overlapping]) is overlapping


def test_detection_does_not_change_state():
    organism = Organism(0, (0, 0), genome=Genome(radius=6), heading=1.5)
    original = Organism(0, (0, 0), genome=Genome(radius=6), heading=1.5)
    food = Food(0, (10, 0), 10.0)
    items = [food]
    assert find_nearest_food(organism, items) is food
    assert organism == original
    assert items == [food]
    assert food == Food(0, (10, 0), 10.0)
