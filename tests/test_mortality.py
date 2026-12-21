"""Verify mortality rules independently of lifecycle integration."""

from dataclasses import FrozenInstanceError
import math

import pytest

from organisms.mortality import DeathCause, DeathRecord, classify_death
from organisms.genome import Genome
from organisms.organism import Organism
from simulation.settings import Settings
from simulation.simulation import Simulation


@pytest.mark.parametrize(
    "energy, age_steps, expected",
    [
        (100.0, 0, None),
        (100.0, 8999, None),
        (100.0, 9000, DeathCause.OLD_AGE),
        (100.0, 9001, DeathCause.OLD_AGE),
        (0.0, 0, DeathCause.STARVATION),
        (0.0, 8999, DeathCause.STARVATION),
        (0.0, 9000, DeathCause.STARVATION),
        (0.0, 9001, DeathCause.STARVATION),
        (math.nextafter(0.0, 1.0), 8999, None),
        (math.nextafter(0.0, 1.0), 9000, DeathCause.OLD_AGE),
        (-0.0, 0, DeathCause.STARVATION),
    ],
)
def test_classification(energy, age_steps, expected):
    organism = Organism(0, (0, 0), genome=Genome(radius=6), energy=energy)
    organism.age_steps = age_steps
    before = vars(organism).copy()
    assert classify_death(organism) is expected
    assert classify_death(organism) is expected
    assert vars(organism) == before


@pytest.mark.parametrize("rate", [15, 30, 60])
def test_fractional_lifespan(rate):
    organism = Organism(0, (0, 0), genome=Genome(radius=6), max_lifespan=0.11, updates_per_second=rate)
    while organism.age < organism.max_lifespan:
        assert classify_death(organism) is None
        organism.advance_age()
    assert classify_death(organism) is DeathCause.OLD_AGE
    assert (organism.age_steps - 1) / rate < organism.max_lifespan


def test_death_cause_values():
    assert {cause.value for cause in DeathCause} == {"starvation", "old_age"}


def test_death_record_snapshot():
    organism = Organism(7, (0, 0), genome=Genome(radius=6), energy=40)
    organism.age_steps = 9000
    record = DeathRecord(organism.organism_id, DeathCause.OLD_AGE,
                         organism.age, organism.energy, 9030, 301.0)
    organism.energy = 0
    organism.advance_age()
    assert record == DeathRecord(7, DeathCause.OLD_AGE, 300.0, 40, 9030, 301.0)
    with pytest.raises(FrozenInstanceError):
        record.energy_at_death = 0


def test_classification_matches_activated_mortality():
    sim = Simulation(Settings(initial_population=1, initial_food_count=0,
                              initial_organism_energy=0, max_lifespan=0.01))
    organism = sim.population.organisms[0]
    sim.update()
    assert classify_death(organism) is DeathCause.STARVATION
    assert sim.last_death_records[0].cause is DeathCause.STARVATION
    sim.update()
    assert not sim.population.organisms
    assert organism.age_steps == 1
