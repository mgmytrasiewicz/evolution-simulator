"""Boundary and cache-lifetime regression tests for food interactions."""
from dataclasses import replace
import math

from environment.food import Food
from organisms.behavior import find_nearest_food
from organisms.genome import Genome
from organisms.organism import Organism
from simulation.settings import DEFAULT_SETTINGS
from simulation.simulation import Simulation


def test_f2_next_float_outside_vision():
    organism = Organism(0, (0, 0), genome=Genome(vision_range=100))
    food = Food(0, (math.nextafter(100.0, math.inf), 0), 25)
    assert find_nearest_food(organism, [food]) is None


def test_f6_next_float_outside_contact():
    sim = Simulation(replace(DEFAULT_SETTINGS, initial_population=0,
                             initial_food_count=0))
    organism = Organism(0, (0, 0), genome=Genome(radius=6))
    food = Food(0, (math.nextafter(9.0, math.inf), 0), 25)
    sim.environment.food.append(food)
    state = sim.rng.getstate()
    assert sim.environment.resolve_food_consumption([organism]) == 0
    assert sim.environment.food == [food]
    assert organism.energy == 100
    assert sim.rng.getstate() == state


def test_f12_cache_rebuilt_after_position_changes():
    sim = Simulation(replace(DEFAULT_SETTINGS, initial_population=0,
                             initial_food_count=0))
    a = Organism(0, (100, 100), genome=Genome(radius=4))
    b = Organism(1, (200, 100), genome=Genome(radius=8))
    first = Food(0, (100, 100), 25)
    second = Food(1, (300, 100), 10)
    sim.environment.food.extend([first, second])
    state = sim.rng.getstate()
    assert sim.environment.resolve_food_consumption([a, b]) == 1
    assert (a.energy, b.energy) == (125, 100)
    assert sim.environment.food == [second]
    a.position = (400, 100)
    b.position = (300, 100)
    third = Food(2, (100, 100), 5)
    sim.environment.food.append(third)
    assert sim.environment.resolve_food_consumption([a, b]) == 1
    assert (a.energy, b.energy) == (125, 110)
    assert sim.environment.food == [third]
    assert sim.rng.getstate() == state
    assert a.energy + b.energy + sum(f.energy for f in sim.environment.food) == 240
