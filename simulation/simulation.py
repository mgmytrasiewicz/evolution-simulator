
"""Coordinate the EvoWorld ecosystem independently of rendering."""

import math
import random

from environment.environment import Environment
from organisms.behavior import (
    find_nearest_food,
    move_randomly,
    move_towards_food,
)
from organisms.population import Population
from simulation.settings import DEFAULT_SETTINGS, Settings
from simulation.world import World


class Simulation:
    """Own ecosystem state and advance it in fixed steps."""

    def __init__(self, settings: Settings = DEFAULT_SETTINGS) -> None:
        rate = settings.updates_per_second
        if type(rate) is not int or rate <= 0:
            raise ValueError("Updates per second must be a positive integer.")

        self.settings = settings
        self.rng = random.Random(settings.random_seed)
        self.world = World(
            settings.world_width, 
            settings.world_height, 
            self.rng
        )
        self.environment = Environment(self.world, settings)
        self.population = Population(self.world, settings)
        
        self.last_basal_expenditure = 0.0
        self.last_movement_expenditure = 0.0
        
        self.step_count = 0
        self._pending_units = 0

    @property
    def timestep(self) -> float:
        """Return the duration of one simulation step in seconds."""
        return 1 / self.settings.updates_per_second

    @property
    def elapsed_time(self) -> float:
        """Return simulated time in seconds."""
        return self.step_count * self.timestep

    def update(self) -> None:
        """Advance organism movement by one fixed simulation step."""
        dt = self.timestep
        basal = self.settings.basal_metabolic_rate
        cost = self.settings.movement_energy_cost

        movements = []
                
        for organism in self.population.organisms:
            target = find_nearest_food(organism, self.environment.food)

            start = organism.position

            limit = organism.affordable_movement_distance(
                basal, cost, dt
            )
            
            if target is None:
                move_randomly(
                    organism,
                    self.world,
                    self.rng,
                    self.settings.turn_rate,
                    dt,
                    max_distance=limit,
                )
            else:
                move_towards_food(
                    organism, 
                    target, 
                    self.world, 
                    dt,
                    max_distance=limit,
                )

            distance = math.dist(start, organism.position)

            # Reject material rounding overshoot before food competition.
            if distance > limit and not math.isclose(
                distance, limit, rel_tol=1e-9, abs_tol=1e-10
            ):
                organism.position = start
                distance = 0.0

            movements.append((organism, distance))

        self.environment.resolve_food_consumption(
            self.population.organisms
        )

        self.last_basal_expenditure = 0.0
        self.last_movement_expenditure = 0.0

        for organism, distance in movements:
            self.last_basal_expenditure += (
                organism.apply_basal_metabolism(basal, dt)
            )

            self.last_movement_expenditure += (
                organism.apply_movement_expenditure(cost, distance)
            )
      
        self.step_count += 1

    def advance(self, elapsed_ms: int) -> int:
        """Run all fixed steps due for the supplied elapsed milliseconds."""
        if type(elapsed_ms) is not int or elapsed_ms < 0:
            raise ValueError(
                "Elapsed milliseconds must be a nonnegative integer."
            )

        self._pending_units += (
            elapsed_ms * self.settings.updates_per_second
        )

        steps, self._pending_units = divmod(
            self._pending_units,
            1000,
        )

        for _ in range(steps):
            self.update()

        return steps
