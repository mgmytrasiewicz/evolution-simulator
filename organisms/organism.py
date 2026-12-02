
"""Represent individual organisms in the simulation."""

from dataclasses import dataclass


@dataclass
class Organism:
    """Represent an individual organism in the virtual world."""

    organism_id: int
    position: tuple[float, float]
    radius: float
    speed: float = 40.0
    heading: float = 0.0
    vision_range: float = 100.0
