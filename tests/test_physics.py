"""
tests/test_physics.py — Unit tests for pure physics functions.
"""
import math
import sys
import os
import unittest

# Ensure project root is on the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from entities import Ball, Paddle, Brick
from physics import (
    normalize_velocity,
    enforce_min_vy,
    paddle_bounce_velocity,
    resolve_wall_collision,
    ball_overlaps_brick,
    resolve_brick_collision,
)
from config import MAX_BOUNCE_ANGLE, BALL_MIN_VY_RATIO


class TestNormalizeVelocity(unittest.TestCase):
    def test_preserves_magnitude(self):
        vx, vy = normalize_velocity(3.0, 4.0, 10.0)
        self.assertAlmostEqual(math.hypot(vx, vy), 10.0, places=6)

    def test_direction_preserved(self):
        vx, vy = normalize_velocity(1.0, 0.0, 5.0)
        self.assertAlmostEqual(vx, 5.0, places=6)
        self.assertAlmostEqual(vy, 0.0, places=6)

    def test_zero_vector_returns_upward(self):
        vx, vy = normalize_velocity(0.0, 0.0, 10.0)
        self.assertAlmostEqual(math.hypot(vx, vy), 10.0, places=6)
        self.assertLess(vy, 0)  # upward

    def test_negative_components(self):
        vx, vy = normalize_velocity(-3.0, -4.0, 5.0)
        self.assertAlmostEqual(math.hypot(vx, vy), 5.0, places=6)
        self.assertLess(vx, 0)
        self.assertLess(vy, 0)


class TestEnforceMinVy(unittest.TestCase):
    def test_vy_too_small_gets_bumped(self):
        speed = 10.0
        vx, vy = enforce_min_vy(9.99, 0.001, speed)
        self.assertGreaterEqual(abs(vy), BALL_MIN_VY_RATIO * speed - 1e-9)

    def test_sufficient_vy_unchanged_magnitude(self):
        speed = 10.0
        vx, vy = enforce_min_vy(0.0, -speed, speed)
        self.assertAlmostEqual(math.hypot(vx, vy), speed, places=6)
        self.assertAlmostEqual(abs(vy), speed, places=6)

    def test_sign_of_vy_preserved_negative(self):
        speed = 10.0
        vx, vy = enforce_min_vy(9.99, -0.001, speed)
        self.assertLess(vy, 0)  # still upward

    def test_sign_of_vy_preserved_positive(self):
        speed = 10.0
        vx, vy = enforce_min_vy(9.99, 0.001, speed)
        self.assertGreater(vy, 0)  # still downward


class TestPaddleBounceVelocity(unittest.TestCase):
    def _make_paddle(self) -> Paddle:
        return Paddle(x=10, y=20, width=9, speed=28.0)

    def test_center_hit_goes_straight_up(self):
        paddle = self._make_paddle()
        center = paddle.x + paddle.width / 2  # 14.5
        vx, vy = paddle_bounce_velocity(center, paddle, 10.0)
        self.assertAlmostEqual(vx, 0.0, places=5)
        self.assertLess(vy, 0)  # upward

    def test_right_edge_deflects_right(self):
        paddle = self._make_paddle()
        right_edge = paddle.x + paddle.width - 0.5
        vx, vy = paddle_bounce_velocity(right_edge, paddle, 10.0)
        self.assertGreater(vx, 0)

    def test_left_edge_deflects_left(self):
        paddle = self._make_paddle()
        left_edge = paddle.x + 0.5
        vx, vy = paddle_bounce_velocity(left_edge, paddle, 10.0)
        self.assertLess(vx, 0)

    def test_speed_preserved(self):
        paddle = self._make_paddle()
        vx, vy = paddle_bounce_velocity(paddle.x + 2.0, paddle, 15.0)
        self.assertAlmostEqual(math.hypot(vx, vy), 15.0, places=5)

    def test_vy_always_upward(self):
        paddle = self._make_paddle()
        for offset_frac in [-1.0, -0.5, 0.0, 0.5, 1.0]:
            x = paddle.x + paddle.width / 2 + offset_frac * paddle.width / 2
            vx, vy = paddle_bounce_velocity(x, paddle, 10.0)
            self.assertLess(vy, 0, f"vy should be upward for offset {offset_frac}")

    def test_max_angle_at_edge(self):
        paddle = self._make_paddle()
        # Hit exactly at right edge (offset=1)
        right_x = paddle.x + paddle.width - 1e-9
        vx, vy = paddle_bounce_velocity(right_x, paddle, 10.0)
        # Angle from vertical should be close to MAX_BOUNCE_ANGLE
        angle = abs(math.atan2(vx, -vy))  # angle from vertical (upward)
        self.assertLessEqual(angle, MAX_BOUNCE_ANGLE + 1e-5)


class TestWallCollision(unittest.TestCase):
    def test_left_wall_bounce(self):
        ball = Ball(x=0.0, y=10.0, vx=-5.0, vy=-5.0, stuck=False)
        result = resolve_wall_collision(ball, left_wall=1, right_wall=78, top_wall=3, speed=10.0)
        self.assertGreater(result.vx, 0)  # bounced right

    def test_right_wall_bounce(self):
        ball = Ball(x=79.0, y=10.0, vx=5.0, vy=-5.0, stuck=False)
        result = resolve_wall_collision(ball, left_wall=1, right_wall=78, top_wall=3, speed=10.0)
        self.assertLess(result.vx, 0)  # bounced left

    def test_top_wall_bounce(self):
        ball = Ball(x=20.0, y=2.0, vx=3.0, vy=-8.0, stuck=False)
        result = resolve_wall_collision(ball, left_wall=1, right_wall=78, top_wall=3, speed=10.0)
        self.assertGreater(result.vy, 0)  # bounced downward

    def test_speed_preserved_after_wall_bounce(self):
        ball = Ball(x=0.0, y=10.0, vx=-5.0, vy=-5.0, stuck=False)
        result = resolve_wall_collision(ball, left_wall=1, right_wall=78, top_wall=3, speed=10.0)
        self.assertAlmostEqual(math.hypot(result.vx, result.vy), 10.0, places=5)


class TestBrickOverlap(unittest.TestCase):
    def _make_brick(self) -> Brick:
        return Brick(col=10, row=5, width=6, hp=1, points=50)

    def test_center_overlap(self):
        brick = self._make_brick()
        self.assertTrue(ball_overlaps_brick(13.0, 5.0, brick))

    def test_no_overlap_left(self):
        brick = self._make_brick()
        self.assertFalse(ball_overlaps_brick(8.0, 5.0, brick))

    def test_no_overlap_right(self):
        brick = self._make_brick()
        self.assertFalse(ball_overlaps_brick(17.0, 5.0, brick))

    def test_no_overlap_above(self):
        brick = self._make_brick()
        self.assertFalse(ball_overlaps_brick(12.0, 3.0, brick))

    def test_overlap_at_left_edge(self):
        brick = self._make_brick()
        self.assertTrue(ball_overlaps_brick(10.0, 5.0, brick))

    def test_overlap_at_right_edge(self):
        brick = self._make_brick()
        self.assertTrue(ball_overlaps_brick(15.0, 5.0, brick))


class TestBrickCollision(unittest.TestCase):
    def _make_brick(self) -> Brick:
        return Brick(col=10, row=5, width=6, hp=2, points=100)

    def test_speed_preserved(self):
        brick = self._make_brick()
        ball = Ball(x=12.0, y=5.0, vx=3.0, vy=8.0, stuck=False)
        new_ball, _ = resolve_brick_collision(ball, brick, 10.0)
        self.assertAlmostEqual(math.hypot(new_ball.vx, new_ball.vy), 10.0, places=4)

    def test_vy_inverted_on_top_hit(self):
        brick = self._make_brick()
        # Ball approaching from above, already barely overlapping top edge
        ball = Ball(x=12.0, y=4.6, vx=0.0, vy=5.0, stuck=False)
        new_ball, _ = resolve_brick_collision(ball, brick, 10.0)
        # After top hit vy should be inverted (now upward)
        self.assertLess(new_ball.vy, 0)

    def test_brick_hp_decremented(self):
        brick = self._make_brick()  # hp=2
        ball = Ball(x=12.0, y=5.0, vx=0.0, vy=5.0, stuck=False)
        resolve_brick_collision(ball, brick, 10.0)
        brick.hit()
        self.assertEqual(brick.hp, 1)

    def test_unbreakable_brick_not_destroyed(self):
        brick = Brick(col=10, row=5, width=6, hp=999, points=0, unbreakable=True)
        destroyed = brick.hit()
        self.assertFalse(destroyed)


class TestLevelParsing(unittest.TestCase):
    def test_basic_parse(self):
        from levels import parse_level
        layout = ["111", "222"]
        bricks = parse_level(layout, playfield_width=78, top_row=3)
        self.assertTrue(len(bricks) > 0)

    def test_empty_cells_skipped(self):
        from levels import parse_level
        layout = [".1."]
        bricks = parse_level(layout, playfield_width=78, top_row=3)
        # Only 1 brick (the middle '1')
        self.assertEqual(len(bricks), 1)
        self.assertEqual(bricks[0].hp, 1)

    def test_hp_values(self):
        from levels import parse_level
        layout = ["123"]
        bricks = parse_level(layout, playfield_width=78, top_row=3)
        hps = sorted(b.hp for b in bricks)
        self.assertEqual(hps, [1, 2, 3])

    def test_unbreakable(self):
        from levels import parse_level
        layout = ["X"]
        bricks = parse_level(layout, playfield_width=78, top_row=3)
        self.assertEqual(len(bricks), 1)
        self.assertTrue(bricks[0].unbreakable)

    def test_points_mapping(self):
        from levels import parse_level
        from config import BRICK_POINTS
        layout = ["1", "2", "3"]
        bricks = parse_level(layout, playfield_width=78, top_row=3)
        for brick in bricks:
            if not brick.unbreakable:
                expected = BRICK_POINTS[brick.hp]
                self.assertEqual(brick.points, expected)


if __name__ == "__main__":
    unittest.main()
