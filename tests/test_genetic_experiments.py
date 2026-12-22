"""Controlled genotype–phenotype experiments (G1–G8)."""
from dataclasses import replace
import math

import pytest

from environment.food import Food
from organisms.genome import Genome
from organisms.organism import Organism
from simulation.settings import DEFAULT_SETTINGS
from simulation.simulation import Simulation


def scene(genomes, multiplier=0, cost=0, energy=100):
    """Create isolated organisms with matched one-second clocks."""
    sim = Simulation(replace(
        DEFAULT_SETTINGS, initial_population=0, initial_food_count=0,
        updates_per_second=1, turn_rate=0,
        basal_metabolism_multiplier=multiplier, movement_energy_cost=cost,
    ))
    organisms = [Organism(i, (100, 100 + 200*i), genome=g,
                          energy=energy, updates_per_second=1)
                 for i, g in enumerate(genomes)]
    sim.population.organisms.extend(organisms)
    return sim, organisms


def test_g1_expression():
    genomes = [Genome(20, 50, 4, .5, 120), Genome(60, 150, 8, 1, 200)]
    sim, organisms = scene(genomes)
    sim.update()
    for o, g in zip(organisms, genomes):
        assert o.genome is g
        for name in ('speed', 'vision_range', 'radius',
                     'basal_metabolic_rate', 'reproduction_threshold'):
            assert getattr(o, name) == getattr(g, name)


def test_g2_speed():
    sim, (a, b) = scene([Genome(speed=20), Genome(speed=60)])
    sim.update()
    assert math.dist(a.position, (100, 100)) == pytest.approx(20)
    assert math.dist(b.position, (100, 300)) == pytest.approx(60)


def test_g3_vision():
    sim, (a, b) = scene([Genome(vision_range=50), Genome(vision_range=150)])
    sim.environment.food.extend([Food(0, (100, 175), 25),
                                 Food(1, (100, 375), 25)])
    sim.update()
    assert a.position == pytest.approx((140, 100))
    assert b.position == pytest.approx((100, 340))


def test_g4_radius():
    sim, (a, b) = scene([Genome(speed=0, radius=4), Genome(speed=0, radius=8)])
    sim.environment.food.extend([Food(0, (109, 100), 25),
                                 Food(1, (109, 300), 25)])
    sim.update()
    assert (a.energy, b.energy) == (100, 125)
    assert [f.food_id for f in sim.environment.food] == [0]


def test_g5_metabolism():
    sim, (a, b) = scene([Genome(speed=0, basal_metabolic_rate=.5),
                         Genome(speed=0, basal_metabolic_rate=1)], multiplier=1)
    for _ in range(10):
        sim.update()
    assert (a.energy, b.energy) == (95, 90)
    assert sim.cumulative_basal_expenditure == 15


@pytest.mark.parametrize('multiplier', [0, .5, 1, 2])
def test_g6_multiplier(multiplier):
    g = Genome(speed=0, basal_metabolic_rate=.8)
    sim, (a,) = scene([g], multiplier=multiplier)
    sim.update()
    assert a.energy == pytest.approx(100 - .8*multiplier)
    assert a.genome is g and a.basal_metabolic_rate == .8


def test_g7_survival():
    sim, (a, b) = scene([Genome(speed=0, basal_metabolic_rate=.5),
                         Genome(speed=0, basal_metabolic_rate=1)], multiplier=1)
    for _ in range(99):
        sim.update()
    assert len(sim.population.organisms) == 2
    sim.update()
    assert sim.population.organisms == [a]
    assert b.energy == 0 and b.age == 100
    assert sim.cumulative_starvation_deaths == 1
    for _ in range(100):
        sim.update()
    assert not sim.population.organisms
    assert a.age == 200 and sim.cumulative_starvation_deaths == 2


def test_g8_conservation():
    sim, (a, b) = scene([Genome(speed=20, basal_metabolic_rate=.5),
                         Genome(speed=60, basal_metabolic_rate=1)],
                        multiplier=1, cost=.02)
    sim.environment.food.append(Food(0, (120, 100), 25))
    initial = sim.total_stored_energy
    for _ in range(20):
        sim.update()
        assert abs(sim.last_energy_balance_residual) <= 1e-9
        assert sim.total_stored_energy + sim.cumulative_basal_expenditure + sim.cumulative_movement_expenditure + sim.cumulative_mortality_energy_outflow == pytest.approx(initial, abs=1e-9, rel=0)
    assert not sim.environment.food
    assert sim.cumulative_movement_expenditure > 0
