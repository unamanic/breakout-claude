"""
render.py — All curses drawing logic.  Pure-ish functions; no game-state mutation.
"""
import curses
from typing import List, Optional

from config import (
    HUD_ROWS,
    BORDER_SIDE,
    BORDER_TOP,
    COLOR_HUD,
    COLOR_WALL,
    COLOR_PADDLE,
    COLOR_BALL,
    COLOR_BRICK_HP1,
    COLOR_BRICK_HP2,
    COLOR_BRICK_HP3,
    COLOR_BRICK_UNBREAKABLE,
    COLOR_OVERLAY,
    PADDLE_CHAR,
    BALL_CHAR_UNICODE,
    BALL_CHAR_ASCII,
    BRICK_CHAR_HP1,
    BRICK_CHAR_HP2,
    BRICK_CHAR_HP3,
    BRICK_CHAR_UNBREAKABLE,
    BRICK_CHAR_ASCII_HP1,
    BRICK_CHAR_ASCII_HP2,
    BRICK_CHAR_ASCII_HP3,
    BRICK_CHAR_ASCII_UNBREAKABLE,
    MIN_COLS,
    MIN_ROWS,
)
from entities import Paddle, Ball, Brick


# ---------------------------------------------------------------------------
# Init
# ---------------------------------------------------------------------------

_has_colors = False
_unicode_ok = True


def init_colors() -> None:
    """Initialize curses color pairs.  Call once after curses.initscr()."""
    global _has_colors
    if not curses.has_colors():
        return
    curses.start_color()
    curses.use_default_colors()
    _has_colors = True

    # (pair_id, fg, bg)
    curses.init_pair(COLOR_HUD, curses.COLOR_WHITE, -1)
    curses.init_pair(COLOR_WALL, curses.COLOR_WHITE, -1)
    curses.init_pair(COLOR_PADDLE, curses.COLOR_CYAN, -1)
    curses.init_pair(COLOR_BALL, curses.COLOR_YELLOW, -1)
    curses.init_pair(COLOR_BRICK_HP1, curses.COLOR_GREEN, -1)
    curses.init_pair(COLOR_BRICK_HP2, curses.COLOR_YELLOW, -1)
    curses.init_pair(COLOR_BRICK_HP3, curses.COLOR_RED, -1)
    curses.init_pair(COLOR_BRICK_UNBREAKABLE, curses.COLOR_WHITE, -1)
    curses.init_pair(COLOR_OVERLAY, curses.COLOR_MAGENTA, -1)


def color_attr(pair_id: int, bold: bool = False) -> int:
    if _has_colors:
        attr = curses.color_pair(pair_id)
    else:
        attr = curses.A_NORMAL
    if bold:
        attr |= curses.A_BOLD
    return attr


def _safe_addstr(stdscr, row: int, col: int, text: str, attr: int = 0) -> None:
    """addstr that silently ignores out-of-bounds or size errors."""
    try:
        h, w = stdscr.getmaxyx()
        if row < 0 or row >= h or col < 0 or col >= w:
            return
        # Clip text to available width
        max_len = w - col
        if max_len <= 0:
            return
        stdscr.addstr(row, col, text[:max_len], attr)
    except curses.error:
        pass


# ---------------------------------------------------------------------------
# Resize warning
# ---------------------------------------------------------------------------

def draw_resize_message(stdscr) -> None:
    stdscr.erase()
    h, w = stdscr.getmaxyx()
    msg = f"Please resize terminal to at least {MIN_COLS}x{MIN_ROWS}"
    row = max(0, h // 2)
    col = max(0, (w - len(msg)) // 2)
    _safe_addstr(stdscr, row, col, msg, curses.A_BOLD)
    stdscr.refresh()


# ---------------------------------------------------------------------------
# HUD
# ---------------------------------------------------------------------------

def draw_hud(stdscr, score: int, lives: int, level: int, fps: float) -> None:
    h, w = stdscr.getmaxyx()
    hud = f" SCORE:{score:6d}  LIVES:{lives}  LEVEL:{level}  FPS:{fps:4.0f} "
    _safe_addstr(stdscr, 0, 0, hud.ljust(w - 1), color_attr(COLOR_HUD, bold=True))


# ---------------------------------------------------------------------------
# Walls
# ---------------------------------------------------------------------------

def draw_walls(stdscr, left_wall: int, right_wall: int, top_wall: int, bottom_wall: int) -> None:
    attr = color_attr(COLOR_WALL)
    h, w = stdscr.getmaxyx()

    # Top wall (horizontal line)
    for col in range(left_wall, right_wall + 1):
        _safe_addstr(stdscr, top_wall, col, "─", attr)

    # Left wall (vertical line)
    for row in range(top_wall, bottom_wall):
        _safe_addstr(stdscr, row, left_wall - 1, "│", attr)

    # Right wall (vertical line)
    for row in range(top_wall, bottom_wall):
        _safe_addstr(stdscr, row, right_wall + 1, "│", attr)

    # Corners
    _safe_addstr(stdscr, top_wall, left_wall - 1, "┌", attr)
    _safe_addstr(stdscr, top_wall, right_wall + 1, "┐", attr)


# ---------------------------------------------------------------------------
# Bricks
# ---------------------------------------------------------------------------

def _brick_char_and_attr(brick: Brick) -> tuple[str, int]:
    global _unicode_ok
    if brick.unbreakable:
        char = BRICK_CHAR_UNBREAKABLE if _unicode_ok else BRICK_CHAR_ASCII_UNBREAKABLE
        return char, color_attr(COLOR_BRICK_UNBREAKABLE, bold=True)
    if brick.hp >= 3:
        char = BRICK_CHAR_HP3 if _unicode_ok else BRICK_CHAR_ASCII_HP3
        return char, color_attr(COLOR_BRICK_HP3, bold=True)
    if brick.hp == 2:
        char = BRICK_CHAR_HP2 if _unicode_ok else BRICK_CHAR_ASCII_HP2
        return char, color_attr(COLOR_BRICK_HP2, bold=True)
    # hp == 1
    char = BRICK_CHAR_HP1 if _unicode_ok else BRICK_CHAR_ASCII_HP1
    return char, color_attr(COLOR_BRICK_HP1)


def draw_bricks(stdscr, bricks: List[Brick]) -> None:
    for brick in bricks:
        char, attr = _brick_char_and_attr(brick)
        row = brick.row
        for i in range(brick.width):
            _safe_addstr(stdscr, row, brick.col + i, char, attr)


# ---------------------------------------------------------------------------
# Paddle
# ---------------------------------------------------------------------------

def draw_paddle(stdscr, paddle: Paddle) -> None:
    global _unicode_ok
    char = PADDLE_CHAR if _unicode_ok else "="
    attr = color_attr(COLOR_PADDLE, bold=True)
    for i in range(paddle.width):
        _safe_addstr(stdscr, paddle.y, int(round(paddle.x)) + i, char, attr)


# ---------------------------------------------------------------------------
# Ball
# ---------------------------------------------------------------------------

def draw_ball(stdscr, ball: Ball) -> None:
    global _unicode_ok
    char = BALL_CHAR_UNICODE if _unicode_ok else BALL_CHAR_ASCII
    attr = color_attr(COLOR_BALL, bold=True)
    _safe_addstr(stdscr, ball.row, ball.col, char, attr)


# ---------------------------------------------------------------------------
# Overlay messages
# ---------------------------------------------------------------------------

def _draw_centered_box(stdscr, lines: List[str], row_offset: int = 0) -> None:
    h, w = stdscr.getmaxyx()
    attr = color_attr(COLOR_OVERLAY, bold=True)
    center_row = h // 2 + row_offset
    for i, line in enumerate(lines):
        row = center_row - len(lines) // 2 + i
        col = max(0, (w - len(line)) // 2)
        _safe_addstr(stdscr, row, col, line, attr)


def draw_start_menu(stdscr) -> None:
    _draw_centered_box(stdscr, [
        "  *** BREAKOUT ***  ",
        "",
        "  SPACE  — Start    ",
        "  Q/Esc  — Quit     ",
    ])


def draw_pause_overlay(stdscr) -> None:
    _draw_centered_box(stdscr, [
        "   *** PAUSED ***   ",
        "",
        "  P  — Resume       ",
        "  R  — Restart      ",
        "  Q  — Quit         ",
    ])


def draw_level_clear(stdscr, level: int, bonus: int) -> None:
    _draw_centered_box(stdscr, [
        f"  LEVEL {level} CLEARED!  ",
        f"  Bonus: +{bonus} pts    ",
        "",
        "  SPACE — Next Level",
        "  Q     — Quit      ",
    ])


def draw_game_over(stdscr, score: int) -> None:
    _draw_centered_box(stdscr, [
        "  *** GAME OVER ***  ",
        f"   Final Score: {score}",
        "",
        "  R — Restart       ",
        "  Q — Quit          ",
    ])


def draw_serve(stdscr) -> None:
    h, w = stdscr.getmaxyx()
    msg = "SPACE to launch"
    col = max(0, (w - len(msg)) // 2)
    attr = color_attr(COLOR_OVERLAY)
    _safe_addstr(stdscr, h - 2, col, msg, attr)


# ---------------------------------------------------------------------------
# Full frame render
# ---------------------------------------------------------------------------

def render_frame(
    stdscr,
    state: str,
    paddle: Optional[Paddle],
    ball: Optional[Ball],
    bricks: List[Brick],
    score: int,
    lives: int,
    level: int,
    fps: float,
    left_wall: int,
    right_wall: int,
    top_wall: int,
    bottom_wall: int,
    bonus: int = 0,
) -> None:
    stdscr.erase()

    draw_hud(stdscr, score, lives, level, fps)
    draw_walls(stdscr, left_wall, right_wall, top_wall, bottom_wall)
    draw_bricks(stdscr, bricks)

    if paddle is not None:
        draw_paddle(stdscr, paddle)
    if ball is not None:
        draw_ball(stdscr, ball)

    if state == "START_MENU":
        draw_start_menu(stdscr)
    elif state == "PAUSED":
        draw_pause_overlay(stdscr)
    elif state == "LEVEL_CLEAR":
        draw_level_clear(stdscr, level, bonus)
    elif state == "GAME_OVER":
        draw_game_over(stdscr, score)
    elif state == "SERVE":
        draw_serve(stdscr)

    stdscr.refresh()
