"""
entities.py — Dataclasses for game entities: Paddle, Ball, Brick.
"""
from dataclasses import dataclass, field
from typing import List


@dataclass
class Paddle:
    x: float         # left edge column (float for sub-cell precision)
    y: int           # row
    width: int       # number of columns
    speed: float     # cells per second

    @property
    def center_x(self) -> float:
        return self.x + self.width / 2.0

    @property
    def right(self) -> int:
        return self.x + self.width - 1


@dataclass
class Ball:
    x: float         # column (float for sub-cell precision)
    y: float         # row (float)
    vx: float        # velocity x (cells/sec)
    vy: float        # velocity y (cells/sec)
    stuck: bool = True   # True when waiting on paddle before launch

    @property
    def col(self) -> int:
        return int(round(self.x))

    @property
    def row(self) -> int:
        return int(round(self.y))


@dataclass
class Brick:
    col: int         # left column
    row: int         # row
    width: int       # brick width in cells
    hp: int          # hit-points (1=normal, 2=strong, 3=very strong, 0=unbreakable)
    points: int      # points awarded when destroyed (0 for unbreakable)
    unbreakable: bool = False

    @property
    def right(self) -> int:
        return self.col + self.width - 1

    def hit(self) -> bool:
        """Apply one hit. Returns True if brick is destroyed."""
        if self.unbreakable:
            return False
        self.hp -= 1
        return self.hp <= 0
