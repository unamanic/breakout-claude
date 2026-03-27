# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

A terminal-based Breakout/brick-breaker game implemented in Python 3.10+ using the `curses` library. No external dependencies beyond the standard library (optional: `windows-curses` for Windows support).

## Commands

```bash
python main.py          # Run the game
python -m unittest      # Run all unit tests
python -m unittest tests.test_physics   # Run a specific test module
```

## Module Architecture

The codebase follows a strict separation of concerns across these modules:

| Module | Role |
|--------|------|
| `main.py` | Entry point; wraps everything in `curses.wrapper()` |
| `game.py` | `Game` class; state machine and main update loop |
| `entities.py` | Dataclasses: `Paddle`, `Ball`, `Brick` |
| `physics.py` | Collision detection and reflection angle calculations (pure functions) |
| `render.py` | All drawing logic (pure functions; no game logic here) |
| `levels.py` | Level layouts and brick placement parsing |
| `config.py` | Constants (speeds, sizes, characters, colors) |

**Data flow:** Input → `game.py` updates paddle → `physics.py` resolves collisions → entities updated → `render.py` draws state

## Game States

`START_MENU → SERVE → PLAYING → PAUSED / LEVEL_CLEAR / GAME_OVER → QUIT`

## Physics Constraints

- Ball velocity is always normalized to `BALL_SPEED` after collisions (constant speed magnitude)
- Sub-stepping required to prevent tunneling at high speeds
- Paddle "English": ball reflection angle depends on hit position along paddle width (±60° max)
- Wall collisions: invert `vx` (left/right walls), invert `vy` (top wall)

## Scoring

- hp=1 brick: 50 pts, hp=2: 100 pts, hp=3: 150 pts
- Level clear bonus: `remaining_lives × 500`
- Ball speed increases ~5% per level (capped)

## Terminal Requirements

- Minimum: 80×24; if smaller, display resize message
- Fixed timestep: 1/60 s (target 60 FPS) or 1/30 s
- Non-blocking input via `nodelay(True)`

## Testing

Unit tests cover pure functions only: physics calculations, brick parsing, collision responses. Use `unittest` from the standard library.
