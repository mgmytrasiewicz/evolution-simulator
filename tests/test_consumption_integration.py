"""Verify automatic resource acquisition in fixed simulation steps."""
from dataclasses import replace

import pytest

from environment.food import Food
from organisms.genome import Genome
from organisms.organism import Organism
from simulation.settings import DEFAULT_SETTINGS
from simulation.simulation import Simulation


def scene(organisms, foods, seed=42):
    sim = Simulation(replace(DEFAULT_SETTINGS, basal_metabolism_multiplier=0, movement_energy_cost=0, initial_population=0,
                             initial_food_count=0, updates_per_second=4,
                             random_seed=seed))
    sim.population.organisms.extend(organisms)
    sim.environment.food.extend(foods)
    return sim


@pytest.mark.parametrize('reverse', [False, True])
def test_all_move_before_competition(reverse):
    a = Organism(0, (85, 100), genome=Genome(radius=6, speed=40))
    b = Organism(1, (110, 100), genome=Genome(radius=6, speed=40))
    sim = scene([b, a] if reverse else [a, b], [Food(0, (100, 100), 25)])
    sim.update()
    assert a.position == (95, 100)
    assert b.position == (100, 100)
    assert (a.energy, b.energy) == (100, 125)
    assert not sim.environment.food
    assert sim.step_count == 1


def test_retarget_next_step():
    o = Organism(0, (100, 100), genome=Genome(radius=6))
    sim = scene([o], [Food(0, (105, 100), 25), Food(1, (130, 100), 25)])
    sim.update()
    assert o.position == (105, 100)
    assert o.energy == 125
    sim.update()
    assert o.position == (115, 100)
    assert o.energy == 125
    sim.update()
    assert o.energy == 150
    assert not sim.environment.food


def test_multiple_food_and_no_repeat():
    o = Organism(0, (100, 100), genome=Genome(radius=6, speed=0))
    sim = scene([o], [Food(0, (100, 100), 25), Food(1, (109, 100), 10)])
    sim.update()
    assert o.energy == 135
    assert not sim.environment.food
    sim.update()
    assert o.energy == 135


def test_separated_food_remains():
    o = Organism(0, (100, 100), genome=Genome(radius=6, speed=0))
    food = Food(0, (110, 100), 25)
    sim = scene([o], [food])
    sim.update()
    assert sim.environment.food == [food]
    assert o.energy == 100


def test_empty_population():
    food = Food(0, (100, 100), 25)
    sim = scene([], [food])
    sim.update()
    assert sim.environment.food == [food]
    assert sim.step_count == 1


def test_seeded_tie_during_update():
    def run():
        a = Organism(0, (95, 100), genome=Genome(radius=6, speed=0))
        b = Organism(1, (105, 100), genome=Genome(radius=6, speed=0))
        sim = scene([a, b], [Food(0, (100, 100), 25)])
        sim.update()
        assert sorted([a.energy, b.energy]) == [100, 125]
        assert not sim.environment.food
        return a.energy, b.energy, sim.rng.getstate()
    assert run() == run()
