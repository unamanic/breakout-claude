"""
main.py — Entry point.  Wraps game in curses.wrapper() for clean terminal restore.
"""
import curses
import sys


def main(stdscr) -> None:
    from game import Game
    game = Game(stdscr)
    game.run()


if __name__ == "__main__":
    try:
        curses.wrapper(main)
    except KeyboardInterrupt:
        pass
    sys.exit(0)
