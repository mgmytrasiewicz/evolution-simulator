"""Verify deterministic allocation of limited food resources."""
from dataclasses import replace
import random

import pytest

from environment.food import Food
from organisms.genome import Genome
from organisms.organism import Organism
from simulation.settings import DEFAULT_SETTINGS
from simulation.simulation import Simulation


def make_environment(seed=42):
    settings = replace(DEFAULT_SETTINGS, initial_population=0,
                       initial_food_count=0, random_seed=seed)
    return Simulation(settings).environment


@pytest.mark.parametrize('positions, winner', [
    ([(10, 0)], None),
    ([(9, 0)], 0),
    ([(8, 0), (5, 0)], 1),
    ([(5, 0), (8, 0)], 0),
    ([(10, 0), (9, 0)], 1),
    ([(6, 8), (0, 9)], 1),
    ([], None),
])
def test_allocation(positions, winner):
    env = make_environment()
    env.food.append(Food(0, (0, 0), 25))
    organisms = [Organism(i, p, genome=Genome(radius=6)) for i, p in enumerate(positions)]
    state = env.world.rng.getstate()
    assert env.resolve_food_consumption(organisms) == int(winner is not None)
    assert len(env.food) == int(winner is None)
    assert [o.energy for o in organisms] == [
        125 if i == winner else 100 for i in range(len(organisms))]
    assert env.world.rng.getstate() == state


@pytest.mark.parametrize('seed', [0, 1, 42, 99])
def test_ties_and_collection_order(seed):
    def run(reverse):
        env = make_environment(seed)
        organisms = [Organism(0, (0, 0), genome=Genome(radius=6)), Organism(1, (0, 0), genome=Genome(radius=6))]
        foods = [Food(0, (0, 0), 25), Food(1, (0, 0), 10)]
        expected_rng = random.Random()
        expected_rng.setstate(env.world.rng.getstate())
        expected = [100, 100]
        for food in foods:
            expected[expected_rng.choice([0, 1])] += food.energy
        env.food.extend(reversed(foods) if reverse else foods)
        assert env.resolve_food_consumption(
            organisms[::-1] if reverse else organisms) == 2
        assert [o.energy for o in organisms] == expected
        assert env.world.rng.getstate() == expected_rng.getstate()
        assert not env.food
        return expected
    assert run(False) == run(True)


@pytest.mark.parametrize('difference, tied', [(5e-10, True), (2e-9, False)])
def test_tolerance(difference, tied):
    env = make_environment()
    env.food.append(Food(0, (0, 0), 25))
    organisms = [Organism(0, (5, 0), genome=Genome(radius=6)),
                 Organism(1, (5 + difference, 0), genome=Genome(radius=6))]
    state = env.world.rng.getstate()
    expected_rng = random.Random()
    expected_rng.setstate(state)
    winner = expected_rng.choice([0, 1]) if tied else 0
    assert env.resolve_food_consumption(organisms) == 1
    assert organisms[winner].energy == 125
    assert env.world.rng.getstate() == expected_rng.getstate()


def test_multiple_food_and_conservation():
    env = make_environment()
    organism = Organism(0, (0, 0), genome=Genome(radius=6))
    env.food.extend([Food(0, (0, 0), 25), Food(1, (9, 0), 10),
                     Food(2, (20, 0), 5)])
    assert env.resolve_food_consumption([organism]) == 2
    assert organism.energy == 135
    assert organism.energy + sum(f.energy for f in env.food) == 140
    assert env.resolve_food_consumption([organism]) == 0
    assert organism.energy == 135


def test_empty_food():
    env = make_environment()
    assert env.resolve_food_consumption([Organism(0, (0, 0), genome=Genome(radius=6))]) == 0


def test_contact_before_distance():
    env = make_environment()
    env.food.append(Food(0, (0, 0), 25))
    small = Organism(0, (5, 0), genome=Genome(radius=1))
    large = Organism(1, (8, 0), genome=Genome(radius=6))
    assert env.resolve_food_consumption([small, large]) == 1
    assert (small.energy, large.energy) == (100, 125)


def test_failed_transfer_preserves_resource():
    env = make_environment()
    food = Food(0, (0, 0), 1e308)
    env.food.append(food)
    organism = Organism(0, (0, 0), genome=Genome(radius=6), energy=1e308)
    with pytest.raises(ValueError):
        env.resolve_food_consumption([organism])
    assert env.food[0] is food
    assert organism.energy == 1e308
