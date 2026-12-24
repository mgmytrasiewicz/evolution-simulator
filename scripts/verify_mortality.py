"""Headless scientific experiments E1–E10; no production defaults changed."""
from dataclasses import replace
import math

from environment.food import Food
from organisms.mortality import DeathCause
from scripts.calibrate_energy import check_balance, controlled_depletion, matched_scene, summarize
from simulation.settings import DEFAULT_SETTINGS
from simulation.simulation import Simulation


def scene(**changes):
    settings = replace(DEFAULT_SETTINGS, initial_population=1,
                       initial_food_count=0, movement_speed=0,
                       updates_per_second=1)
    return Simulation(replace(settings, **changes))


def checked_step(sim, initial):
    sim.update()
    check_balance(sim, initial)
    assert len(sim.population.organisms) + sim.cumulative_deaths == sim.settings.initial_population
    assert sim.cumulative_deaths == sim.cumulative_starvation_deaths + sim.cumulative_old_age_deaths


def run():
    sim = scene(max_lifespan=3, basal_metabolism_multiplier=0)
    for _ in range(2):
        checked_step(sim, 100)
        assert len(sim.population.organisms) == 1
    checked_step(sim, 100)
    assert sim.last_death_records[0].cause is DeathCause.OLD_AGE
    assert sim.last_death_records[0].age == 3
    print('PASS E1 age-only: 3 s')
    controlled_depletion(0, 30, .5, .02)
    print('PASS E2 stationary')
    controlled_depletion(40, 30, .5, .02)
    print('PASS E3 moving')
    sim = scene(initial_organism_energy=0)
    sim.environment.food.append(Food(0, sim.population.organisms[0].position, 25))
    checked_step(sim, 25)
    assert sim.population.organisms[0].energy == 24.5
    print('PASS E4 food rescue: 24.5 EU')
    sim = scene(initial_organism_energy=.5, max_lifespan=1)
    checked_step(sim, .5)
    assert sim.last_death_records[0].cause is DeathCause.STARVATION
    print('PASS E5 precedence')
    sim = scene(max_lifespan=3)
    for _ in range(3):
        checked_step(sim, 100)
    assert sim.cumulative_mortality_energy_outflow == 98.5
    print('PASS E6 outflow: 98.5 EU')
    for _ in range(10):
        checked_step(sim, 100)
    assert sim.elapsed_time == 13 and sim.cumulative_deaths == 1
    assert not sim.last_death_records and summarize(sim)['mean'] is None
    print('PASS E7 extinction: time 13 s')
    a, b = [scene(initial_population=10, initial_food_count=20, max_lifespan=10, movement_speed=40) for _ in range(2)]
    initial = a.total_stored_energy
    for _ in range(15):
        for s in (a,b):
            checked_step(s, initial)
        assert a.population.organisms == b.population.organisms
        assert a.environment.food == b.environment.food
        assert a.rng.getstate() == b.rng.getstate()
        assert a.last_death_records == b.last_death_records
        assert summarize(a) == summarize(b)
    print('PASS E8 deterministic replay')
    for seed in (42,123,999):
        scenes = [matched_scene(seed, n, .5, .02) for n in (0,100,200,400)]
        assert all(s.population.organisms == scenes[0].population.organisms and s.rng.getstate() == scenes[0].rng.getstate() for s in scenes)
        for s in scenes:
            initial = s.total_stored_energy
            for _ in range(90*s.settings.updates_per_second):
                checked_step(s, initial)
            print(f'E9 seed={seed} food={s.settings.initial_food_count} active={len(s.population.organisms)} deaths={s.cumulative_deaths}')
    print('PASS E9 matched densities (exploratory)')
    for rate in (15,30,60):
        for speed in (0,40):
            controlled_depletion(speed, rate, .5, .02)
        sim = scene(updates_per_second=rate, max_lifespan=.11, basal_metabolism_multiplier=0)
        while sim.population.organisms:
            checked_step(sim,100)
        assert sim.step_count == math.ceil(.11*rate)
    print('PASS E10 update frequencies')


if __name__ == '__main__':
    run()
