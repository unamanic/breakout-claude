"""
physics.py — Pure functions for collision detection and reflection.
"""
import math
from typing import Optional, Tuple, List

from config import (
    MAX_BOUNCE_ANGLE,
    BALL_MIN_VY_RATIO,
    SUBSTEP_COUNT,
    BRICK_HEIGHT,
)
from entities import Ball, Paddle, Brick


# ---------------------------------------------------------------------------
# Utility
# ---------------------------------------------------------------------------

def normalize_velocity(vx: float, vy: float, speed: float) -> Tuple[float, float]:
    """Scale (vx, vy) so that the magnitude equals *speed*."""
    mag = math.hypot(vx, vy)
    if mag == 0:
        # Default upward direction if somehow zero
        return 0.0, -speed
    return vx / mag * speed, vy / mag * speed


def enforce_min_vy(vx: float, vy: float, speed: float) -> Tuple[float, float]:
    """
    Ensure |vy| is at least BALL_MIN_VY_RATIO * speed.
    When the vertical component is too small, clamp it to min_vy while preserving
    sign, then re-derive vx to keep the speed magnitude constant.
    """
    min_vy = BALL_MIN_VY_RATIO * speed
    if abs(vy) < min_vy:
        clamped_vy = min_vy if vy > 0 else -min_vy
        # Derive vx so that hypot(vx, vy) == speed
        vx_mag = math.sqrt(max(0.0, speed ** 2 - min_vy ** 2))
        # Preserve original sign of vx if possible
        new_vx = math.copysign(vx_mag, vx) if vx != 0 else 0.0
        return new_vx, clamped_vy
    return vx, vy


# ---------------------------------------------------------------------------
# Paddle angle calculation
# ---------------------------------------------------------------------------

def paddle_bounce_velocity(
    ball_x: float,
    paddle: Paddle,
    speed: float,
) -> Tuple[float, float]:
    """
    Compute new (vx, vy) after ball hits the paddle.
    Offset in [-1, 1] maps linearly to bounce angle in [-MAX_BOUNCE_ANGLE, +MAX_BOUNCE_ANGLE]
    measured from the vertical (straight up).
    """
    half = paddle.width / 2.0
    center = paddle.x + half
    offset = (ball_x - center) / half          # range [-1, 1]
    offset = max(-1.0, min(1.0, offset))        # clamp
    angle = offset * MAX_BOUNCE_ANGLE           # radians from vertical
    vx = speed * math.sin(angle)
    vy = -abs(speed * math.cos(angle))          # always upward
    vx, vy = enforce_min_vy(vx, vy, speed)
    return vx, vy


# ---------------------------------------------------------------------------
# Wall collision
# ---------------------------------------------------------------------------

def resolve_wall_collision(
    ball: Ball,
    left_wall: int,
    right_wall: int,
    top_wall: int,
    speed: float,
) -> Ball:
    """
    Return a new Ball with wall bounces applied.
    *left_wall* and *right_wall* are the column indices of the inner wall edges.
    *top_wall* is the row index of the inner top wall edge.
    """
    vx, vy = ball.vx, ball.vy

    if ball.x <= left_wall:
        ball = Ball(float(left_wall), ball.y, abs(vx), vy, ball.stuck)
        vx = abs(vx)
    if ball.x >= right_wall:
        ball = Ball(float(right_wall), ball.y, -abs(vx), vy, ball.stuck)
        vx = -abs(vx)
    if ball.y <= top_wall:
        ball = Ball(ball.x, float(top_wall), vx, abs(vy), ball.stuck)
        vy = abs(vy)

    new_vx, new_vy = normalize_velocity(vx, vy, speed)
    new_vx, new_vy = enforce_min_vy(new_vx, new_vy, speed)
    return Ball(ball.x, ball.y, new_vx, new_vy, ball.stuck)


# ---------------------------------------------------------------------------
# Brick collision
# ---------------------------------------------------------------------------

def ball_overlaps_brick(ball_x: float, ball_y: float, brick: Brick) -> bool:
    """True when the ball cell overlaps the brick rectangle."""
    bx = int(round(ball_x))
    by = int(round(ball_y))
    return (brick.col <= bx <= brick.right and
            brick.row <= by <= brick.row + BRICK_HEIGHT - 1)


def resolve_brick_collision(
    ball: Ball,
    brick: Brick,
    speed: float,
) -> Tuple[Ball, bool]:
    """
    Determine reflection direction and return updated Ball.
    Also returns True if the reflection was primarily horizontal (vx inverted),
    False if vertical (vy inverted).

    Strategy: compare how far the ball center has penetrated in x vs y and
    reflect the smaller penetration axis.
    """
    vx, vy = ball.vx, ball.vy

    # Brick bounds
    b_left = brick.col - 0.5
    b_right = brick.right + 0.5
    b_top = brick.row - 0.5
    b_bottom = brick.row + BRICK_HEIGHT - 1 + 0.5

    # Penetration depths (positive = overlap)
    pen_x_left = ball.x - b_left
    pen_x_right = b_right - ball.x
    pen_y_top = ball.y - b_top
    pen_y_bottom = b_bottom - ball.y

    pen_x = min(pen_x_left, pen_x_right)
    pen_y = min(pen_y_top, pen_y_bottom)

    if pen_x < pen_y:
        # Side hit — invert vx
        vx = -vx
        # Push out
        if pen_x_left < pen_x_right:
            new_x = b_left - 0.5
        else:
            new_x = b_right + 0.5
        new_y = ball.y
    else:
        # Top/bottom hit — invert vy
        vy = -vy
        # Push out
        if pen_y_top < pen_y_bottom:
            new_y = b_top - 0.5
        else:
            new_y = b_bottom + 0.5
        new_x = ball.x

    new_vx, new_vy = normalize_velocity(vx, vy, speed)
    new_vx, new_vy = enforce_min_vy(new_vx, new_vy, speed)
    return Ball(new_x, new_y, new_vx, new_vy, ball.stuck), pen_x < pen_y


# ---------------------------------------------------------------------------
# Paddle collision
# ---------------------------------------------------------------------------

def check_paddle_collision(ball: Ball, paddle: Paddle, speed: float) -> Optional[Ball]:
    """
    Return updated Ball if it hits the paddle, else None.
    Trigger when ball y >= paddle.y and ball x is within paddle span.
    """
    bx = ball.x
    by = ball.y

    # Only trigger when moving downward and crossing paddle row
    if ball.vy <= 0:
        return None
    if not (paddle.x - 0.5 <= bx <= paddle.x + paddle.width - 0.5):
        return None
    if not (paddle.y - 0.5 <= by <= paddle.y + 0.5):
        return None

    vx, vy = paddle_bounce_velocity(bx, paddle, speed)
    return Ball(bx, float(paddle.y - 1), vx, vy, False)


# ---------------------------------------------------------------------------
# Full physics step (one sub-step)
# ---------------------------------------------------------------------------

def step_ball(
    ball: Ball,
    dt: float,
    paddle: Paddle,
    bricks: List[Brick],
    left_wall: int,
    right_wall: int,
    top_wall: int,
    death_row: int,
    speed: float,
) -> Tuple[Ball, List[Brick], int, bool]:
    """
    Advance the ball by *dt* seconds.
    Returns (new_ball, updated_bricks, points_scored, ball_lost).
    """
    if ball.stuck:
        return ball, bricks, 0, False

    new_x = ball.x + ball.vx * dt
    new_y = ball.y + ball.vy * dt
    ball = Ball(new_x, new_y, ball.vx, ball.vy, ball.stuck)

    # Wall collisions
    ball = resolve_wall_collision(ball, left_wall, right_wall, top_wall, speed)

    # Death check (before paddle, so paddle can still save it)
    if ball.y >= death_row:
        return ball, bricks, 0, True

    # Paddle collision
    paddle_hit = check_paddle_collision(ball, paddle, speed)
    if paddle_hit is not None:
        ball = paddle_hit

    # Brick collisions
    points = 0
    remaining = []
    for brick in bricks:
        if ball_overlaps_brick(ball.x, ball.y, brick):
            ball, _ = resolve_brick_collision(ball, brick, speed)
            destroyed = brick.hit()
            if destroyed:
                points += brick.points
            else:
                remaining.append(brick)
        else:
            remaining.append(brick)

    return ball, remaining, points, False


def full_step(
    ball: Ball,
    dt: float,
    paddle: Paddle,
    bricks: List[Brick],
    left_wall: int,
    right_wall: int,
    top_wall: int,
    death_row: int,
    speed: float,
    substeps: int = SUBSTEP_COUNT,
) -> Tuple[Ball, List[Brick], int, bool]:
    """
    Run *substeps* sub-steps of size dt/substeps.
    Returns (new_ball, updated_bricks, total_points, ball_lost).
    """
    sub_dt = dt / substeps
    total_points = 0
    current_bricks = bricks

    for _ in range(substeps):
        ball, current_bricks, pts, lost = step_ball(
            ball, sub_dt, paddle, current_bricks,
            left_wall, right_wall, top_wall, death_row, speed,
        )
        total_points += pts
        if lost:
            return ball, current_bricks, total_points, True

    return ball, current_bricks, total_points, False
