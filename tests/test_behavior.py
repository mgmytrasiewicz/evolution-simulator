"""Verify persistent movement and reflective boundaries."""

import ast
import math
import random
from dataclasses import replace
from pathlib import Path

import pytest

from organisms.behavior import move_randomly
from organisms.genome import Genome
from organisms.organism import Organism
from simulation.settings import DEFAULT_SETTINGS
from simulation.simulation import Simulation
from simulation.world import World


def move(position, heading, turn_rate=0.0, dt=0.1):
    rng = random.Random(42)
    world = World(100, 100, rng)
    organism = Organism(0, position, genome=Genome(radius=6, speed=40.0), heading=heading)
    move_randomly(organism, world, rng, turn_rate, dt)
    assert world.is_position_inside(organism.position)
    return organism


def test_distance_and_persistence():
    organism = move((50, 50), math.pi / 4)
    assert math.dist((50, 50), organism.position) == pytest.approx(4)
    assert organism.heading == pytest.approx(math.pi / 4)


def test_turn_limit():
    organism = move((50, 50), 1.0, 2.0)
    assert abs(organism.heading - 1.0) <= 0.2


@pytest.mark.parametrize('position,heading,expected', [
    ((1, 50), math.pi, 0),
    ((99, 50), 0, math.pi),
    ((50, 1), 3 * math.pi / 2, math.pi / 2),
    ((50, 99), math.pi / 2, 3 * math.pi / 2),
    ((99, 99), math.pi / 4, 5 * math.pi / 4),
])
def test_reflection(position, heading, expected):
    organism = move(position, heading)
    assert organism.heading == pytest.approx(expected)


def test_clamp_discards_overshoot():
    assert move((99, 50), 0).position[0] == math.nextafter(100.0, 0.0)


def test_zero_time():
    organism = move((50, 50), 1.0, 2.0, 0.0)
    assert organism.position == (50, 50)
    assert organism.heading == 1.0


def test_seeded_trajectory_and_bounds():
    first, second = Simulation(), Simulation()
    for _ in range(1000):
        first.update()
        second.update()
        assert all(first.world.is_position_inside(o.position)
                   for o in first.population.organisms)
    assert first.population.organisms == second.population.organisms


def test_empty_population():
    sim = Simulation(replace(DEFAULT_SETTINGS, initial_population=0))
    sim.update()
    assert sim.population.organisms == []
    assert sim.step_count == 1


@pytest.mark.parametrize('name', ['movement_speed', 'turn_rate'])
@pytest.mark.parametrize('value', [-1, float('inf'), float('nan'), True, 'fast'])
def test_invalid_settings(name, value):
    with pytest.raises(ValueError):
        replace(DEFAULT_SETTINGS, **{name: value})


def test_single_clock_tick():
    tree = ast.parse((Path(__file__).resolve().parents[1] / 'main.py').read_text())
    calls = [node for node in ast.walk(tree) if isinstance(node, ast.Call)
             and isinstance(node.func, ast.Attribute) and node.func.attr == 'tick'
             and isinstance(node.func.value, ast.Name) and node.func.value.id == 'clock']
    assert len(calls) == 1
