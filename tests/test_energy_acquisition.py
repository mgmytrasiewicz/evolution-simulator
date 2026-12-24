"""Verify organism energy initialization and acquisition."""

from dataclasses import replace

import pytest

from organisms.genome import Genome
from organisms.organism import Organism
from simulation.settings import DEFAULT_SETTINGS
from simulation.simulation import Simulation


INVALID_ENERGY = [-1, True, float("nan"), float("inf"),
                  float("-inf"), "25", None, 10**400]


def test_default_energy():
    assert Organism(0, (0, 0), genome=Genome(radius=6)).energy == 100


@pytest.mark.parametrize("energy", [0, 12.5, 100])
def test_configured_initial_energy(energy):
    settings = replace(DEFAULT_SETTINGS, initial_organism_energy=energy)
    simulation = Simulation(settings)
    assert simulation.population.organisms
    assert all(o.energy == energy for o in simulation.population.organisms)


@pytest.mark.parametrize("amount", [0, 25, 2.5, 1000])
def test_gain_energy(amount):
    organism = Organism(0, (0, 0), genome=Genome(radius=6))
    organism.gain_energy(amount)
    assert organism.energy == pytest.approx(100 + amount)


def test_repeated_gains_and_independent_reserves():
    first = Organism(0, (0, 0), genome=Genome(radius=6))
    second = Organism(1, (0, 0), genome=Genome(radius=6))
    first.gain_energy(25)
    first.gain_energy(2.5)
    assert first.energy == 127.5
    assert second.energy == 100


@pytest.mark.parametrize("value", INVALID_ENERGY)
def test_invalid_initial_energy(value):
    with pytest.raises(ValueError):
        Organism(0, (0, 0), genome=Genome(radius=6), energy=value)


@pytest.mark.parametrize("value", INVALID_ENERGY)
def test_invalid_configured_energy(value):
    with pytest.raises(ValueError):
        replace(DEFAULT_SETTINGS, initial_organism_energy=value)


@pytest.mark.parametrize("value", INVALID_ENERGY)
def test_invalid_gain_preserves_energy(value):
    organism = Organism(0, (0, 0), genome=Genome(radius=6))
    with pytest.raises(ValueError):
        organism.gain_energy(value)
    assert organism.energy == 100


def test_overflow_preserves_energy():
    organism = Organism(0, (0, 0), genome=Genome(radius=6), energy=1e308)
    with pytest.raises(ValueError):
        organism.gain_energy(1e308)
    assert organism.energy == 1e308


def test_update_without_food_does_not_change_energy():
    simulation = Simulation(replace(DEFAULT_SETTINGS, initial_food_count=0, basal_metabolism_multiplier=0, movement_energy_cost=0))
    before = [o.energy for o in simulation.population.organisms]
    simulation.update()
    assert [o.energy for o in simulation.population.organisms] == before
