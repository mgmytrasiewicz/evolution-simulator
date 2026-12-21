"""Immutable inherited characteristics of an EvoWorld organism."""

from dataclasses import dataclass

from simulation.settings import (
    DEFAULT_SETTINGS,
    GENE_BOUNDS,
    Settings,
    validate_gene,
)


@dataclass(frozen=True)
class Genome:
    """Store five validated numerical genes independently of organism state."""

    speed: float = DEFAULT_SETTINGS.movement_speed
    vision_range: float = DEFAULT_SETTINGS.vision_range
    radius: float = DEFAULT_SETTINGS.organism_radius
    basal_metabolic_rate: float = DEFAULT_SETTINGS.basal_metabolic_rate
    reproduction_threshold: float = DEFAULT_SETTINGS.reproduction_threshold

    def __post_init__(self) -> None:
        """Validate every gene at construction, including modified copies."""
        for name in GENE_BOUNDS:
            validate_gene(name, getattr(self, name))

    @classmethod
    def from_settings(cls, settings: Settings = DEFAULT_SETTINGS) -> "Genome":
        """Construct a genome using the supplied simulation configuration."""
        return cls(
            speed=settings.movement_speed,
            vision_range=settings.vision_range,
            radius=settings.organism_radius,
            basal_metabolic_rate=settings.basal_metabolic_rate,
            reproduction_threshold=settings.reproduction_threshold,
        )
