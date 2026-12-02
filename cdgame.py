"""Entry point for the memory game."""

import argparse
from random import Random

from memory_game import MemoryGame
from views import run_console, run_gui


def main(argv=None):
    parser = argparse.ArgumentParser(description="A self-contained memory card game.")
    parser.add_argument("--console", action="store_true", help="Play in the terminal")
    parser.add_argument("--players", nargs="+", default=["Player 1", "Player 2"], metavar="NAME")
    parser.add_argument("--seed", type=int, help="Optional seed for a reproducible deck")
    args = parser.parse_args(argv)
    rng = Random(args.seed)
    try:
        if args.console:
            return run_console(MemoryGame(args.players, rng=rng))
        return run_gui(args.players, rng)
    except (ValueError, RuntimeError) as error:
        parser.exit(1, f"Error: {error}\n")


if __name__ == "__main__":
    raise SystemExit(main())
