# bunny.py — Bunny guard class with Finite State Machine AI

import pygame
import math
import random
import time
from settings import (
    BunnyState, BUNNY_STATE_COLORS, SCREEN_WIDTH, SCREEN_HEIGHT,
    COLOR_BUNNY_BODY, COLOR_BUNNY_EAR, COLOR_BUNNY_EYE, COLOR_WHITE,
)


class Bunny:
    """A bunny guard with FSM-driven AI behavior."""

    def __init__(self, config):
        """
        config dict keys:
            spawn: (x, y)
            speed: base movement speed
            chase_speed: speed when chasing
            detection_radius: pixels to trigger chase
            patrol_radius: how far to patrol from home
        """
        sx, sy = config["spawn"]
        self.home_x = float(sx)
        self.home_y = float(sy)
        self.x = float(sx)
        self.y = float(sy)
        self.size = 16

        self.speed = config["speed"]
        self.chase_speed = config["chase_speed"]
        self.detection_radius = config["detection_radius"]
        self.patrol_radius = config["patrol_radius"]

        # FSM state
        self.state = BunnyState.IDLE
        self.state_timer = time.time()
        self.state_duration = random.uniform(2.0, 4.0)

        # Patrol target
        self.patrol_target = None

        # Catch cooldown
        self.catch_timer = 0.0
        self.catch_duration = 0.8  # brief pause on catch

    # ── Rect for collision ───────────────────────────────────────────────
    @property
    def rect(self):
        return pygame.Rect(
            self.x - self.size, self.y - self.size,
            self.size * 2, self.size * 2,
        )

    # ── Main update ──────────────────────────────────────────────────────
    def update(self, player, obstacles):
        """Tick the FSM and move accordingly."""
        dist = self._distance_to(player.x, player.y)
        now = time.time()

        # ── State transitions ────────────────────────────────────────────
        if self.state == BunnyState.IDLE:
            if dist <= self.detection_radius:
                self._set_state(BunnyState.CHASE)
            elif now - self.state_timer >= self.state_duration:
                self._pick_patrol_target()
                self._set_state(BunnyState.PATROL)

        elif self.state == BunnyState.PATROL:
            if dist <= self.detection_radius:
                self._set_state(BunnyState.CHASE)
            elif self.patrol_target is None or self._distance_to(*self.patrol_target) < 5:
                # Reached patrol target or none set — go idle
                self._set_state(BunnyState.IDLE)
                self.state_duration = random.uniform(1.5, 3.0)

        elif self.state == BunnyState.CHASE:
            if self.rect.colliderect(player.rect):
                self._set_state(BunnyState.CATCH)
                self.catch_timer = now
            elif dist > self.detection_radius * 1.5:
                self._set_state(BunnyState.RETURN)

        elif self.state == BunnyState.CATCH:
            if now - self.catch_timer >= self.catch_duration:
                self._set_state(BunnyState.RETURN)

        elif self.state == BunnyState.RETURN:
            if self._distance_to(self.home_x, self.home_y) < 5:
                self._set_state(BunnyState.IDLE)
                self.state_duration = random.uniform(2.0, 4.0)
            # If player comes close again while returning, chase!
            if dist <= self.detection_radius * 0.8:
                self._set_state(BunnyState.CHASE)

        # ── State behaviors (movement) ───────────────────────────────────
        if self.state == BunnyState.IDLE:
            pass  # Stand still

        elif self.state == BunnyState.PATROL:
            if self.patrol_target:
                self._move_toward(*self.patrol_target, self.speed, obstacles)

        elif self.state == BunnyState.CHASE:
            self._move_toward(player.x, player.y, self.chase_speed, obstacles)

        elif self.state == BunnyState.CATCH:
            pass  # Pause briefly

        elif self.state == BunnyState.RETURN:
            self._move_toward(self.home_x, self.home_y, self.speed, obstacles)

    # ── FSM Helpers ──────────────────────────────────────────────────────
    def _set_state(self, new_state):
        self.state = new_state
        self.state_timer = time.time()

    def _pick_patrol_target(self):
        angle = random.uniform(0, 2 * math.pi)
        dist = random.uniform(30, self.patrol_radius)
        tx = self.home_x + math.cos(angle) * dist
        ty = self.home_y + math.sin(angle) * dist
        # Clamp to screen
        tx = max(self.size, min(SCREEN_WIDTH - self.size, tx))
        ty = max(self.size + 40, min(SCREEN_HEIGHT - self.size, ty))
        self.patrol_target = (tx, ty)

    # ── Movement ─────────────────────────────────────────────────────────
    def _move_toward(self, tx, ty, speed, obstacles):
        dx = tx - self.x
        dy = ty - self.y
        dist = math.hypot(dx, dy)
        if dist < 1:
            return
        dx, dy = dx / dist * speed, dy / dist * speed

        # Try X
        new_x = self.x + dx
        test_rect = pygame.Rect(
            new_x - self.size, self.y - self.size,
            self.size * 2, self.size * 2,
        )
        if not self._collides_obstacles(test_rect, obstacles):
            self.x = new_x
        else:
            # Slide along Y only
            pass

        # Try Y
        new_y = self.y + dy
        test_rect = pygame.Rect(
            self.x - self.size, new_y - self.size,
            self.size * 2, self.size * 2,
        )
        if not self._collides_obstacles(test_rect, obstacles):
            self.y = new_y

        # Clamp
        self.x = max(self.size, min(SCREEN_WIDTH - self.size, self.x))
        self.y = max(self.size + 40, min(SCREEN_HEIGHT - self.size, self.y))

    def _collides_obstacles(self, rect, obstacles):
        for obs in obstacles:
            if rect.colliderect(obs["rect"]):
                return True
        return False

    def _distance_to(self, tx, ty):
        return math.hypot(tx - self.x, ty - self.y)

    # ── Reset ────────────────────────────────────────────────────────────
    def reset(self, config):
        sx, sy = config["spawn"]
        self.home_x = float(sx)
        self.home_y = float(sy)
        self.x = float(sx)
        self.y = float(sy)
        self.speed = config["speed"]
        self.chase_speed = config["chase_speed"]
        self.detection_radius = config["detection_radius"]
        self.patrol_radius = config["patrol_radius"]
        self.state = BunnyState.IDLE
        self.state_timer = time.time()
        self.state_duration = random.uniform(2.0, 4.0)
        self.patrol_target = None

    # ── Drawing ──────────────────────────────────────────────────────────
    def draw(self, surface, font):
        cx, cy = int(self.x), int(self.y)
        s = self.size

        # Detection radius ring (subtle)
        state_color = BUNNY_STATE_COLORS[self.state]
        ring_surface = pygame.Surface((self.detection_radius * 2, self.detection_radius * 2), pygame.SRCALPHA)
        pygame.draw.circle(
            ring_surface, (*state_color, 30),
            (self.detection_radius, self.detection_radius),
            self.detection_radius,
        )
        pygame.draw.circle(
            ring_surface, (*state_color, 60),
            (self.detection_radius, self.detection_radius),
            self.detection_radius, 1,
        )
        surface.blit(ring_surface, (cx - self.detection_radius, cy - self.detection_radius))

        # Ears
        pygame.draw.ellipse(surface, COLOR_BUNNY_EAR,
                            (cx - s + 2, cy - s - 14, 10, 18))
        pygame.draw.ellipse(surface, COLOR_BUNNY_EAR,
                            (cx + s - 12, cy - s - 14, 10, 18))
        # Inner ears
        pygame.draw.ellipse(surface, (255, 210, 210),
                            (cx - s + 4, cy - s - 10, 6, 12))
        pygame.draw.ellipse(surface, (255, 210, 210),
                            (cx + s - 10, cy - s - 10, 6, 12))

        # Body
        pygame.draw.circle(surface, COLOR_BUNNY_BODY, (cx, cy), s)

        # State-colored outline
        pygame.draw.circle(surface, state_color, (cx, cy), s, 2)

        # Eyes
        pygame.draw.circle(surface, COLOR_WHITE, (cx - 5, cy - 3), 4)
        pygame.draw.circle(surface, COLOR_WHITE, (cx + 5, cy - 3), 4)
        pygame.draw.circle(surface, COLOR_BUNNY_EYE, (cx - 5, cy - 3), 2)
        pygame.draw.circle(surface, COLOR_BUNNY_EYE, (cx + 5, cy - 3), 2)

        # Nose
        pygame.draw.circle(surface, COLOR_BUNNY_EAR, (cx, cy + 3), 2)

        # Whiskers
        pygame.draw.line(surface, (180, 180, 180), (cx - 3, cy + 3), (cx - 14, cy), 1)
        pygame.draw.line(surface, (180, 180, 180), (cx - 3, cy + 3), (cx - 14, cy + 6), 1)
        pygame.draw.line(surface, (180, 180, 180), (cx + 3, cy + 3), (cx + 14, cy), 1)
        pygame.draw.line(surface, (180, 180, 180), (cx + 3, cy + 3), (cx + 14, cy + 6), 1)

        # State label above bunny
        label = font.render(self.state.name, True, state_color)
        label_rect = label.get_rect(center=(cx, cy - s - 22))
        # Small bg for readability
        bg_rect = label_rect.inflate(6, 2)
        bg_surface = pygame.Surface((bg_rect.width, bg_rect.height), pygame.SRCALPHA)
        bg_surface.fill((0, 0, 0, 120))
        surface.blit(bg_surface, bg_rect.topleft)
        surface.blit(label, label_rect)
