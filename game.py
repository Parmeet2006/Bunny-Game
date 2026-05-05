# game.py — Main game class with state machine for Bunny Garden Protector

import pygame
import sys
import math
import time
from settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FPS, LEVEL_CONFIGS, GameState,
    COLOR_WHITE, COLOR_BLACK, COLOR_TITLE, COLOR_SUBTITLE,
    COLOR_FAIL_RED, COLOR_WIN_GOLD, COLOR_LEVEL_BLUE,
    COLOR_HEART, COLOR_CARROT, COLOR_HUD_BG,
    COLOR_GRASS, COLOR_GRASS_ALT,
)
from player import Player
from bunny import Bunny
from level import Level


class Game:
    """Top-level game class managing the main loop and game states."""

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("🥕 Bunny Garden Protector 🐰")
        self.clock = pygame.time.Clock()

        # Fonts
        self.font_large = pygame.font.SysFont("Arial", 52, bold=True)
        self.font_medium = pygame.font.SysFont("Arial", 30)
        self.font_small = pygame.font.SysFont("Arial", 18)
        self.font_hud = pygame.font.SysFont("Arial", 20, bold=True)
        self.font_bunny = pygame.font.SysFont("Arial", 12, bold=True)

        # Game state
        self.state = GameState.MENU
        self.current_level_index = 0
        self.level = None
        self.player = None
        self.bunnies = []

        # Transition timers
        self.level_complete_time = 0.0
        self.level_complete_delay = 2.5  # seconds before auto-advance

        # Menu animation timer
        self.menu_timer = 0.0

        self.running = True

    # ════════════════════════════════════════════════════════════════════
    #  MAIN LOOP
    # ════════════════════════════════════════════════════════════════════
    def run(self):
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0
            self.menu_timer += dt
            self._handle_events()

            if self.state == GameState.MENU:
                self._draw_menu()
            elif self.state == GameState.PLAYING:
                self._update_playing()
                self._draw_playing()
            elif self.state == GameState.FAILED:
                self._draw_playing()  # keep game visible behind overlay
                self._draw_failed_overlay()
            elif self.state == GameState.LEVEL_COMPLETE:
                self._draw_playing()
                self._draw_level_complete_overlay()
                # Auto-advance after delay
                if time.time() - self.level_complete_time >= self.level_complete_delay:
                    self._advance_level()
            elif self.state == GameState.GAME_WIN:
                self._draw_win_screen()

            pygame.display.flip()

        pygame.quit()
        sys.exit()

    # ════════════════════════════════════════════════════════════════════
    #  EVENTS
    # ════════════════════════════════════════════════════════════════════
    def _handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            elif event.type == pygame.KEYDOWN:
                if self.state == GameState.MENU:
                    if event.key == pygame.K_RETURN:
                        self._start_game()
                    elif event.key == pygame.K_q:
                        self.running = False

                elif self.state == GameState.FAILED:
                    if event.key == pygame.K_r:
                        self._restart_level()
                    elif event.key == pygame.K_m:
                        self.state = GameState.MENU

                elif self.state == GameState.LEVEL_COMPLETE:
                    # Press any key to skip auto-advance
                    self._advance_level()

                elif self.state == GameState.GAME_WIN:
                    if event.key == pygame.K_RETURN or event.key == pygame.K_m:
                        self.state = GameState.MENU

    # ════════════════════════════════════════════════════════════════════
    #  GAME STATE MANAGEMENT
    # ════════════════════════════════════════════════════════════════════
    def _start_game(self):
        self.current_level_index = 0
        self._load_level(0)
        self.state = GameState.PLAYING

    def _load_level(self, index):
        self.current_level_index = index
        config = LEVEL_CONFIGS[index]
        self.level = Level(index)

        if self.player is None:
            self.player = Player(*config["player_spawn"])
        else:
            self.player.reset(*config["player_spawn"])

        self.bunnies = [Bunny(b) for b in config["bunnies"]]

    def _restart_level(self):
        self._load_level(self.current_level_index)
        self.state = GameState.PLAYING

    def _advance_level(self):
        next_idx = self.current_level_index + 1
        if next_idx >= len(LEVEL_CONFIGS):
            self.state = GameState.GAME_WIN
        else:
            self._load_level(next_idx)
            self.state = GameState.PLAYING

    # ════════════════════════════════════════════════════════════════════
    #  PLAYING UPDATE
    # ════════════════════════════════════════════════════════════════════
    def _update_playing(self):
        # Player movement
        self.player.update(self.level.obstacles)

        # Carrot collection
        self.player.collect_carrots(self.level.carrots)

        # Bunny AI
        for bunny in self.bunnies:
            bunny.update(self.player, self.level.obstacles)
            # Check catch
            if bunny.rect.colliderect(self.player.rect):
                hit = self.player.hit()
                if hit and self.player.lives <= 0:
                    self.state = GameState.FAILED
                    return

        # Win condition
        if len(self.level.carrots) == 0:
            self.state = GameState.LEVEL_COMPLETE
            self.level_complete_time = time.time()

    # ════════════════════════════════════════════════════════════════════
    #  DRAWING — MENU
    # ════════════════════════════════════════════════════════════════════
    def _draw_menu(self):
        self.screen.fill((20, 30, 20))

        # Animated grass background
        for row in range(0, SCREEN_HEIGHT, 40):
            for col in range(0, SCREEN_WIDTH, 40):
                shift = math.sin((row + col) * 0.01 + self.menu_timer * 0.5) * 8
                color = (
                    max(0, min(255, int(30 + shift))),
                    max(0, min(255, int(50 + abs(shift) * 2))),
                    max(0, min(255, int(25 + shift))),
                )
                pygame.draw.rect(self.screen, color, (col, row, 40, 40))

        # Title shadow
        title = self.font_large.render("Bunny Garden Protector", True, (40, 30, 10))
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2 + 2, 172))
        self.screen.blit(title, title_rect)

        # Title
        title = self.font_large.render("Bunny Garden Protector", True, COLOR_TITLE)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 170))
        self.screen.blit(title, title_rect)

        # Decorative icons
        # Carrot icon
        self._draw_menu_carrot(SCREEN_WIDTH // 2 - 200, 160)
        self._draw_menu_carrot(SCREEN_WIDTH // 2 + 190, 160)

        # Bunny icon
        self._draw_menu_bunny(SCREEN_WIDTH // 2, 280)

        # Subtitle
        pulse = abs(math.sin(self.menu_timer * 2)) * 255
        start_color = (int(pulse), 255, int(pulse * 0.5))
        start_text = self.font_medium.render("Press ENTER to Start", True, start_color)
        start_rect = start_text.get_rect(center=(SCREEN_WIDTH // 2, 400))
        self.screen.blit(start_text, start_rect)

        quit_text = self.font_small.render("Press Q to Quit", True, COLOR_SUBTITLE)
        quit_rect = quit_text.get_rect(center=(SCREEN_WIDTH // 2, 450))
        self.screen.blit(quit_text, quit_rect)

        # Credits
        credit = self.font_small.render("A Finite State Machine AI Demo", True, (100, 130, 100))
        credit_rect = credit.get_rect(center=(SCREEN_WIDTH // 2, 550))
        self.screen.blit(credit, credit_rect)

    def _draw_menu_carrot(self, x, y):
        points = [(x, y + 18), (x - 8, y - 6), (x + 8, y - 6)]
        pygame.draw.polygon(self.screen, COLOR_CARROT, points)
        pygame.draw.line(self.screen, (50, 160, 50), (x, y - 6), (x - 5, y - 18), 2)
        pygame.draw.line(self.screen, (50, 160, 50), (x, y - 6), (x, y - 20), 2)
        pygame.draw.line(self.screen, (50, 160, 50), (x, y - 6), (x + 5, y - 18), 2)

    def _draw_menu_bunny(self, x, y):
        # Body
        pygame.draw.circle(self.screen, (240, 220, 220), (x, y), 30)
        # Ears
        pygame.draw.ellipse(self.screen, (255, 180, 180), (x - 20, y - 55, 15, 30))
        pygame.draw.ellipse(self.screen, (255, 180, 180), (x + 5, y - 55, 15, 30))
        # Eyes
        pygame.draw.circle(self.screen, COLOR_WHITE, (x - 8, y - 5), 6)
        pygame.draw.circle(self.screen, COLOR_WHITE, (x + 8, y - 5), 6)
        pygame.draw.circle(self.screen, (60, 20, 20), (x - 8, y - 5), 3)
        pygame.draw.circle(self.screen, (60, 20, 20), (x + 8, y - 5), 3)
        # Nose
        pygame.draw.circle(self.screen, (255, 150, 150), (x, y + 5), 4)

    # ════════════════════════════════════════════════════════════════════
    #  DRAWING — PLAYING (HUD + LEVEL + ENTITIES)
    # ════════════════════════════════════════════════════════════════════
    def _draw_playing(self):
        # Level draws grass + obstacles + carrots
        self.level.draw(self.screen)

        # Bunnies
        for bunny in self.bunnies:
            bunny.draw(self.screen, self.font_bunny)

        # Player
        self.player.draw(self.screen)

        # HUD
        self._draw_hud()

    def _draw_hud(self):
        # HUD background strip
        hud_surface = pygame.Surface((SCREEN_WIDTH, 36), pygame.SRCALPHA)
        hud_surface.fill((0, 0, 0, 160))
        self.screen.blit(hud_surface, (0, 0))

        # Level name — center
        level_text = self.font_hud.render(self.level.name, True, COLOR_LEVEL_BLUE)
        level_rect = level_text.get_rect(center=(SCREEN_WIDTH // 2, 18))
        self.screen.blit(level_text, level_rect)

        # Score — left
        collected = self.level.total_carrots - len(self.level.carrots)
        score_str = f"Carrots: {collected} / {self.level.total_carrots}"
        score_text = self.font_hud.render(score_str, True, COLOR_CARROT)
        self.screen.blit(score_text, (12, 8))

        # Lives — right (hearts)
        lives_x = SCREEN_WIDTH - 20
        for i in range(self.player.lives):
            hx = lives_x - i * 28
            self._draw_heart(hx, 18, 10)

    def _draw_heart(self, cx, cy, size):
        """Draw a small heart shape."""
        s = size
        # Two circles + triangle
        pygame.draw.circle(self.screen, COLOR_HEART, (cx - s // 2, cy - s // 3), s // 2 + 1)
        pygame.draw.circle(self.screen, COLOR_HEART, (cx + s // 2, cy - s // 3), s // 2 + 1)
        points = [
            (cx - s, cy - s // 6),
            (cx + s, cy - s // 6),
            (cx, cy + s),
        ]
        pygame.draw.polygon(self.screen, COLOR_HEART, points)

    # ════════════════════════════════════════════════════════════════════
    #  DRAWING — FAILED OVERLAY
    # ════════════════════════════════════════════════════════════════════
    def _draw_failed_overlay(self):
        # Dark overlay
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))

        # Panel background
        panel = pygame.Rect(SCREEN_WIDTH // 2 - 220, SCREEN_HEIGHT // 2 - 120, 440, 240)
        panel_surface = pygame.Surface((panel.width, panel.height), pygame.SRCALPHA)
        panel_surface.fill((30, 10, 10, 220))
        pygame.draw.rect(panel_surface, COLOR_FAIL_RED, (0, 0, panel.width, panel.height), 3, border_radius=12)
        self.screen.blit(panel_surface, panel.topleft)

        # Title
        fail_text = self.font_large.render("Mission Failed!", True, COLOR_FAIL_RED)
        fail_rect = fail_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 60))
        self.screen.blit(fail_text, fail_rect)

        # Divider
        pygame.draw.line(self.screen, (120, 40, 40),
                         (panel.left + 30, SCREEN_HEIGHT // 2 - 15),
                         (panel.right - 30, SCREEN_HEIGHT // 2 - 15), 1)

        # Options
        r_text = self.font_medium.render("R  —  Restart Level", True, COLOR_WHITE)
        r_rect = r_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 25))
        self.screen.blit(r_text, r_rect)

        m_text = self.font_medium.render("M  —  Main Menu", True, COLOR_SUBTITLE)
        m_rect = m_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 70))
        self.screen.blit(m_text, m_rect)

    # ════════════════════════════════════════════════════════════════════
    #  DRAWING — LEVEL COMPLETE OVERLAY
    # ════════════════════════════════════════════════════════════════════
    def _draw_level_complete_overlay(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 140))
        self.screen.blit(overlay, (0, 0))

        # Panel
        panel = pygame.Rect(SCREEN_WIDTH // 2 - 200, SCREEN_HEIGHT // 2 - 80, 400, 160)
        panel_surface = pygame.Surface((panel.width, panel.height), pygame.SRCALPHA)
        panel_surface.fill((10, 30, 10, 220))
        pygame.draw.rect(panel_surface, COLOR_WIN_GOLD, (0, 0, panel.width, panel.height), 3, border_radius=12)
        self.screen.blit(panel_surface, panel.topleft)

        text = self.font_large.render("Level Complete!", True, COLOR_WIN_GOLD)
        text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 20))
        self.screen.blit(text, text_rect)

        sub = self.font_small.render("Press any key to continue...", True, COLOR_SUBTITLE)
        sub_rect = sub.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 35))
        self.screen.blit(sub, sub_rect)

    # ════════════════════════════════════════════════════════════════════
    #  DRAWING — WIN SCREEN
    # ════════════════════════════════════════════════════════════════════
    def _draw_win_screen(self):
        self.screen.fill((10, 20, 10))

        # Animated background stars
        for i in range(40):
            sx = (i * 137 + int(self.menu_timer * 30)) % SCREEN_WIDTH
            sy = (i * 89 + int(self.menu_timer * 15)) % SCREEN_HEIGHT
            brightness = int(150 + abs(math.sin(self.menu_timer + i)) * 105)
            pygame.draw.circle(self.screen, (brightness, brightness, 50), (sx, sy), 2)

        # Trophy
        self._draw_trophy(SCREEN_WIDTH // 2, 200)

        title = self.font_large.render("YOU WIN!", True, COLOR_WIN_GOLD)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 330))
        self.screen.blit(title, title_rect)

        sub = self.font_medium.render("All gardens are safe!", True, COLOR_SUBTITLE)
        sub_rect = sub.get_rect(center=(SCREEN_WIDTH // 2, 390))
        self.screen.blit(sub, sub_rect)

        pulse = abs(math.sin(self.menu_timer * 2)) * 200 + 55
        cont = self.font_small.render("Press ENTER to return to menu", True,
                                      (int(pulse), int(pulse), int(pulse)))
        cont_rect = cont.get_rect(center=(SCREEN_WIDTH // 2, 480))
        self.screen.blit(cont, cont_rect)

    def _draw_trophy(self, cx, cy):
        """Draw a simple trophy shape."""
        # Cup
        pygame.draw.rect(self.screen, COLOR_WIN_GOLD, (cx - 30, cy - 40, 60, 50), border_radius=5)
        # Handles
        pygame.draw.arc(self.screen, COLOR_WIN_GOLD,
                        (cx - 45, cy - 35, 30, 30), -1.57, 1.57, 3)
        pygame.draw.arc(self.screen, COLOR_WIN_GOLD,
                        (cx + 15, cy - 35, 30, 30), 1.57, 4.71, 3)
        # Stem
        pygame.draw.rect(self.screen, COLOR_WIN_GOLD, (cx - 8, cy + 10, 16, 20))
        # Base
        pygame.draw.rect(self.screen, COLOR_WIN_GOLD, (cx - 25, cy + 30, 50, 10), border_radius=3)
        # Star on cup
        self._draw_star(cx, cy - 18, 10, (255, 250, 200))

    def _draw_star(self, cx, cy, size, color):
        """Draw a 5-pointed star."""
        import math as m
        points = []
        for i in range(10):
            angle = m.pi / 2 + i * m.pi / 5
            r = size if i % 2 == 0 else size * 0.4
            points.append((cx + m.cos(angle) * r, cy - m.sin(angle) * r))
        pygame.draw.polygon(self.screen, color, points)
