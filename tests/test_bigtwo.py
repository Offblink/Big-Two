import random
import unittest

from bigtwo.cards import card_value, create_deck, rank_of, sort_cards, split
from bigtwo.rules import HAND_RANKS, BigTwoGame


def game_with(hands, ai=None):
    """造一个牌局：直接指定每人手牌，谁先出也由最小牌决定。"""
    game = BigTwoGame(len(hands), ai_players=ai or [], rng=random.Random(0))
    for pid, cards in enumerate(hands):
        game.players[pid] = sort_cards(cards)
    game.find_starting_player()
    game.last_played = None
    game.first_turn = False        # 手牌不成整副，跳过首回合限制
    game.consecutive_passes = 0
    return game


class TestCards(unittest.TestCase):
    def test_deck_has_52_unique_cards(self):
        deck = create_deck(random.Random(1))
        self.assertEqual(len(deck), 52)
        self.assertEqual(len(set(deck)), 52)

    def test_rank_order(self):
        self.assertLess(card_value("3♦"), card_value("K♦"))
        self.assertLess(card_value("A♠"), card_value("2♦"))

    def test_suit_breaks_tie(self):
        self.assertLess(card_value("5♦"), card_value("5♣"))
        self.assertLess(card_value("5♣"), card_value("5♥"))
        self.assertLess(card_value("5♥"), card_value("5♠"))

    def test_parse_ten(self):
        self.assertEqual(split("10♠"), ("10", "♠"))
        self.assertEqual(rank_of("10♠"), 8)      # 3..10 中 10 是第 8 个

    def test_sort_ascending(self):
        self.assertEqual(sort_cards(["2♠", "3♦", "K♥"]), ["3♦", "K♥", "2♠"])


class TestHandTypes(unittest.TestCase):
    def setUp(self):
        self.game = game_with([["3♦", "4♣"], ["5♠", "6♠"]])

    def test_single(self):
        self.assertEqual(self.game.validate_hand(["7♠"])[0], "single")

    def test_pair(self):
        self.assertEqual(self.game.validate_hand(["7♠", "7♦"])[0], "pair")

    def test_pair_needs_same_rank(self):
        self.assertIsNone(self.game.validate_hand(["7♠", "8♦"])[0])

    def test_three(self):
        self.assertEqual(self.game.validate_hand(["9♠", "9♦", "9♣"])[0], "three")

    def test_straight(self):
        hand = ["5♠", "6♥", "7♣", "8♦", "9♠"]
        self.assertEqual(self.game.validate_hand(hand)[0], "straight")

    def test_low_straight_3_4_5_6_A(self):
        low = ["3♦", "4♠", "5♥", "6♣", "A♠"]
        normal = ["3♠", "4♥", "5♣", "6♦", "7♠"]
        low_type, low_value = self.game.validate_hand(low)
        normal_type, normal_value = self.game.validate_hand(normal)
        self.assertEqual(low_type, "straight")
        self.assertLess(low_value, normal_value)

    def test_flush(self):
        hand = ["3♠", "7♠", "9♠", "J♠", "K♠"]
        self.assertEqual(self.game.validate_hand(hand)[0], "flush")

    def test_full_house(self):
        hand = ["8♠", "8♦", "8♣", "K♠", "K♦"]
        hand_type, value = self.game.validate_hand(hand)
        self.assertEqual(hand_type, "full_house")
        self.assertEqual(value, 6 * 10)          # 按三条的 8 比

    def test_four_of_a_kind(self):
        hand = ["8♠", "8♦", "8♣", "8♥", "K♦"]
        hand_type, value = self.game.validate_hand(hand)
        self.assertEqual(hand_type, "four_of_a_kind")
        self.assertEqual(value, 6 * 10)

    def test_straight_flush(self):
        hand = ["5♣", "6♣", "7♣", "8♣", "9♣"]
        self.assertEqual(self.game.validate_hand(hand)[0], "straight_flush")

    def test_four_is_invalid(self):
        self.assertIsNone(self.game.validate_hand(["3♠", "4♠", "5♠", "6♠"])[0])


class TestCompare(unittest.TestCase):
    def setUp(self):
        self.game = game_with([["3♦"], ["4♦"]])

    def test_higher_type_wins_with_same_count(self):
        self.game.last_played = (0, ["9♠", "9♦"], "pair", card_value("9♦"), HAND_RANKS["pair"])
        flush = ["4♠", "7♠", "9♠", "J♠", "K♠"]
        self.game.last_played = (0, flush, "flush", card_value("K♠"), HAND_RANKS["flush"])
        straight = ["5♥", "6♥", "7♥", "8♣", "9♣"]
        self.assertFalse(self.game.can_play(straight))

    def test_same_type_bigger_value_wins(self):
        self.game.last_played = (0, ["9♠"], "single", card_value("9♠"), HAND_RANKS["single"])
        self.assertTrue(self.game.can_play(["10♦"]))
        self.assertFalse(self.game.can_play(["8♠"]))

    def test_must_match_card_count(self):
        self.game.last_played = (0, ["9♠"], "single", card_value("9♠"), HAND_RANKS["single"])
        self.assertFalse(self.game.can_play(["8♠", "8♦"]))


class TestTurns(unittest.TestCase):
    def test_first_turn_must_include_first_card(self):
        game = BigTwoGame(2, rng=random.Random(3))
        game.first_turn = True
        game.first_card = "3♦"
        game.players[game.current_player] = sort_cards(["3♦", "5♣", "8♥"])
        ok, message = game.play_turn(["8♥"])
        self.assertFalse(ok)
        self.assertIn("首回合", message)

    def test_cannot_play_cards_not_in_hand(self):
        game = game_with([["3♦", "4♦"], ["5♦", "6♦"]])
        ok, message = game.play_turn(["A♠"])
        self.assertFalse(ok)
        self.assertIn("没有这些牌", message)

    def test_winner_when_hand_empty(self):
        game = game_with([["3♦"], ["4♦", "5♦"]])
        game.first_card = "3♦"
        game.first_turn = True
        ok, message = game.play_turn(["3♦"])
        self.assertTrue(ok)
        self.assertTrue(game.finished)
        self.assertEqual(game.winner, game.last_played[0])

    def test_three_passes_clear_the_table(self):
        game = game_with([["3♦", "4♦"], ["5♦", "6♦"], ["7♦", "8♦"]])
        game.last_played = (0, ["9♠"], "single", card_value("9♠"), HAND_RANKS["single"])
        start = game.current_player
        for _ in range(2):
            ok, _ = game.play_turn(None)
            self.assertTrue(ok)
        self.assertIsNone(game.last_played)          # 两家连过，桌面清空
        self.assertEqual(game.current_player, (start + 2) % 3)


class TestAI(unittest.TestCase):
    def test_ai_returns_legal_play(self):
        for seed in range(12):
            game = BigTwoGame(4, ai_players=[0, 1, 2, 3], rng=random.Random(seed))
            player = game.current_player
            hand_before = list(game.players[player])
            play = None
            from bigtwo.ai import choose_play
            play = choose_play(game, player)
            if play is None:
                continue
            self.assertTrue(all(card in hand_before for card in play))
            self.assertIsNotNone(game.validate_hand(play)[0])

    def test_all_ai_game_finishes(self):
        game = BigTwoGame(2, ai_players=[0, 1], rng=random.Random(9))
        for _ in range(500):
            if game.finished:
                break
            game.ai_play_turn()
        self.assertTrue(game.finished, "两个 AI 对局应当在 500 手内结束")


if __name__ == "__main__":
    unittest.main()
