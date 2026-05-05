# settings.py — Constants and configuration for Bunny Garden Protector

from enum import Enum, auto

# ─── Display ─────────────────────────────────────────────────────────────────
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60
TILE_SIZE = 40

# ─── Game States ─────────────────────────────────────────────────────────────
class GameState(Enum):
    MENU = auto()
    PLAYING = auto()
    FAILED = auto()
    LEVEL_COMPLETE = auto()
    GAME_WIN = auto()

# ─── Bunny FSM States ───────────────────────────────────────────────────────
class BunnyState(Enum):
    IDLE = auto()
    PATROL = auto()
    CHASE = auto()
    CATCH = auto()
    RETURN = auto()

# ─── Player Settings ────────────────────────────────────────────────────────
PLAYER_SPEED = 3
PLAYER_LIVES = 3
PLAYER_SIZE = 18
PLAYER_INVINCIBILITY_TIME = 2.0  # seconds of invincibility after being caught

# ─── Colors ──────────────────────────────────────────────────────────────────
# Background & terrain
COLOR_GRASS       = (74, 124, 46)
COLOR_GRASS_ALT   = (64, 114, 38)
COLOR_BUSH        = (34, 85, 30)
COLOR_ROCK        = (130, 130, 130)
COLOR_ROCK_SHADOW = (100, 100, 100)

# Player
COLOR_PLAYER       = (50, 120, 210)
COLOR_PLAYER_HAT   = (30, 80, 170)

# Bunny
COLOR_BUNNY_BODY   = (240, 220, 220)
COLOR_BUNNY_EAR    = (255, 180, 180)
COLOR_BUNNY_EYE    = (60, 20, 20)

# Bunny state indicator colors
BUNNY_STATE_COLORS = {
    BunnyState.IDLE:   (200, 200, 200),   # Light gray
    BunnyState.PATROL: (255, 220, 80),     # Yellow
    BunnyState.CHASE:  (230, 60, 60),      # Red
    BunnyState.CATCH:  (160, 20, 20),      # Dark red
    BunnyState.RETURN: (80, 150, 230),     # Blue
}

# Carrot
COLOR_CARROT       = (255, 140, 30)
COLOR_CARROT_TOP   = (50, 160, 50)

# UI
COLOR_WHITE        = (255, 255, 255)
COLOR_BLACK        = (0, 0, 0)
COLOR_DARK_OVERLAY = (0, 0, 0, 180)
COLOR_HUD_BG       = (0, 0, 0, 140)
COLOR_HEART        = (220, 40, 60)
COLOR_TITLE         = (255, 200, 60)
COLOR_SUBTITLE      = (200, 220, 200)
COLOR_FAIL_RED      = (220, 50, 50)
COLOR_WIN_GOLD      = (255, 215, 0)
COLOR_LEVEL_BLUE    = (100, 180, 255)

# ─── Level Configurations ───────────────────────────────────────────────────
# Each level dict is consumed by the Level class.
# Positions are in pixels. Obstacles are (x, y, w, h, type) tuples.

LEVEL_CONFIGS = [
    # ── Level 1: Small map, 1 slow bunny, 5 carrots ──
    {
        "name": "Level 1",
        "player_spawn": (60, 60),
        "carrots": [
            (200, 150), (500, 100), (650, 300),
            (350, 450), (150, 400),
        ],
        "obstacles": [],
        "bunnies": [
            {
                "spawn": (600, 400),
                "speed": 1.5,
                "chase_speed": 2.2,
                "detection_radius": 120,
                "patrol_radius": 80,
            },
        ],
    },
    # ── Level 2: Faster bunny, 8 carrots ──
    {
        "name": "Level 2",
        "player_spawn": (60, 60),
        "carrots": [
            (150, 120), (350, 80), (600, 150), (720, 300),
            (600, 480), (350, 500), (100, 450), (400, 280),
        ],
        "obstacles": [],
        "bunnies": [
            {
                "spawn": (650, 350),
                "speed": 2.5,
                "chase_speed": 3.5,
                "detection_radius": 150,
                "patrol_radius": 100,
            },
        ],
    },
    # ── Level 3: 2 bunnies, obstacles, 10 carrots ──
    {
        "name": "Level 3",
        "player_spawn": (60, 60),
        "carrots": [
            (120, 130), (300, 80), (500, 120), (700, 80),
            (700, 350), (600, 500), (350, 520), (120, 480),
            (400, 300), (200, 300),
        ],
        "obstacles": [
            # (x, y, w, h, type)  type: "bush" or "rock"
            (250, 180, 60, 60, "bush"),
            (500, 250, 50, 50, "rock"),
            (350, 380, 70, 50, "bush"),
            (150, 300, 50, 60, "rock"),
            (600, 150, 60, 50, "bush"),
            (450, 460, 50, 50, "rock"),
        ],
        "bunnies": [
            {
                "spawn": (650, 200),
                "speed": 2.0,
                "chase_speed": 3.2,
                "detection_radius": 180,
                "patrol_radius": 90,
            },
            {
                "spawn": (300, 450),
                "speed": 2.0,
                "chase_speed": 3.2,
                "detection_radius": 180,
                "patrol_radius": 90,
            },
        ],
    },
]
