"""Verify isolated food transfers and resource accounting."""

from dataclasses import replace

import pytest

from environment.food import Food
from organisms.genome import Genome
from organisms.organism import Organism
from simulation.settings import DEFAULT_SETTINGS
from simulation.simulation import Simulation


@pytest.fixture
def environment():
    settings = replace(DEFAULT_SETTINGS, initial_food_count=0)
    return Simulation(settings).environment


@pytest.mark.parametrize("position", [(0, 0), (8, 0), (9, 0)])
def test_contact_consumes_food(environment, position):
    organism = Organism(0, (0, 0), genome=Genome(radius=6))
    food = Food(0, position, 25)
    environment.food.append(food)
    assert environment.consume_food(organism, food) is True
    assert organism.energy == 125
    assert environment.food == []


def test_separated_visible_food(environment):
    organism = Organism(0, (0, 0), genome=Genome(radius=6))
    food = Food(0, (10, 0), 25)
    environment.food.append(food)
    assert environment.consume_food(organism, food) is False
    assert organism.energy == 100
    assert environment.food == [food]


def test_custom_radius(environment):
    organism = Organism(0, (0, 0), genome=Genome(radius=6))
    food = Food(0, (13, 0), 25, radius=7)
    environment.food.append(food)
    assert environment.consume_food(organism, food) is True


def test_unavailable_food(environment):
    organism = Organism(0, (0, 0), genome=Genome(radius=6))
    assert environment.consume_food(organism, Food(0, (0, 0), 25)) is False
    assert organism.energy == 100


def test_equal_but_foreign_food(environment):
    organism = Organism(0, (0, 0), genome=Genome(radius=6))
    food = Food(0, (0, 0), 25)
    foreign = replace(food)
    environment.food.append(food)
    assert foreign == food and foreign is not food
    assert environment.consume_food(organism, foreign) is False
    assert environment.food[0] is food
    assert organism.energy == 100


def test_exact_item_removed(environment):
    organism = Organism(0, (0, 0), genome=Genome(radius=6))
    first = Food(0, (0, 0), 25)
    second = replace(first)
    environment.food.extend([first, second])
    assert environment.consume_food(organism, second) is True
    assert len(environment.food) == 1
    assert environment.food[0] is first


def test_no_duplicate_consumption(environment):
    first = Organism(0, (0, 0), genome=Genome(radius=6))
    second = Organism(1, (0, 0), genome=Genome(radius=6))
    food = Food(0, (0, 0), 25)
    environment.food.append(food)
    assert environment.consume_food(first, food) is True
    assert environment.consume_food(first, food) is False
    assert environment.consume_food(second, food) is False
    assert (first.energy, second.energy) == (125, 100)


def test_multiple_items_and_conservation(environment):
    organism = Organism(0, (0, 0), genome=Genome(radius=6))
    foods = [Food(0, (0, 0), 2.3), Food(1, (9, 0), 4.7),
             Food(2, (20, 0), 25)]
    environment.food.extend(foods)
    before = organism.energy + sum(f.energy for f in environment.food)
    for food in foods[:2]:
        assert environment.consume_food(organism, food) is True
    assert environment.food == [foods[2]]
    assert organism.energy == pytest.approx(107)
    assert organism.energy + sum(f.energy for f in environment.food) == pytest.approx(before)


@pytest.mark.parametrize("energy", [-1, float("nan"), float("inf")])
def test_invalid_food_energy_preserves_state(environment, energy):
    organism = Organism(0, (0, 0), genome=Genome(radius=6))
    food = Food(0, (0, 0), energy)
    environment.food.append(food)
    with pytest.raises(ValueError):
        environment.consume_food(organism, food)
    assert organism.energy == 100
    assert environment.food[0] is food


def test_overflow_preserves_state(environment):
    organism = Organism(0, (0, 0), genome=Genome(radius=6), energy=1e308)
    food = Food(0, (0, 0), 1e308)
    environment.food.append(food)
    with pytest.raises(ValueError):
        environment.consume_food(organism, food)
    assert organism.energy == 1e308
    assert environment.food[0] is food
