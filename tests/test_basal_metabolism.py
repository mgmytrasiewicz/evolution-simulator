
"""Verify isolated basal metabolism and timestep consistency."""

import pytest

from organisms.genome import Genome
from organisms.organism import Organism
from simulation.settings import DEFAULT_SETTINGS


@pytest.mark.parametrize(
    "initial, rate, dt, spent, remaining",
    [
        (100, 0.5, 2, 1, 99),
        (100, 0.5, 0, 0, 100),
        (100, 0, 2, 0, 100),
        (0, 0.5, 2, 0, 0),
        (1, 0.5, 2, 1, 0),
        (0.25, 0.5, 2, 0.25, 0),
        (100, 1e308, 2, 100, 0),
        (100, 10**308, 10**308, 100, 0),
    ],
)
def test_basal_expenditure(initial, rate, dt, spent, remaining):
    organism = Organism(0, (0, 0), genome=Genome(radius=6), energy=initial)

    assert organism.apply_basal_metabolism(
        rate, dt
    ) == pytest.approx(spent)

    assert organism.energy == pytest.approx(remaining)
    assert organism.energy >= 0


@pytest.mark.parametrize("name", ["rate", "dt"])
@pytest.mark.parametrize(
    "value",
    [-1, True, False, float("nan"), float("inf"),
     float("-inf"), "1", None, 10**400],
)
def test_invalid_input_preserves_state(name, value):
    organism = Organism(0, (0, 0), genome=Genome(radius=6))

    arguments = {"rate": 0.5, "dt": 1.0}
    arguments[name] = value

    before = vars(organism).copy()

    with pytest.raises(ValueError, match=name):
        organism.apply_basal_metabolism(**arguments)

    assert vars(organism) == before


@pytest.mark.parametrize("frequency", [15, 30, 60, 120])
def test_timestep_consistency(frequency):
    organism = Organism(0, (0, 0), genome=Genome(radius=6))

    spent = sum(
        organism.apply_basal_metabolism(
            DEFAULT_SETTINGS.basal_metabolic_rate,
            1 / frequency,
        )
        for _ in range(10 * frequency)
    )

    assert spent == pytest.approx(
        5, rel=1e-9, abs=1e-8
    )
    assert organism.energy == pytest.approx(
        95, rel=1e-9, abs=1e-8
    )


def test_invalid_stored_energy():
    organism = Organism(0, (0, 0), genome=Genome(radius=6))
    organism.energy = -1

    with pytest.raises(ValueError, match="Energy"):
        organism.apply_basal_metabolism(0.5, 1)

    assert organism.energy == -1


def test_metabolism_preserves_other_state_and_allows_recovery():
    organism = Organism(0, (3, 4), genome=Genome(radius=6), energy=0.25)
    before = vars(organism).copy()

    assert organism.apply_basal_metabolism(0.5, 1) == 0.25
    assert vars(organism) == {**before, "energy": 0}

    organism.gain_energy(2)

    assert organism.apply_basal_metabolism(0.5, 1) == 0.5
    assert organism.energy == 1.5
