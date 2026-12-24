"""Verify genome ownership and direct phenotype expression."""

from dataclasses import FrozenInstanceError

import pytest

from organisms.genome import Genome
from organisms.organism import Organism


GENES = ("speed", "vision_range", "radius", "basal_metabolic_rate",
         "reproduction_threshold")


def test_default_genomes():
    first = Organism(1, (0, 0))
    second = Organism(2, (0, 0))
    assert first.genome == second.genome == Genome()
    assert first.genome is not second.genome


@pytest.mark.parametrize("name", GENES)
def test_phenotype_expression(name):
    genome = Genome(60, 150, 6.5, 1.2, 200)
    organism = Organism(1, (0, 0), genome=genome)
    assert organism.genome is genome
    assert getattr(organism, name) == getattr(genome, name)


@pytest.mark.parametrize("name", GENES)
def test_phenotype_read_only(name):
    organism = Organism(1, (0, 0))
    with pytest.raises(AttributeError):
        setattr(organism, name, 10)
    with pytest.raises(AttributeError):
        delattr(organism, name)
    assert getattr(organism, name) == getattr(organism.genome, name)


@pytest.mark.parametrize("value", [None, {}, 6, "genome", True])
def test_invalid_genome(value):
    with pytest.raises(TypeError, match="Genome instance"):
        Organism(1, (0, 0), genome=value)


def test_genome_cannot_be_replaced_or_deleted():
    organism = Organism(1, (0, 0))
    original = organism.genome
    with pytest.raises(AttributeError):
        organism.genome = Genome(speed=60)
    with pytest.raises(AttributeError):
        del organism.genome
    with pytest.raises(FrozenInstanceError):
        organism.genome.speed = 60
    assert organism.genome is original


def test_shared_genome_independent_state():
    genome = Genome()
    first = Organism(1, (0, 0), genome=genome)
    second = Organism(2, (0, 0), genome=genome)
    first.position = (1, 2)
    first.heading = 1.0
    first.advance_age()
    first.spend_energy(10)
    first.gain_energy(5)
    assert first.energy == 95
    assert first.age == pytest.approx(1 / first.updates_per_second)
    assert second.energy == 100
    assert second.age == 0
    assert second.position == (0, 0)
    assert second.heading == 0
    assert first.genome is second.genome is genome
