"""Verify descriptor compatibility with the public organism interface."""

from copy import copy, deepcopy
from dataclasses import asdict, fields, replace
import inspect
import pickle

import pytest

from organisms.genome import Genome
from organisms.organism import Organism


def test_constructor_signature():
    parameters = inspect.signature(Organism).parameters
    assert list(parameters) == [
        "organism_id", "position", "genome", "heading", "energy",
        "max_lifespan", "updates_per_second",
    ]
    genome = Genome(speed=60)
    organism = Organism(1, (2, 3), genome, 1.0, 80, 200, 30)
    assert organism.genome is genome
    assert (organism.heading, organism.energy, organism.max_lifespan,
            organism.updates_per_second) == (1.0, 80, 200, 30)


def test_dataclass_factory_and_fields():
    genome_field = next(f for f in fields(Organism) if f.name == "genome")
    assert genome_field.default_factory is Genome
    assert Organism(1, (0, 0)).genome is not Organism(1, (0, 0)).genome


def test_equality_repr_and_asdict():
    organism = Organism(1, (0, 0))
    assert organism == Organism(1, (0, 0))
    assert organism != Organism(1, (0, 0), Genome(speed=60))
    assert f"genome={organism.genome!r}" in repr(organism)
    assert asdict(organism)["genome"] == asdict(organism.genome)


@pytest.mark.parametrize("clone", [copy, deepcopy, lambda o: pickle.loads(pickle.dumps(o))])
def test_copy_and_pickle(clone):
    original = Organism(1, (0, 0), Genome(speed=60))
    original.advance_age()
    result = clone(original)
    assert result is not original
    assert result == original
    result.energy = 20
    assert original.energy == 100
    with pytest.raises(AttributeError):
        result.genome = Genome()
    with pytest.raises(AttributeError):
        del result.genome


def test_replace_constructs_new_organism():
    original = Organism(1, (0, 0))
    genome = Genome(speed=60)
    result = replace(original, genome=genome)
    assert result.genome is genome
    assert original.genome == Genome()
    with pytest.raises(AttributeError):
        result.genome = original.genome


def test_same_genome_reassignment_rejected():
    organism = Organism(1, (0, 0))
    with pytest.raises(AttributeError):
        organism.genome = organism.genome


def test_uninitialized_genome_read():
    organism = Organism.__new__(Organism)
    assert not hasattr(organism, "genome")
    with pytest.raises(AttributeError):
        del organism.genome
