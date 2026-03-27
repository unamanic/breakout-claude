"""
levels.py — Level layouts and brick placement parsing.
"""
from typing import List
from entities import Brick
from config import BRICK_WIDTH, BRICK_HEIGHT, BRICK_POINTS, BORDER_SIDE, BORDER_TOP, BRICK_ROW_START_OFFSET


# ---------------------------------------------------------------------------
# Level data: list of strings; each char = one brick column in the grid.
# Characters: '.' empty, '1' hp=1, '2' hp=2, '3' hp=3, 'X' unbreakable
# ---------------------------------------------------------------------------

LEVEL_LAYOUTS: List[List[str]] = [
    # ---- Level 1 ----
    [
        "..111111111111..",
        "..111111111111..",
        "..222222222222..",
        "..222222222222..",
    ],
    # ---- Level 2 ----
    [
        "..333333333333..",
        "..222222222222..",
        "..222222222222..",
        "..111111111111..",
        "..111111111111..",
        "..111111111111..",
    ],
    # ---- Level 3 ----
    [
        "..X333333333X...",
        "..3333333333333.",
        "..222222222222..",
        "..222222222222..",
        "..111111111111..",
        "..111111111111..",
        "..111111111111..",
    ],
    # ---- Level 4 (bonus) ----
    [
        ".X33X33X33X33X..",
        "..333333333333..",
        "..333333333333..",
        "..222222222222..",
        "..222222222222..",
        "..222222222222..",
        "..111111111111..",
        "..111111111111..",
    ],
]


def parse_level(
    layout: List[str],
    playfield_width: int,
    top_row: int,
) -> List[Brick]:
    """
    Convert a level layout into a list of Brick objects.

    *playfield_width* is the interior width (excluding side borders).
    *top_row* is the screen row where the first brick row begins.

    Each character in the layout string maps to one brick of BRICK_WIDTH cells.
    The brick grid is centred in the playfield.
    """
    bricks: List[Brick] = []
    row_start = top_row + BRICK_ROW_START_OFFSET

    # Compute how many bricks fit and determine centering offset
    # layout strings define brick columns; BRICK_WIDTH chars per brick on screen
    for row_idx, row_str in enumerate(layout):
        screen_row = row_start + row_idx

        # Total width of all bricks in this row on screen
        num_cols = len(row_str)
        total_width = num_cols * BRICK_WIDTH
        # Centre in playfield (playfield_width = right_wall_col - left_wall_col + 1)
        left_margin = BORDER_SIDE + max(0, (playfield_width - total_width) // 2)

        for col_idx, char in enumerate(row_str):
            if char == '.':
                continue
            screen_col = left_margin + col_idx * BRICK_WIDTH

            if char == 'X':
                brick = Brick(
                    col=screen_col,
                    row=screen_row,
                    width=BRICK_WIDTH,
                    hp=999,
                    points=0,
                    unbreakable=True,
                )
            else:
                hp = int(char)
                brick = Brick(
                    col=screen_col,
                    row=screen_row,
                    width=BRICK_WIDTH,
                    hp=hp,
                    points=BRICK_POINTS[hp],
                    unbreakable=False,
                )
            bricks.append(brick)

    return bricks


def get_level_layout(level_index: int) -> List[str]:
    """Return layout strings for the given 0-based level index (wraps around)."""
    return LEVEL_LAYOUTS[level_index % len(LEVEL_LAYOUTS)]


def num_levels() -> int:
    return len(LEVEL_LAYOUTS)
