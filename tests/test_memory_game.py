import unittest
from collections import Counter
from random import Random

from memory_game import Card, Deck, MemoryGame
from views import run_console


def fixed_deck(*faces):
    return Deck(tuple(Card(face) for face in faces))


class DeckTests(unittest.TestCase):
    def test_default_deck_has_ten_pairs(self):
        deck = Deck.shuffled(rng=Random(42))
        self.assertEqual(len(deck), 20)
        self.assertEqual(sorted(Counter(card.face for card in deck.cards).values()), [2] * 10)

    def test_seed_reproduces_order(self):
        self.assertEqual(Deck.shuffled(rng=Random(19)), Deck.shuffled(rng=Random(19)))

    def test_unpaired_or_duplicate_faces_are_rejected(self):
        with self.assertRaises(ValueError):
            fixed_deck("SUN", "CAT")
        with self.assertRaises(ValueError):
            Deck.shuffled(["SUN", "SUN"])


class GameTests(unittest.TestCase):
    def setUp(self):
        self.game = MemoryGame(["Alice", "Bob"], deck=fixed_deck("SUN", "CAT", "SUN", "CAT"))

    def test_match_scores_point_and_keeps_turn(self):
        result = self.game.play_pair(0, 2)
        self.assertTrue(result.matched)
        self.assertEqual(self.game.current_player.name, "Alice")
        self.assertEqual(self.game.players[0].score, 1)
        self.assertEqual(self.game.board(), ("----", "????", "----", "????"))

    def test_mismatch_changes_player_without_score(self):
        result = self.game.play_pair(0, 1)
        self.assertFalse(result.matched)
        self.assertEqual(result.next_player, "Bob")
        self.assertEqual([player.score for player in self.game.players], [0, 0])
        self.assertEqual(self.game.board(), ("????",) * 4)

    def test_invalid_moves_do_not_change_state(self):
        for first, second in [(0, 0), (-1, 1), (0, 4), (True, 1)]:
            with self.assertRaises(ValueError):
                self.game.play_pair(first, second)
        self.assertEqual(self.game.turns, 0)
        self.assertEqual(self.game.current_player.name, "Alice")
        self.game.play_pair(0, 2)
        with self.assertRaises(ValueError):
            self.game.play_pair(0, 1)
        self.assertEqual(self.game.turns, 1)

    def test_end_and_winner(self):
        self.game.play_pair(0, 2)
        result = self.game.play_pair(1, 3)
        self.assertTrue(result.finished)
        self.assertEqual(self.game.winners(), ["Alice"])
        self.assertEqual(self.game.players[0].score, 2)
        with self.assertRaises(ValueError):
            self.game.play_pair(0, 2)

    def test_equal_scores_produce_tie(self):
        game = MemoryGame(
            ["Alice", "Bob"], deck=fixed_deck("A", "A", "B", "B", "C", "C", "D", "D"),
        )
        game.play_pair(0, 1)
        game.play_pair(2, 3)
        game.play_pair(4, 6)
        game.play_pair(4, 5)
        game.play_pair(6, 7)
        self.assertEqual(game.winners(), ["Alice", "Bob"])

    def test_single_player_can_continue_after_mismatch(self):
        game = MemoryGame(["Solo"], deck=self.game.deck)
        game.play_pair(0, 1)
        self.assertEqual(game.current_player.name, "Solo")
        self.assertEqual(game.turns, 1)

    def test_reveal_does_not_change_board_state(self):
        self.assertEqual(self.game.board([0, 1]), ("SUN", "CAT", "????", "????"))
        self.assertEqual(self.game.board(), ("????",) * 4)

    def test_reject_empty_or_duplicate_player_names(self):
        for names in [[], [""], ["Alice", " Alice "]]:
            with self.assertRaises(ValueError):
                MemoryGame(names)

    def test_console_game_finishes_and_reports_winner(self):
        game = MemoryGame(["Alice"], deck=fixed_deck("A", "A", "B", "B"))
        answers = iter(["bad", "0 1", "2 3"])
        messages = []
        self.assertEqual(run_console(game, lambda prompt: next(answers), messages.append), 0)
        self.assertTrue(game.finished)
        self.assertTrue(any(message.startswith("Invalid choice:") for message in messages))
        self.assertIn("Winner: Alice!", messages)


if __name__ == "__main__":
    unittest.main()
