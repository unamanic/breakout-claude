"""
config.py — Constants for the Breakout game.
"""
import math

# --- Terminal / Layout ---
MIN_COLS = 80
MIN_ROWS = 24
PREFERRED_COLS = 100
PREFERRED_ROWS = 30

HUD_ROWS = 1          # rows reserved for the top HUD
BORDER_TOP = HUD_ROWS + 1  # row index of the top wall interior edge (0-based)
BORDER_SIDE = 1       # width of side walls in chars

# --- Timing ---
TARGET_FPS = 60
FIXED_DT = 1.0 / TARGET_FPS

# --- Paddle ---
PADDLE_WIDTH = 9       # must be odd
PADDLE_CHAR = "═"
PADDLE_SPEED = 50.0    # cells per second
PADDLE_ROW_OFFSET = 3  # rows above the bottom wall

# --- Ball ---
BALL_CHAR_UNICODE = "●"
BALL_CHAR_ASCII = "o"
BALL_BASE_SPEED = 18.0  # cells per second (level 1)
BALL_SPEED_INCREMENT = 0.05  # 5% faster per level
BALL_SPEED_MAX = 35.0
BALL_MIN_VY_RATIO = 0.25   # vy must be at least 25% of speed
MAX_BOUNCE_ANGLE = math.radians(60)  # max angle from vertical on paddle hit
SUBSTEP_COUNT = 4     # physics sub-steps per frame to prevent tunneling

# --- Bricks ---
BRICK_WIDTH = 6
BRICK_HEIGHT = 1
BRICK_CHAR_HP1 = "▒"
BRICK_CHAR_HP2 = "▓"
BRICK_CHAR_HP3 = "█"
BRICK_CHAR_UNBREAKABLE = "■"
BRICK_CHAR_ASCII_HP1 = "#"
BRICK_CHAR_ASCII_HP2 = "%"
BRICK_CHAR_ASCII_HP3 = "@"
BRICK_CHAR_ASCII_UNBREAKABLE = "X"

BRICK_POINTS = {1: 50, 2: 100, 3: 150}  # initial hp → points
LEVEL_CLEAR_BONUS_PER_LIFE = 500

# --- Brick rows start offset from BORDER_TOP ---
BRICK_ROW_START_OFFSET = 1   # 1 row gap after top wall

# --- Scoring ---
INITIAL_LIVES = 3

# --- Color pair IDs (defined in render.py init) ---
COLOR_HUD = 1
COLOR_WALL = 2
COLOR_PADDLE = 3
COLOR_BALL = 4
COLOR_BRICK_HP1 = 5
COLOR_BRICK_HP2 = 6
COLOR_BRICK_HP3 = 7
COLOR_BRICK_UNBREAKABLE = 8
COLOR_OVERLAY = 9
