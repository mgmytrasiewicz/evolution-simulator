"""Verify chronological aging independently of mortality."""

import pytest

from organisms.genome import Genome
from organisms.organism import Organism
from simulation.settings import Settings
from simulation.simulation import Simulation


def test_initial_age_and_lifespan():
    organism = Organism(0, (0, 0), genome=Genome(radius=6))
    assert organism.age_steps == 0
    assert organism.age == 0.0
    assert organism.max_lifespan == 300.0


@pytest.mark.parametrize("rate", [15, 30, 60])
def test_age_follows_completed_steps(rate):
    sim = Simulation(Settings(initial_population=2, initial_food_count=0,
                              updates_per_second=rate, max_lifespan=12.5))
    assert sim.advance(1000) == rate
    for organism in sim.population.organisms:
        assert organism.age_steps == rate
        assert organism.age == 1.0
        assert organism.max_lifespan == 12.5


def test_partial_time_and_zero_time_do_not_age():
    sim = Simulation(Settings(initial_population=1, initial_food_count=0))
    organism = sim.population.organisms[0]
    assert sim.advance(0) == 0
    assert sim.advance(33) == 0
    assert organism.age == 0
    assert sim.advance(1) == 1
    assert organism.age_steps == 1


def test_age_stops_at_lifespan():
    sim = Simulation(Settings(initial_population=1, initial_food_count=0,
                              max_lifespan=1, basal_metabolism_multiplier=0,
                              movement_speed=0))
    organism = sim.population.organisms[0]
    sim.advance(999)
    assert organism.age < organism.max_lifespan
    assert sim.population.organisms == [organism]
    sim.advance(1)
    assert organism.age == organism.max_lifespan
    assert not sim.population.organisms
    sim.update()
    assert organism.age == organism.max_lifespan


def test_default_lifespan_boundary():
    organism = Organism(0, (0, 0), genome=Genome(radius=6))
    for _ in range(8999):
        organism.advance_age()
    assert organism.age < 300
    organism.advance_age()
    assert organism.age == 300


def test_invalid_elapsed_time_does_not_age():
    sim = Simulation(Settings(initial_population=1, initial_food_count=0))
    with pytest.raises(ValueError):
        sim.advance(-1)
    assert sim.population.organisms[0].age_steps == 0


def test_rejected_update_does_not_age():
    sim = Simulation(Settings(initial_population=1, initial_food_count=0))
    organism = sim.population.organisms[0]
    organism.energy = -1
    with pytest.raises(ValueError):
        sim.update()
    assert organism.age_steps == sim.step_count == 0
