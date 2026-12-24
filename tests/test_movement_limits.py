"""Verify movement budgets and optional distance restrictions."""
import math
import random

import pytest

from environment.food import Food
from organisms.behavior import move_randomly, move_towards_food
from organisms.genome import Genome
from organisms.organism import Organism
from simulation.world import World


@pytest.mark.parametrize("energy,rate,cost,dt,expected", [
    (2, .5, .02, 1, 75), (1, .5, .02, 1, 25),
    (.75, .5, .02, 1, 12.5), (.5, .5, .02, 1, 0),
    (.25, .5, .02, 1, 0), (0, .5, .02, 1, 0),
    (0, .5, 0, 1, math.inf), (1, 0, .02, 1, 50),
    (1, .5, .02, 0, 50), (100, 1e308, .02, 2, 0),
    (1e308, 0, 1e-308, 1, math.inf),
])
def test_budget(energy, rate, cost, dt, expected):
    organism = Organism(0, (50, 50), genome=Genome(radius=6), energy=energy)
    before = vars(organism).copy()
    assert organism.affordable_movement_distance(rate, cost, dt) == pytest.approx(expected)
    assert vars(organism) == before


@pytest.mark.parametrize("name", ["basal_rate", "movement_cost", "dt"])
@pytest.mark.parametrize("value", [-1, True, math.nan, math.inf, "1", None, 10**400])
def test_invalid_budget(name, value):
    organism = Organism(0, (50, 50), genome=Genome(radius=6))
    args = dict(basal_rate=.5, movement_cost=.02, dt=1)
    args[name] = value
    before = vars(organism).copy()
    with pytest.raises(ValueError, match=name):
        organism.affordable_movement_distance(**args)
    assert vars(organism) == before


@pytest.mark.parametrize("directed", [False, True])
@pytest.mark.parametrize("energy,expected", [(2, 40), (1, 25), (.75, 12.5), (.5, 0), (0, 0)])
def test_limited_movement(directed, energy, expected):
    rng = random.Random(42)
    world = World(200, 200, rng)
    organism = Organism(0, (50, 50), genome=Genome(radius=6), energy=energy)
    limit = organism.affordable_movement_distance(.5, .02, 1)
    if directed:
        move_towards_food(organism, Food(0, (150, 50), 25), world, 1, max_distance=limit)
    else:
        move_randomly(organism, world, rng, 0, 1, max_distance=limit)
    assert math.dist((50, 50), organism.position) == pytest.approx(expected)
    assert organism.energy == energy
    assert organism.speed == 40


@pytest.mark.parametrize("directed", [False, True])
@pytest.mark.parametrize("limit", [-1, True, math.nan, -math.inf, None, "1", 10**400])
def test_invalid_limit(directed, limit):
    rng = random.Random(42)
    world = World(200, 200, rng)
    organism = Organism(0, (50, 50), genome=Genome(radius=6))
    before = vars(organism).copy()
    rng_before = rng.getstate()
    with pytest.raises(ValueError, match="max_distance"):
        if directed:
            move_towards_food(organism, Food(0, (150, 50), 25), world, 1, max_distance=limit)
        else:
            move_randomly(organism, world, rng, 1, 1, max_distance=limit)
    assert vars(organism) == before
    assert rng.getstate() == rng_before


@pytest.mark.parametrize("directed", [False, True])
def test_free_movement_matches_legacy(directed):
    rng = random.Random(42)
    world = World(200, 200, rng)
    a = Organism(0, (50, 50), genome=Genome(radius=6), energy=0)
    b = Organism(0, (50, 50), genome=Genome(radius=6), energy=0)
    limit = b.affordable_movement_distance(.5, 0, 1)
    if directed:
        food = Food(0, (150, 80), 25)
        move_towards_food(a, food, world, 1)
        move_towards_food(b, food, world, 1, max_distance=limit)
    else:
        state = rng.getstate()
        move_randomly(a, world, rng, 1, 1)
        after = rng.getstate()
        rng.setstate(state)
        move_randomly(b, world, rng, 1, 1, max_distance=limit)
        assert rng.getstate() == after
    assert a == b


def test_target_and_boundary_shorten_movement():
    rng = random.Random(42)
    world = World(100, 100, rng)
    a = Organism(0, (50, 50), genome=Genome(radius=6))
    move_towards_food(a, Food(0, (53, 54), 25), world, 1, max_distance=10)
    assert a.position == (53, 54)
    b = Organism(1, (99, 50), genome=Genome(radius=6))
    move_randomly(b, world, rng, 0, 1, max_distance=10)
    assert math.dist((99, 50), b.position) == pytest.approx(1)
    assert world.is_position_inside(b.position)


def test_invalid_stored_energy():
    organism = Organism(0, (0, 0), genome=Genome(radius=6))
    organism.energy = -1
    with pytest.raises(ValueError, match="Energy"):
        organism.affordable_movement_distance(.5, 0, 1)


def test_stationary_random_preserves_rng_draw():
    rng = random.Random(42)
    world = World(100, 100, rng)
    organism = Organism(0, (50, 50), genome=Genome(radius=6))
    expected = random.Random(42)
    expected.uniform(-1, 1)
    move_randomly(organism, world, rng, 1, 1, max_distance=0)
    assert rng.getstate() == expected.getstate()
    assert organism.position == (50, 50)
