"""Validate lifespan configuration and direct organism construction."""

import pytest

from organisms.genome import Genome
from organisms.organism import Organism
from simulation.settings import Settings


@pytest.mark.parametrize("value", [0, -1, True, False, float('nan'),
                                  float('inf'), -float('inf'), '300', None,
                                  10**400])
def test_invalid_lifespan(value):
    with pytest.raises(ValueError, match="max_lifespan"):
        Settings(max_lifespan=value)
    with pytest.raises(ValueError, match="max_lifespan"):
        Organism(0, (0, 0), genome=Genome(radius=6), max_lifespan=value)


@pytest.mark.parametrize("value", [0.01, 300, 600.5])
def test_valid_lifespan(value):
    assert Settings(max_lifespan=value).max_lifespan == value
    assert Organism(0, (0, 0), genome=Genome(radius=6), max_lifespan=value).max_lifespan == value
