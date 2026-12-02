"""Console and Tkinter views; game rules stay in the model."""

from __future__ import annotations

from random import Random

from memory_game import MemoryGame


def format_scores(game: MemoryGame) -> str:
    return "  |  ".join(f"{player.name}: {player.score}" for player in game.players)


def result_message(game: MemoryGame) -> str:
    winners = game.winners()
    if len(winners) == 1:
        return f"Winner: {winners[0]}!"
    return "Tie: " + ", ".join(winners)


def show_board(game: MemoryGame, output=print) -> None:
    cells = [f"{index:02d}[{face:^5}]" for index, face in enumerate(game.board())]
    for offset in range(0, len(cells), 5):
        output(" ".join(cells[offset:offset + 5]))


def run_console(game: MemoryGame, input_func=input, output=print) -> int:
    output("Memory Game - select two indices, or q to quit.")
    while not game.finished:
        show_board(game, output)
        output(format_scores(game))
        try:
            answer = input_func(f"{game.current_player.name}, two card indices: ").strip()
        except (EOFError, KeyboardInterrupt):
            output("Game ended.")
            return 0
        if answer.lower() in {"q", "quit", "exit"}:
            return 0
        try:
            parts = answer.split()
            if len(parts) != 2:
                raise ValueError("Enter two indices separated by a space.")
            result = game.play_pair(*(int(part) for part in parts))
        except ValueError as error:
            output(f"Invalid choice: {error}")
            continue
        output(f"{result.first:02d}: {result.first_face} | {result.second:02d}: {result.second_face}")
        if result.matched:
            output("Pair found!" if result.finished else "Pair found - play again.")
        else:
            output(f"No match. Next turn: {result.next_player}.")
    show_board(game, output)
    output(format_scores(game))
    output(result_message(game))
    return 0


def run_gui(player_names: list[str], rng: Random | None = None) -> int:
    game = MemoryGame(player_names, rng=rng)
    try:
        import tkinter as tk
    except ImportError as error:
        raise RuntimeError("Tkinter is unavailable; use --console.") from error
    try:
        root = tk.Tk()
    except tk.TclError as error:
        # Tk can be installed but unable to open a display (for example, in CI).
        raise RuntimeError("No graphical display available; use --console.") from error

    root.title("Memory Game")
    root.resizable(False, False)
    state = {"game": game, "first": None, "busy": False}
    status = tk.StringVar()
    scores = tk.StringVar()
    tk.Label(root, text="Memory Game", font=("TkDefaultFont", 18, "bold")).pack(padx=18, pady=(16, 5))
    tk.Label(root, textvariable=status, font=("TkDefaultFont", 11)).pack(pady=5)
    tk.Label(root, textvariable=scores).pack(pady=(0, 10))
    board_frame = tk.Frame(root)
    board_frame.pack(padx=18, pady=8)
    buttons = []

    def refresh(message=None):
        game = state["game"]
        for index, button in enumerate(buttons):
            if index in game.matched:
                button.config(text="\u2713", state=tk.DISABLED)
            elif index == state["first"]:
                button.config(text=game.face_at(index), state=tk.DISABLED)
            else:
                button.config(text="?", state=tk.DISABLED if state["busy"] else tk.NORMAL)
        scores.set(format_scores(game))
        status.set(message or (result_message(game) if game.finished else f"Turn: {game.current_player.name}"))
        reset.config(state=tk.DISABLED if state["busy"] else tk.NORMAL)

    def finish_turn(result):
        state["first"] = None
        state["busy"] = False
        message = None
        if not state["game"].finished:
            message = (
                f"Pair found - {result.player} plays again."
                if result.matched else f"No match. Turn: {result.next_player}."
            )
        refresh(message)

    def choose(index):
        game = state["game"]
        if state["busy"] or game.finished or index in game.matched:
            return
        first = state["first"]
        if first is None:
            state["first"] = index
            refresh(f"{game.current_player.name}, choose another card.")
            return
        if index == first:
            return
        result = game.play_pair(first, index)
        state["busy"] = True
        for button in buttons:
            button.config(state=tk.DISABLED)
        buttons[first].config(text=result.first_face)
        buttons[index].config(text=result.second_face)
        reset.config(state=tk.DISABLED)
        root.after(850, lambda: finish_turn(result))

    def new_game():
        if state["busy"]:
            return
        state.update(game=MemoryGame(player_names, rng=rng), first=None, busy=False)
        refresh()

    for index in range(len(state["game"].deck)):
        button = tk.Button(
            board_frame, text="?", width=10, height=2, font=("TkDefaultFont", 12),
            command=lambda index=index: choose(index),
        )
        button.grid(row=index // 5, column=index % 5, padx=4, pady=4)
        buttons.append(button)
    reset = tk.Button(root, text="New game", command=new_game)
    reset.pack(pady=(6, 16))
    refresh()
    root.mainloop()
    return 0
