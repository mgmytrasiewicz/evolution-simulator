
"""Manage the initial organism population."""

import math

from organisms.mortality import DeathRecord, classify_death
from organisms.organism import Organism
from simulation.settings import Settings
from simulation.world import World


class Population:
    """Own the collection of organisms."""

    def __init__(
        self,
        world: World,
        settings: Settings,
    ) -> None:
        if settings.initial_population < 0:
            raise ValueError(
                "Initial population cannot be negative."
            )

        radius = settings.organism_radius

        if not isinstance(radius, int) or radius <= 0:
            raise ValueError(
                "Organism radius must be a positive integer."
            )

        self.world = world
        self.organisms: list[Organism] = []

        for organism_id in range(
            settings.initial_population
        ):
            self.organisms.append(
                Organism(
                    organism_id,
                    world.random_position(),
                    radius,
                    speed=settings.movement_speed,
                    vision_range=settings.vision_range,
                    heading=world.rng.uniform(
                        0.0,
                        math.tau,
                    ),
                    energy=settings.initial_organism_energy,
                    max_lifespan=settings.max_lifespan,
                    updates_per_second=settings.updates_per_second,
                )
            )

    
    def remove_dead(
        self, step: int, simulation_time: float
    ) -> tuple[DeathRecord, ...]:
        """Process a completed mortality checkpoint in population order.

        The caller must settle energy and advance ages first, and account
        for the returned records' energy outflow. Not called by update yet.
        """
        if type(step) is not int or step <= 0:
            raise ValueError("Death step must be a positive integer.")

        if (isinstance(simulation_time, bool)
                or not isinstance(simulation_time, (int, float))
                or not math.isfinite(simulation_time)
                or simulation_time <= 0):
            raise ValueError("Death time must be finite and positive.")

        survivors: list[Organism] = []
        records: list[DeathRecord] = []

        for organism in self.organisms:
            cause = classify_death(organism)

            if cause is None:
                survivors.append(organism)
            else:
                records.append(DeathRecord(
                    organism_id=organism.organism_id,
                    cause=cause,
                    age=organism.age,
                    energy_at_death=organism.energy,
                    step=step,
                    simulation_time=simulation_time,
                ))

        result = tuple(records)
        self.organisms[:] = survivors

        return result
