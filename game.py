"""
game.py — Game class, state machine, and main update loop.
"""
import curses
import time
from enum import Enum, auto
from typing import List, Optional

from config import (
    HUD_ROWS,
    BORDER_SIDE,
    BORDER_TOP,
    FIXED_DT,
    PADDLE_WIDTH,
    PADDLE_SPEED,
    PADDLE_ROW_OFFSET,
    BALL_BASE_SPEED,
    BALL_SPEED_INCREMENT,
    BALL_SPEED_MAX,
    INITIAL_LIVES,
    LEVEL_CLEAR_BONUS_PER_LIFE,
    MIN_COLS,
    MIN_ROWS,
    SUBSTEP_COUNT,
)
from entities import Paddle, Ball, Brick
from levels import get_level_layout, parse_level, num_levels
from physics import full_step, normalize_velocity
import render


class GameState(Enum):
    START_MENU = auto()
    SERVE = auto()
    PLAYING = auto()
    PAUSED = auto()
    LEVEL_CLEAR = auto()
    GAME_OVER = auto()
    QUIT = auto()


class Game:
    def __init__(self, stdscr):
        self.stdscr = stdscr
        self.state = GameState.START_MENU

        # Terminal dimensions (updated each frame)
        self.rows = 0
        self.cols = 0

        # Playfield bounds (columns/rows of the interior, excluding wall chars)
        self.left_wall = 0
        self.right_wall = 0
        self.top_wall = 0
        self.bottom_wall = 0
        self.death_row = 0

        # Game data
        self.score = 0
        self.lives = INITIAL_LIVES
        self.level_index = 0
        self.bricks: List[Brick] = []
        self.paddle: Optional[Paddle] = None
        self.ball: Optional[Ball] = None
        self.ball_speed = BALL_BASE_SPEED
        self.level_clear_bonus = 0

        # FPS tracking
        self._fps = 0.0
        self._frame_count = 0
        self._fps_timer = 0.0

        # Previous state for pause toggle
        self._pre_pause_state = GameState.PLAYING

    # -----------------------------------------------------------------------
    # Setup helpers
    # -----------------------------------------------------------------------

    def _update_dimensions(self) -> bool:
        """Refresh terminal size. Returns True if playable."""
        self.rows, self.cols = self.stdscr.getmaxyx()
        return self.rows >= MIN_ROWS and self.cols >= MIN_COLS

    def _compute_playfield(self) -> None:
        # Interior playfield = columns from BORDER_SIDE to cols-BORDER_SIDE-1
        self.left_wall = BORDER_SIDE          # first playable column
        self.right_wall = self.cols - BORDER_SIDE - 2  # last playable column
        self.top_wall = BORDER_TOP            # first playable row (below HUD + wall char row)
        self.bottom_wall = self.rows - 1      # last row (wall/death line)
        self.death_row = self.rows - 1

    def _ball_speed_for_level(self) -> float:
        speed = BALL_BASE_SPEED * ((1 + BALL_SPEED_INCREMENT) ** self.level_index)
        return min(speed, BALL_SPEED_MAX)

    def _make_paddle(self) -> Paddle:
        paddle_y = self.rows - PADDLE_ROW_OFFSET
        paddle_x = (self.left_wall + self.right_wall) // 2 - PADDLE_WIDTH // 2
        return Paddle(x=paddle_x, y=paddle_y, width=PADDLE_WIDTH, speed=PADDLE_SPEED)

    def _make_ball_on_paddle(self, paddle: Paddle) -> Ball:
        bx = float(paddle.x + paddle.width // 2)
        by = float(paddle.y - 1)
        return Ball(x=bx, y=by, vx=0.0, vy=0.0, stuck=True)

    def _load_level(self) -> None:
        self._compute_playfield()
        self.ball_speed = self._ball_speed_for_level()
        layout = get_level_layout(self.level_index)
        playfield_width = self.right_wall - self.left_wall + 1
        self.bricks = parse_level(layout, playfield_width, self.top_wall)
        self.paddle = self._make_paddle()
        self.ball = self._make_ball_on_paddle(self.paddle)

    def _start_new_game(self) -> None:
        self.score = 0
        self.lives = INITIAL_LIVES
        self.level_index = 0
        self._load_level()
        self.state = GameState.SERVE

    def _advance_level(self) -> None:
        self.level_index += 1
        self._load_level()
        self.state = GameState.SERVE

    # -----------------------------------------------------------------------
    # Input handling
    # -----------------------------------------------------------------------

    def _handle_input(self, key: int, dt: float) -> None:
        """Process a single keycode."""
        state = self.state
        paddle = self.paddle

        # Global quit
        if key in (ord('q'), ord('Q'), 27):  # 27 = Esc
            self.state = GameState.QUIT
            return

        if state == GameState.START_MENU:
            if key == ord(' '):
                self._start_new_game()

        elif state == GameState.SERVE:
            if key == ord(' '):
                # Launch ball
                ball = self.ball
                self.ball = Ball(ball.x, ball.y, 0.0, -self.ball_speed, False)
                self.state = GameState.PLAYING
            self._move_paddle(key, dt)

        elif state == GameState.PLAYING:
            if key == ord('p') or key == ord('P'):
                self._pre_pause_state = GameState.PLAYING
                self.state = GameState.PAUSED
            elif key == ord('r') or key == ord('R'):
                self._load_level()
                self.state = GameState.SERVE
            else:
                self._move_paddle(key, dt)

        elif state == GameState.PAUSED:
            if key == ord('p') or key == ord('P'):
                self.state = self._pre_pause_state
            elif key == ord('r') or key == ord('R'):
                self._load_level()
                self.state = GameState.SERVE

        elif state == GameState.LEVEL_CLEAR:
            if key == ord(' '):
                self._advance_level()

        elif state == GameState.GAME_OVER:
            if key == ord('r') or key == ord('R'):
                self._start_new_game()

    def _move_paddle(self, key: int, dt: float) -> None:
        if self.paddle is None:
            return
        p = self.paddle
        dx = 0
        if key in (curses.KEY_LEFT, ord('a'), ord('A')):
            dx = -1
        elif key in (curses.KEY_RIGHT, ord('d'), ord('D')):
            dx = 1

        if dx != 0:
            move = p.speed * dt
            new_x = p.x + dx * move
            # Clamp within playfield
            new_x = max(self.left_wall, min(self.right_wall - p.width + 1, new_x))
            self.paddle = Paddle(x=new_x, y=p.y, width=p.width, speed=p.speed)

        # Keep ball on paddle when stuck
        if self.ball and self.ball.stuck:
            bx = float(self.paddle.x + self.paddle.width // 2)
            by = float(self.paddle.y - 1)
            self.ball = Ball(bx, by, 0.0, 0.0, True)

    # -----------------------------------------------------------------------
    # Update (one fixed timestep)
    # -----------------------------------------------------------------------

    def _update_playing(self, dt: float) -> None:
        if self.ball is None or self.paddle is None:
            return

        ball, bricks, points, lost = full_step(
            ball=self.ball,
            dt=dt,
            paddle=self.paddle,
            bricks=self.bricks,
            left_wall=self.left_wall,
            right_wall=self.right_wall,
            top_wall=self.top_wall,
            death_row=self.death_row,
            speed=self.ball_speed,
            substeps=SUBSTEP_COUNT,
        )

        self.bricks = bricks
        self.score += points
        self.ball = ball

        if lost:
            self.lives -= 1
            if self.lives <= 0:
                self.state = GameState.GAME_OVER
            else:
                self.paddle = self._make_paddle()
                self.ball = self._make_ball_on_paddle(self.paddle)
                self.state = GameState.SERVE
            return

        # Check level clear: all non-unbreakable bricks destroyed
        breakable = [b for b in self.bricks if not b.unbreakable]
        if len(breakable) == 0:
            bonus = self.lives * LEVEL_CLEAR_BONUS_PER_LIFE
            self.score += bonus
            self.level_clear_bonus = bonus
            self.state = GameState.LEVEL_CLEAR

    # -----------------------------------------------------------------------
    # Main run loop
    # -----------------------------------------------------------------------

    def run(self) -> None:
        render.init_colors()
        curses.curs_set(0)
        self.stdscr.nodelay(True)
        self.stdscr.keypad(True)

        accumulator = 0.0
        last_time = time.monotonic()

        while self.state != GameState.QUIT:
            now = time.monotonic()
            frame_time = now - last_time
            last_time = now

            # Cap frame time to prevent spiral of death
            frame_time = min(frame_time, 0.1)
            accumulator += frame_time

            # --- Input ---
            key = self.stdscr.getch()

            if not self._update_dimensions():
                render.draw_resize_message(self.stdscr)
                time.sleep(0.1)
                continue

            self._compute_playfield()

            if key != -1:
                self._handle_input(key, FIXED_DT)

            # --- Fixed-timestep update ---
            while accumulator >= FIXED_DT:
                if self.state == GameState.PLAYING:
                    self._update_playing(FIXED_DT)
                accumulator -= FIXED_DT

            # --- FPS ---
            self._frame_count += 1
            self._fps_timer += frame_time
            if self._fps_timer >= 0.5:
                self._fps = self._frame_count / self._fps_timer
                self._frame_count = 0
                self._fps_timer = 0.0

            # --- Render ---
            render.render_frame(
                stdscr=self.stdscr,
                state=self.state.name,
                paddle=self.paddle,
                ball=self.ball,
                bricks=self.bricks,
                score=self.score,
                lives=self.lives,
                level=self.level_index + 1,
                fps=self._fps,
                left_wall=self.left_wall,
                right_wall=self.right_wall,
                top_wall=self.top_wall,
                bottom_wall=self.bottom_wall,
                bonus=self.level_clear_bonus,
            )

            # Small sleep to avoid burning CPU
            time.sleep(0.005)
