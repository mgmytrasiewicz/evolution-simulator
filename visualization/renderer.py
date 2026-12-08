
"""Pygame rendering system for EvoWorld."""

import pygame

from environment.food import Food
import organisms
from organisms.organism import Organism
from simulation.settings import Settings
from organisms.behavior import find_nearest_food


class Renderer:
    """Handle graphical presentation of the EvoWorld application."""

    def __init__(self, settings: Settings) -> None:
        """Initialize the application window."""

        self.settings = settings
        self.screen = pygame.display.set_mode(
            (
                settings.window_width,
                settings.window_height,
            )
        )
        self.debug_enabled = False
        self.font = pygame.font.Font(None, 24)

        pygame.display.set_caption(settings.window_title)

    def render(
            self, 
            food: list[Food],
            organisms: list[Organism]
        ) -> None:
        """Draw and display one frame."""

        # Fill the screen with the background color before drawing new elements
        self.screen.fill(self.settings.background_color)

        # Draw debug overlay if enabled
        if self.debug_enabled:
            self._draw_debug(food, organisms)

        for item in food:
            x, y = item.position

            pygame.draw.circle(
                self.screen,
                self.settings.food_color,
                (int(x), int(y)),
                max(1, round(item.radius)),
            )

        for organism in organisms:
            x, y = organism.position

            pygame.draw.circle(
                self.screen,
                self.settings.organism_color,
                (int(x), int(y)),
                max(1, round(organism.radius)),
            )

        # Display debug status in the top-left corner
        status = "ON" if self.debug_enabled else "OFF"

        label = self.font.render(
            f"V - Vision debug: {status}",
            True,
            (230, 235, 240),
        )

        self.screen.blit(label, (10, 10))
        
        pygame.display.flip()
    
    def toggle_debug(self) -> None:
        """Toggle the visual overlay without changing ecosystem state."""
        self.debug_enabled = not self.debug_enabled

    def _draw_debug(
        self, food: list[Food], organisms: list[Organism]
    ) -> None:
        """Draw current perception using the shared detection rule."""
        for organism in organisms:
            center = tuple(map(int, organism.position))
            radius = round(organism.vision_range)

            if radius > 0:
                pygame.draw.circle(
                    self.screen,
                    (55, 95, 140),
                    center,
                    radius,
                    1,
                )

            target = find_nearest_food(organism, food)

            if target is not None:
                pygame.draw.line(
                    self.screen,
                    (251, 191, 36),
                    center,
                    tuple(map(int, target.position)),
                    1,
                )
