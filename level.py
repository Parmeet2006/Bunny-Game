# level.py — Level class for Bunny Garden Protector

import pygame
from settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT, TILE_SIZE, LEVEL_CONFIGS,
    COLOR_GRASS, COLOR_GRASS_ALT, COLOR_BUSH, COLOR_ROCK, COLOR_ROCK_SHADOW,
    COLOR_CARROT, COLOR_CARROT_TOP,
)


class Level:
    """Manages map layout, carrots, and obstacles for a single level."""

    def __init__(self, level_index):
        self.index = level_index
        self.config = LEVEL_CONFIGS[level_index]
        self.name = self.config["name"]
        self.carrots = list(self.config["carrots"])  # mutable copy
        self.total_carrots = len(self.carrots)

        # Build obstacle rects
        self.obstacles = []
        for obs in self.config["obstacles"]:
            x, y, w, h, obs_type = obs
            self.obstacles.append({
                "rect": pygame.Rect(x, y, w, h),
                "type": obs_type,
            })

        # Pre-render grass tiles
        self._grass_surface = self._render_grass()

    # ── Grass background ─────────────────────────────────────────────────
    def _render_grass(self):
        surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        for row in range(0, SCREEN_HEIGHT, TILE_SIZE):
            for col in range(0, SCREEN_WIDTH, TILE_SIZE):
                color = COLOR_GRASS if (row // TILE_SIZE + col // TILE_SIZE) % 2 == 0 else COLOR_GRASS_ALT
                pygame.draw.rect(surface, color, (col, row, TILE_SIZE, TILE_SIZE))
        return surface

    # ── Reset (for restarting a level) ───────────────────────────────────
    def reset(self):
        self.carrots = list(self.config["carrots"])
        self.total_carrots = len(self.carrots)

    # ── Drawing ──────────────────────────────────────────────────────────
    def draw(self, surface):
        # Grass
        surface.blit(self._grass_surface, (0, 0))

        # Obstacles
        for obs in self.obstacles:
            r = obs["rect"]
            if obs["type"] == "bush":
                self._draw_bush(surface, r)
            else:
                self._draw_rock(surface, r)

        # Carrots
        for cx, cy in self.carrots:
            self._draw_carrot(surface, cx, cy)

    def _draw_bush(self, surface, rect):
        """Draw a bush as overlapping green circles."""
        cx = rect.centerx
        cy = rect.centery
        rw = rect.width // 2
        rh = rect.height // 2
        # Shadow
        pygame.draw.ellipse(surface, (20, 60, 20), rect.inflate(4, 4))
        # Main bush
        pygame.draw.ellipse(surface, COLOR_BUSH, rect)
        # Highlights
        pygame.draw.ellipse(surface, (45, 100, 40),
                            (cx - rw // 2, cy - rh // 2, rw, rh))

    def _draw_rock(self, surface, rect):
        """Draw a rock as a rounded gray shape."""
        # Shadow
        shadow = rect.move(3, 3)
        pygame.draw.ellipse(surface, COLOR_ROCK_SHADOW, shadow)
        # Main rock
        pygame.draw.ellipse(surface, COLOR_ROCK, rect)
        # Highlight
        highlight = pygame.Rect(
            rect.x + rect.width * 0.25, rect.y + rect.height * 0.2,
            rect.width * 0.3, rect.height * 0.25,
        )
        pygame.draw.ellipse(surface, (160, 160, 160), highlight)

    def _draw_carrot(self, surface, cx, cy):
        """Draw a carrot icon at (cx, cy)."""
        # Carrot body (triangle-ish)
        points = [
            (cx, cy + 12),
            (cx - 6, cy - 4),
            (cx + 6, cy - 4),
        ]
        pygame.draw.polygon(surface, COLOR_CARROT, points)
        # Carrot top (leaves)
        pygame.draw.line(surface, COLOR_CARROT_TOP, (cx, cy - 4), (cx - 4, cy - 12), 2)
        pygame.draw.line(surface, COLOR_CARROT_TOP, (cx, cy - 4), (cx, cy - 14), 2)
        pygame.draw.line(surface, COLOR_CARROT_TOP, (cx, cy - 4), (cx + 4, cy - 12), 2)
        # Small shine
        pygame.draw.line(surface, (255, 180, 80), (cx - 2, cy), (cx - 2, cy + 4), 1)
