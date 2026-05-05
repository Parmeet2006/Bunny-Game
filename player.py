# player.py — Player class for Bunny Garden Protector

import pygame
import time
from settings import (
    PLAYER_SPEED, PLAYER_SIZE, PLAYER_LIVES, PLAYER_INVINCIBILITY_TIME,
    SCREEN_WIDTH, SCREEN_HEIGHT,
    COLOR_PLAYER, COLOR_PLAYER_HAT, COLOR_WHITE,
)


class Player:
    """The farmer character controlled by the player."""

    def __init__(self, x, y):
        self.spawn_x = x
        self.spawn_y = y
        self.x = float(x)
        self.y = float(y)
        self.size = PLAYER_SIZE
        self.speed = PLAYER_SPEED
        self.lives = PLAYER_LIVES
        self.score = 0  # carrots collected this level
        self.total_score = 0  # carrots collected across all levels

        # Direction for visual indicator (0=up, 1=right, 2=down, 3=left)
        self.direction = 2

        # Invincibility after being caught
        self.invincible = False
        self.invincible_start = 0.0

    # ── Rect property for collision ──────────────────────────────────────
    @property
    def rect(self):
        return pygame.Rect(
            self.x - self.size, self.y - self.size,
            self.size * 2, self.size * 2,
        )

    # ── Update ───────────────────────────────────────────────────────────
    def update(self, obstacles):
        """Handle movement input and obstacle collision."""
        keys = pygame.key.get_pressed()
        dx, dy = 0, 0

        if keys[pygame.K_UP] or keys[pygame.K_w]:
            dy = -self.speed
            self.direction = 0
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            dy = self.speed
            self.direction = 2
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            dx = -self.speed
            self.direction = 3
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            dx = self.speed
            self.direction = 1

        # Move X then check collisions
        new_x = self.x + dx
        test_rect = pygame.Rect(
            new_x - self.size, self.y - self.size,
            self.size * 2, self.size * 2,
        )
        if not self._collides_obstacles(test_rect, obstacles):
            self.x = new_x

        # Move Y then check collisions
        new_y = self.y + dy
        test_rect = pygame.Rect(
            self.x - self.size, new_y - self.size,
            self.size * 2, self.size * 2,
        )
        if not self._collides_obstacles(test_rect, obstacles):
            self.y = new_y

        # Clamp to screen
        self.x = max(self.size, min(SCREEN_WIDTH - self.size, self.x))
        self.y = max(self.size + 40, min(SCREEN_HEIGHT - self.size, self.y))

        # Invincibility timer
        if self.invincible:
            if time.time() - self.invincible_start > PLAYER_INVINCIBILITY_TIME:
                self.invincible = False

    # ── Collision helpers ────────────────────────────────────────────────
    def _collides_obstacles(self, rect, obstacles):
        for obs in obstacles:
            if rect.colliderect(obs["rect"]):
                return True
        return False

    def collect_carrots(self, carrots):
        """Check overlap with carrots; remove collected ones. Returns count."""
        collected = 0
        remaining = []
        for c in carrots:
            crect = pygame.Rect(c[0] - 10, c[1] - 10, 20, 20)
            if self.rect.colliderect(crect):
                collected += 1
            else:
                remaining.append(c)
        self.score += collected
        self.total_score += collected
        carrots.clear()
        carrots.extend(remaining)
        return collected

    def hit(self):
        """Called when bunny catches the player."""
        if self.invincible:
            return False
        self.lives -= 1
        self.invincible = True
        self.invincible_start = time.time()
        # Respawn at start
        self.x = float(self.spawn_x)
        self.y = float(self.spawn_y)
        return True

    def reset(self, x, y):
        """Reset player for a new level."""
        self.spawn_x = x
        self.spawn_y = y
        self.x = float(x)
        self.y = float(y)
        self.lives = PLAYER_LIVES
        self.score = 0
        self.invincible = False
        self.direction = 2

    # ── Drawing ──────────────────────────────────────────────────────────
    def draw(self, surface):
        # Blink when invincible
        if self.invincible and int(time.time() * 8) % 2 == 0:
            return

        cx, cy = int(self.x), int(self.y)

        # Body (circle)
        pygame.draw.circle(surface, COLOR_PLAYER, (cx, cy), self.size)

        # Hat / direction indicator
        hat_offsets = {
            0: (0, -self.size + 2),
            1: (self.size - 2, 0),
            2: (0, self.size - 2),
            3: (-self.size + 2, 0),
        }
        ox, oy = hat_offsets[self.direction]
        pygame.draw.circle(surface, COLOR_PLAYER_HAT, (cx + ox, cy + oy), 7)

        # Eyes
        eye_offsets = {
            0: [(-5, -4), (5, -4)],
            1: [(4, -5), (4, 5)],
            2: [(-5, 4), (5, 4)],
            3: [(-4, -5), (-4, 5)],
        }
        for ex, ey in eye_offsets[self.direction]:
            pygame.draw.circle(surface, COLOR_WHITE, (cx + ex, cy + ey), 3)
            pygame.draw.circle(surface, (30, 30, 30), (cx + ex, cy + ey), 1)
