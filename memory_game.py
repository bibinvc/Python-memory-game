"""Model for a small, dependency-free memory card game."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from random import Random
from typing import Iterable


DEFAULT_FACES = ("SUN", "CAT", "HOUSE", "BEAR", "DOG", "STAR", "SNOW", "SEED", "LAKE", "TREE")


@dataclass(frozen=True)
class Card:
    face: str


@dataclass(frozen=True)
class Deck:
    cards: tuple[Card, ...]

    def __post_init__(self):
        counts = Counter(card.face for card in self.cards)
        if not counts or any(not face or count != 2 for face, count in counts.items()):
            raise ValueError("A deck must contain exactly two cards for each nonempty face.")

    @classmethod
    def shuffled(cls, faces: Iterable[str] = DEFAULT_FACES, rng: Random | None = None):
        values = tuple(faces)
        if not values or len(set(values)) != len(values) or any(not face for face in values):
            raise ValueError("Faces must be nonempty and unique.")
        cards = [Card(face) for face in values for _ in range(2)]
        (rng or Random()).shuffle(cards)
        return cls(tuple(cards))

    def __len__(self):
        return len(self.cards)


@dataclass
class Player:
    name: str
    score: int = 0


@dataclass(frozen=True)
class TurnResult:
    first: int
    second: int
    first_face: str
    second_face: str
    player: str
    matched: bool
    finished: bool
    next_player: str


class MemoryGame:
    def __init__(
        self,
        player_names: Iterable[str] = ("Player 1", "Player 2"),
        *,
        deck: Deck | None = None,
        rng: Random | None = None,
    ):
        names = [name.strip() for name in player_names]
        if not names or any(not name for name in names) or len(set(names)) != len(names):
            raise ValueError("Provide at least one distinct, nonempty player name.")
        self.players = [Player(name) for name in names]
        self.deck = deck if deck is not None else Deck.shuffled(rng=rng)
        self.matched: set[int] = set()
        self.current_player_index = 0
        self.turns = 0

    @property
    def current_player(self) -> Player:
        return self.players[self.current_player_index]

    @property
    def finished(self) -> bool:
        return len(self.matched) == len(self.deck)

    def face_at(self, index: int) -> str:
        if type(index) is not int or not 0 <= index < len(self.deck):
            raise ValueError("Card index is outside the board.")
        return self.deck.cards[index].face

    def play_pair(self, first: int, second: int) -> TurnResult:
        if self.finished:
            raise ValueError("All pairs have already been found.")
        first_face, second_face = self.face_at(first), self.face_at(second)
        if first == second:
            raise ValueError("Choose two different cards.")
        if first in self.matched or second in self.matched:
            raise ValueError("That card has already been matched.")

        player = self.current_player
        matched = first_face == second_face
        self.turns += 1
        if matched:
            self.matched.update((first, second))
            player.score += 1
        else:
            self.current_player_index = (self.current_player_index + 1) % len(self.players)

        return TurnResult(
            first, second, first_face, second_face, player.name, matched, self.finished,
            self.current_player.name,
        )

    def board(self, revealed: Iterable[int] = ()) -> tuple[str, ...]:
        shown = set(revealed)
        return tuple(
            "----" if index in self.matched else card.face if index in shown else "????"
            for index, card in enumerate(self.deck.cards)
        )

    def winners(self) -> list[str]:
        if not self.finished:
            return []
        score = max(player.score for player in self.players)
        return [player.name for player in self.players if player.score == score]
