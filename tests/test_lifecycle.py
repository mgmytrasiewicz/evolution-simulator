"""Verify isolated mortality removal before ledger integration."""

import pytest

from organisms.mortality import DeathCause, DeathRecord
from simulation.settings import Settings
from simulation.simulation import Simulation


def make_sim(count=6):
    return Simulation(Settings(initial_population=count, initial_food_count=0,
                               basal_metabolic_rate=0, movement_speed=0))


def test_mixed_population_stable_removal(monkeypatch):
    sim = make_sim()
    population = sim.population
    original = population.organisms
    organisms = original.copy()
    organisms[1].energy = 0
    organisms[2].age_steps = 9000
    organisms[2].energy = 40
    organisms[5].age_steps = 9000
    organisms[5].energy = 0
    from organisms import population as module
    classify = module.classify_death
    calls = []

    def tracked(organism):
        calls.append(organism.organism_id)
        return classify(organism)

    monkeypatch.setattr(module, "classify_death", tracked)
    rng_before = sim.rng.getstate()
    states = [vars(o).copy() for o in organisms]
    records = population.remove_dead(9000, 300.0)
    assert calls == list(range(6))
    assert population.organisms is original
    assert [o.organism_id for o in original] == [0, 3, 4]
    assert all(o is organisms[i] for o, i in zip(original, [0, 3, 4]))
    assert records == (
        DeathRecord(1, DeathCause.STARVATION, 0, 0, 9000, 300.0),
        DeathRecord(2, DeathCause.OLD_AGE, 300, 40, 9000, 300.0),
        DeathRecord(5, DeathCause.STARVATION, 300, 0, 9000, 300.0),
    )
    assert [vars(o) for o in organisms] == states
    assert sim.rng.getstate() == rng_before
    assert population.remove_dead(9001, 9001 / 30) == ()
    organisms[2].energy = 1
    assert records[1].energy_at_death == 40


@pytest.mark.parametrize("count", [0, 1, 6])
def test_no_deaths(count):
    population = make_sim(count).population
    original = population.organisms
    before = original.copy()
    assert population.remove_dead(1, 1 / 30) == ()
    assert population.organisms is original
    assert original == before


def test_extinction_and_no_subsequent_activity():
    sim = make_sim(3)
    removed = sim.population.organisms.copy()
    for organism in removed:
        organism.energy = 0
    sim.update()
    records = sim.population.remove_dead(sim.step_count, sim.elapsed_time)
    assert len(records) == 3
    assert not sim.population.organisms
    before = [vars(o).copy() for o in removed]
    sim.update()
    assert sim.step_count == 2
    assert [vars(o) for o in removed] == before
    assert sim.population.remove_dead(2, 2 / 30) == ()
    assert sim.last_energy_balance_residual == 0


@pytest.mark.parametrize("step,time", [(0, 1), (-1, 1), (True, 1),
                                        (1.5, 1), (1, 0), (1, -1),
                                        (1, float('nan')), (1, float('inf')),
                                        (1, True), (1, '1')])
def test_invalid_checkpoint_preserves_population(step, time):
    population = make_sim(1).population
    population.organisms[0].energy = 0
    before = population.organisms.copy()
    with pytest.raises(ValueError):
        population.remove_dead(step, time)
    assert population.organisms == before


def test_classification_failure_does_not_partially_remove(monkeypatch):
    from organisms import population as module
    population = make_sim(2).population
    population.organisms[0].energy = 0
    before = population.organisms.copy()
    classify = module.classify_death

    def fail_second(organism):
        if organism.organism_id == 1:
            raise RuntimeError("classification failed")
        return classify(organism)

    monkeypatch.setattr(module, "classify_death", fail_second)
    with pytest.raises(RuntimeError):
        population.remove_dead(1, 1 / 30)
    assert population.organisms == before
