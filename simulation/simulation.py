
"""Coordinate the EvoWorld ecosystem independently of rendering."""

import math
import random

from environment.environment import Environment
from organisms.behavior import (
    find_nearest_food,
    move_randomly,
    move_towards_food,
)
from organisms.mortality import DeathCause, DeathRecord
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
        self.world = World(settings.world_width, settings.world_height, self.rng)
        self.environment = Environment(self.world, settings)
        self.population = Population(self.world, settings)
        self.last_basal_expenditure = 0.0
        self.last_movement_expenditure = 0.0
        self.cumulative_basal_expenditure = 0.0
        self.cumulative_movement_expenditure = 0.0
        self.last_energy_balance_residual = 0.0
        self.last_death_records: tuple[DeathRecord, ...] = ()
        self.last_mortality_energy_outflow = 0.0
        self.cumulative_mortality_energy_outflow = 0.0
        self.cumulative_deaths = 0
        self.cumulative_starvation_deaths = 0
        self.cumulative_old_age_deaths = 0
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

    @property
    def total_stored_energy(self) -> float:
        """Return the finite inventory of food and organism energy in EU."""
        values = [o.energy for o in self.population.organisms]
        values.extend(f.energy for f in self.environment.food)
        try:
            for value in values:
                if (isinstance(value, bool)
                        or not isinstance(value, (int, float))
                        or not math.isfinite(value) or value < 0):
                    raise ValueError("Stored energy must be finite and nonnegative.")
            return math.fsum(values)
        except OverflowError as exc:
            raise ValueError("Total stored energy exceeds numeric limits.") from exc

    def update(self) -> None:
        """Advance movement, food acquisition, expenditure, age and mortality by one step."""
        dt = self.timestep
        # Settings are immutable and validated at construction. The inventory
        # validates reserves before the loop; food transfers validate any gains.
        multiplier = float(self.settings.basal_metabolism_multiplier)
        cost = float(self.settings.movement_energy_cost)
        before = self.total_stored_energy
        # Reject unrepresentable accounting totals before mutating state.
        try:
            math.fsum((before, self.cumulative_basal_expenditure,
                       self.cumulative_movement_expenditure,
                       self.cumulative_mortality_energy_outflow))
        except OverflowError as exc:
            raise ValueError("Energy accounting exceeds numeric limits.") from exc
        basal_requests = [
            (float(o.basal_metabolic_rate) * dt) * multiplier
            for o in self.population.organisms
        ]
        if any(not math.isfinite(amount) for amount in basal_requests):
            raise ValueError("Basal expenditure exceeds numeric limits.")
        movements = []
        for organism, basal_requested in zip(
            self.population.organisms, basal_requests
        ):
            target = find_nearest_food(organism, self.environment.food)
            start = organism.position
            start_heading = organism.heading
            budget = organism.energy - min(organism.energy, basal_requested)
            limit = float(budget) / cost if cost > 0 else math.inf
            if target is None:
                move_randomly(
                    organism, self.world, self.rng,
                    self.settings.turn_rate, dt, max_distance=limit,
                )
            else:
                move_towards_food(
                    organism, target, self.world, dt, max_distance=limit,
                )
            distance = math.dist(start, organism.position) if cost > 0 else 0.0
            requested = cost * distance
            # Compare in energy units, not an absolute distance tolerance.
            if cost > 0:
                after_basal = organism.energy_after_spending(
                    organism.energy, basal_requested
                )
                payable = after_basal - organism.energy_after_spending(
                    after_basal, requested
                ) if math.isfinite(requested) else 0.0
                if (not math.isfinite(distance) or not math.isfinite(requested)
                        or (distance > 0 and (budget == 0 or requested == 0 or payable == 0))
                        or not math.isclose(payable, requested, rel_tol=1e-9,
                                            abs_tol=1e-12)
                        or (requested > budget and not math.isclose(
                            requested, budget, rel_tol=1e-9, abs_tol=0.0))):
                    organism.position = start
                    organism.heading = start_heading
                    requested = 0.0
            movements.append((organism, basal_requested, requested))

        self.environment.resolve_food_consumption(self.population.organisms)
        basal_spent = []
        movement_spent = []
        for organism, basal_requested, requested in movements:
            basal_spent.append(organism._spend_validated_energy(basal_requested))
            movement_spent.append(organism._spend_validated_energy(requested))
        self.last_basal_expenditure = math.fsum(basal_spent)
        self.last_movement_expenditure = math.fsum(movement_spent)
        self.cumulative_basal_expenditure += self.last_basal_expenditure
        self.cumulative_movement_expenditure += self.last_movement_expenditure
        for organism, _, _ in movements:
            organism.advance_age()
        completed_step = self.step_count + 1
        self.last_death_records = self.population.remove_dead(
            completed_step, completed_step * dt
        )
        self.last_mortality_energy_outflow = math.fsum(
            record.energy_at_death for record in self.last_death_records
        )
        self.cumulative_mortality_energy_outflow += self.last_mortality_energy_outflow
        self.cumulative_deaths += len(self.last_death_records)
        self.cumulative_starvation_deaths += sum(
            record.cause is DeathCause.STARVATION for record in self.last_death_records
        )
        self.cumulative_old_age_deaths += sum(
            record.cause is DeathCause.OLD_AGE for record in self.last_death_records
        )
        self.last_energy_balance_residual = math.fsum((
            self.total_stored_energy, -before,
            self.last_basal_expenditure, self.last_movement_expenditure,
            self.last_mortality_energy_outflow,
        ))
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
