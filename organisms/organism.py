
"""Represent individual organisms in the simulation."""

from dataclasses import dataclass, field
import math

from organisms.genome import Genome
from simulation.settings import DEFAULT_SETTINGS, validate_lifespan


@dataclass
class Organism:
    """Represent an individual organism in the virtual world."""

    organism_id: int
    position: tuple[float, float]
    genome: Genome = field(default_factory=Genome)
    heading: float = 0.0
    energy: float = 100.0

    max_lifespan: float = DEFAULT_SETTINGS.max_lifespan
    updates_per_second: int = DEFAULT_SETTINGS.updates_per_second
    age_steps: int = field(default=0, init=False)

    @property
    def speed(self) -> float:
        """Return the inherited speed."""
        return self.genome.speed

    @property
    def vision_range(self) -> float:
        """Return the inherited vision range."""
        return self.genome.vision_range

    @property
    def radius(self) -> float:
        """Return the inherited radius."""
        return self.genome.radius

    @property
    def basal_metabolic_rate(self) -> float:
        """Return the inherited basal metabolic rate."""
        return self.genome.basal_metabolic_rate

    @property
    def reproduction_threshold(self) -> float:
        """Return the inherited reproduction threshold."""
        return self.genome.reproduction_threshold

    @property
    def age(self) -> float:
        """Return chronological age in simulation seconds."""
        return self.age_steps / self.updates_per_second

    def advance_age(self) -> None:
        """Count one completed simulation step."""
        self.age_steps += 1

    def __post_init__(self) -> None:
        """Validate the genome, initial energy reserve and aging parameters."""
        if not isinstance(self.genome, Genome):
            raise TypeError("genome must be a Genome instance.")
        self._validate_energy(self.energy)
        validate_lifespan(self.max_lifespan)
        if type(self.updates_per_second) is not int or self.updates_per_second <= 0:
            raise ValueError("Updates per second must be a positive integer.")

    @staticmethod
    def _validate_energy(value: float) -> None:
        """Reject invalid energy quantities."""
        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or value < 0
        ):
            raise ValueError(
                "Energy must be finite and nonnegative."
            )

        try:
            finite = math.isfinite(value)
        except OverflowError:
            finite = False

        if not finite:
            raise ValueError(
                "Energy must be finite and nonnegative."
            )

    def gain_energy(self, amount: float) -> None:
        """Increase stored energy without exceeding numeric limits."""
        self._validate_energy(amount)
        self._validate_energy(self.energy)

        updated_energy = self.energy + amount

        self._validate_energy(updated_energy)
        if not math.isclose(updated_energy - self.energy, amount,
                            rel_tol=1e-9, abs_tol=0.0):
            raise ValueError("Food energy transfer cannot be represented accurately.")
        self.energy = updated_energy

    def spend_energy(self, amount: float) -> float:
        """Deduct up to the requested energy and return the actual debit."""
        self._validate_energy(amount)
        self._validate_energy(self.energy)

        return self._spend_validated_energy(amount)

    def _spend_validated_energy(self, amount: float) -> float:
        """Debit an already validated reserve and request (allowing +inf)."""
        before = self.energy
        self.energy = self.energy_after_spending(before, amount)
        return before - self.energy

    @staticmethod
    def energy_after_spending(before: float, amount: float) -> float:
        """Preview a debit for already validated nonnegative quantities."""
        requested = min(before, amount)
        remaining = before - requested
        # Round toward the reserve if subtraction would overspend.
        if before - remaining > requested:
            remaining = math.nextafter(remaining, math.inf)
        return remaining

    def apply_basal_metabolism(self, rate: float, dt: float) -> float:
        """Spend maintenance energy for dt seconds at rate EU/s."""
        for name, value in (("rate", rate), ("dt", dt)):
            try:
                self._validate_energy(value)
            except ValueError as exc:
                raise ValueError(
                    f"{name} must be finite and nonnegative."
                ) from exc

        self._validate_energy(self.energy)
        requested = float(rate) * float(dt)
        if math.isinf(requested):
            # The mathematical cost exceeds any valid energy reserve.
            requested = self.energy
        return self.spend_energy(requested)

    def apply_movement_expenditure(self, cost: float, distance: float) -> float:
        """Spend energy for actual distance travelled at cost EU/unit."""
        for name, value in (("cost", cost), ("distance", distance)):
            try:
                self._validate_energy(value)
            except ValueError as exc:
                raise ValueError(
                    f"{name} must be finite and nonnegative."
                ) from exc

        self._validate_energy(self.energy)
        requested = float(cost) * float(distance)
        if math.isinf(requested):
            requested = self.energy
        return self.spend_energy(requested)

    def affordable_movement_distance(
        self, basal_rate: float, movement_cost: float, dt: float
    ) -> float:
        """Return the movement limit after reserving basal energy, without spending."""
        for name, value in (
            ("basal_rate", basal_rate), ("movement_cost", movement_cost),
            ("dt", dt),
        ):
            try:
                self._validate_energy(value)
            except ValueError as exc:
                raise ValueError(f"{name} must be finite and nonnegative.") from exc
        self._validate_energy(self.energy)
        if movement_cost == 0:
            return math.inf
        reserved = min(self.energy, float(basal_rate) * float(dt))
        budget = self.energy - reserved
        return float(budget) / float(movement_cost)


class _GenomeProtection:
    """Protect the dataclass genome field without intercepting other writes."""

    def __get__(self, instance: Organism | None, owner=None):
        if instance is None:
            return self
        try:
            return instance.__dict__["genome"]
        except KeyError:
            raise AttributeError("genome") from None

    def __set__(self, instance: Organism, value: Genome) -> None:
        if "genome" in instance.__dict__:
            raise AttributeError("An organism's genome cannot be replaced.")
        instance.__dict__["genome"] = value

    def __delete__(self, instance: Organism) -> None:
        raise AttributeError("An organism's genome cannot be deleted.")


# Install after dataclass generates its constructor and default factory.
Organism.genome = _GenomeProtection()
