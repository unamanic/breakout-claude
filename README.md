# Breakout (Terminal Edition)

A fully playable Breakout/brick-breaker game that runs in your terminal, built with Python's `curses` library — no external dependencies required.

> **Vibe coded entirely by [Claude Code](https://claude.ai/code)** (claude-sonnet-4-6).

![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue)
![No dependencies](https://img.shields.io/badge/dependencies-none-green)
![Platform](https://img.shields.io/badge/platform-Linux%20%7C%20macOS%20%7C%20Windows*-lightgrey)

## Demo

```
┌──────────────────────────────────────────────────────────────────────────┐
│ Score: 1350    Lives: ♥♥♥    Level: 2                                    │
├──────────────────────────────────────────────────────────────────────────┤
│  █████ █████ █████ █████ █████ █████ █████ █████ █████ █████ █████       │
│  ▓▓▓▓▓ ▓▓▓▓▓ ▓▓▓▓▓ ▓▓▓▓▓ ▓▓▓▓▓ ▓▓▓▓▓ ▓▓▓▓▓ ▓▓▓▓▓ ▓▓▓▓▓ ▓▓▓▓▓            │
│  ▒▒▒▒▒ ▒▒▒▒▒ ▒▒▒▒▒ ▒▒▒▒▒ ▒▒▒▒▒ ▒▒▒▒▒ ▒▒▒▒▒ ▒▒▒▒▒                        │
│                                                                           │
│                          ●                                               │
│                                                                           │
│                        ═════════                                         │
└──────────────────────────────────────────────────────────────────────────┘
```

## Features

- Multiple levels with increasing difficulty
- 3 brick strengths (hp 1–3) rendered with distinct Unicode characters and colors
- Paddle "English": reflection angle depends on where the ball hits the paddle
- Sub-step physics to prevent tunneling at high speeds
- Scoring system with level-clear bonuses
- Pause, restart, and clean quit

## Requirements

- Python 3.10+
- A terminal at least **80×24** characters
- Unix/macOS: works out of the box (`curses` is in the stdlib)
- Windows: install [`windows-curses`](https://pypi.org/project/windows-curses/) (`pip install windows-curses`)

## Running

```bash
python main.py
```

## Controls

| Key | Action |
|-----|--------|
| `←` / `→` or `A` / `D` | Move paddle |
| `Space` | Launch ball |
| `P` | Pause / unpause |
| `Q` / `Esc` | Quit |

## Running Tests

```bash
python -m unittest
```

Unit tests cover pure physics functions: reflection angles, brick parsing, wall collision responses, and velocity normalization.

## Project Structure

```
main.py      – Entry point (curses.wrapper)
game.py      – Game class and state machine
entities.py  – Paddle, Ball, Brick dataclasses
physics.py   – Collision detection & reflection (pure functions)
render.py    – All drawing logic (pure functions)
levels.py    – Level layouts and brick placement
config.py    – Constants (speeds, sizes, characters, colors)
```

## Scoring

| Brick strength | Points |
|---------------|--------|
| hp=1 (▒)      | 50     |
| hp=2 (▓)      | 100    |
| hp=3 (█)      | 150    |

Level clear bonus: `remaining lives × 500`

Ball speed increases ~5% per level (capped).

---

*100% vibe coded by Claude Code — not a single line written by a human.*
