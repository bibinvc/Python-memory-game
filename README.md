# Python Memory Game

A small educational card-matching game. The default deck contains 20 shuffled cards and ten pairs. Players take turns choosing two cards, score one point for a match, and keep their turn after finding a pair.

## Run

Python 3.10 or later; no third-party packages are needed.

```sh
python cdgame.py --console --players Alice Bob
python cdgame.py
```

The second command opens the Tkinter interface when a graphical display and Tkinter are available. The console mode also works without a display. Supply `--seed 42` for a reproducible order, or specify a single player to play alone.

## Design and verification

- `memory_game.py`: card, shuffled deck, players, scoring, turn and win logic.
- `views.py`: independent console and Tkinter interfaces.
- `cdgame.py`: application entry point.
- `discription.txt`: the original memory game exercise brief, retained as historical context.

Run the model and console regression tests:

```sh
python -m unittest discover -s tests -v
```

The December 2026 maintenance update was prepared with AI assistance. It replaces the legacy image-dependent entry point, whose required PNG assets were absent and whose board size did not match the win counter, with a self-contained implementation. Existing repository history and the original exercise brief are preserved. All 12 model and console regression tests passed locally with Python 3.11.9. Tkinter 8.6 could be imported, but the graphical interface still requires manual testing in a desktop environment.
