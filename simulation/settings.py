
"""Central configuration for the EvoWorld simulation."""

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class Settings:
    """Store the initial configuration of EvoWorld."""

    # Display settings
    window_width: int = 1200
    window_height: int = 800
    window_title: str = "EvoWorld — Artificial Evolution Simulation"
    background_color: tuple[int, int, int] = (15, 24, 32)  # Dark blue-grey background color
    target_fps: int = 60

    # Simulation timing
    updates_per_second: int = 30

    # World settings
    world_width: int = 1200
    world_height: int = 800

    # Initial ecosystem settings
    initial_population: int = 100
    initial_food_count: int = 200

    # Organism settings
    organism_radius: int = 6
    organism_color: tuple[int, int, int] = (96, 165, 250)

    # Organism behavior settings
    movement_speed: float = 40.0
    turn_rate: float = 2.0
    vision_range: float = 100.0

    # Food settings
    food_energy: float = 25.0
    food_radius: int = 3
    food_color: tuple[int, int, int] = (80, 200, 120)

    # Initial energy reserve
    initial_organism_energy: float = 100.0

    # Reproducibility
    random_seed: int = 42

    # Energy expenditure (EU/s and EU/world unit, respectively)
    basal_metabolic_rate: float = 0.5
    movement_energy_cost: float = 0.02

    # Maximum chronological lifespan in simulation seconds
    max_lifespan: float = 300.0

    def __post_init__(self) -> None:
        """Validate physical radii, behavior, and energy parameters."""

        validate_lifespan(self.max_lifespan)

        for name in ("organism_radius", "food_radius"):
            value = getattr(self, name)

            if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
                raise ValueError(f"{name} must be a positive integer.")

        for name in (
            "movement_speed",
            "turn_rate",
            "vision_range",
            "initial_organism_energy",
            "basal_metabolic_rate",
            "movement_energy_cost",
        ):
            value = getattr(self, name)

            try:
                finite = (
                    isinstance(value, (int, float))
                    and math.isfinite(value)
                )
            except OverflowError:
                finite = False

            if (
                isinstance(value, bool)
                or not isinstance(value, (int, float))
                or not finite
                or value < 0
            ):
                raise ValueError(
                    f"{name} must be finite and nonnegative."
                )

def validate_lifespan(value: float) -> None:
    """Reject nonpositive or nonfinite lifespans in seconds."""
    try:
        valid = (not isinstance(value, bool)
                 and isinstance(value, (int, float))
                 and math.isfinite(value) and value > 0)
    except OverflowError:
        valid = False
    if not valid:
        raise ValueError("max_lifespan must be finite and positive.")


# Shared default configuration
DEFAULT_SETTINGS = Settings()
