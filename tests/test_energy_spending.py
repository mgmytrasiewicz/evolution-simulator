
"""Verify safe deduction of organism energy reserves."""

import pytest

from organisms.genome import Genome
from organisms.organism import Organism


@pytest.mark.parametrize(
    "initial, requested, spent, remaining",
    [
        (100, 25, 25, 75),
        (100, 100, 100, 0),
        (100, 150, 100, 0),
        (100, 0, 0, 100),
        (0, 25, 0, 0),
        (0, 0, 0, 0),
        (12.5, 2.25, 2.25, 10.25),
        (0.3, 0.1, 0.1, 0.2),
        (1e308, 1e308, 1e308, 0),
    ],
)
def test_spend_energy(initial, requested, spent, remaining):
    organism = Organism(0, (0, 0), genome=Genome(radius=6), energy=initial)
    assert organism.spend_energy(requested) == pytest.approx(spent)
    assert organism.energy == pytest.approx(remaining)
    assert organism.energy >= 0


@pytest.mark.parametrize(
    "value",
    [-1, -0.01, True, False, float("nan"), float("inf"),
     float("-inf"), "25", None, 10**400],
)
def test_invalid_spending_preserves_energy(value):
    organism = Organism(0, (0, 0), genome=Genome(radius=6))
    with pytest.raises(ValueError, match="Energy"):
        organism.spend_energy(value)
    assert organism.energy == 100


def test_invalid_stored_energy_is_rejected():
    organism = Organism(0, (0, 0), genome=Genome(radius=6))
    organism.energy = -1
    with pytest.raises(ValueError, match="Energy"):
        organism.spend_energy(1)
    assert organism.energy == -1


def test_repeated_spending_and_recovery():
    organism = Organism(0, (0, 0), genome=Genome(radius=6))
    assert organism.spend_energy(60) == 60
    assert organism.spend_energy(60) == 40
    assert organism.spend_energy(1) == 0
    organism.gain_energy(25)
    assert organism.spend_energy(10) == 10
    assert organism.energy == 15


def test_spending_does_not_change_other_organism_state():
    first = Organism(0, (3, 4), genome=Genome(radius=6))
    second = Organism(1, (0, 0), genome=Genome(radius=6))
    before = vars(first).copy()
    first.spend_energy(25)
    assert vars(first) == {**before, "energy": 75}
    assert second.energy == 100
