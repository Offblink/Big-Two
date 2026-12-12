"""锄大地的规则：牌型判定、压制、出牌与回合流转。不 import tkinter。"""

from __future__ import annotations

import random
from itertools import combinations
from typing import Dict, List, Optional, Sequence, Tuple

from .cards import (RANK_VALUE, card_value, counts_by_rank, create_deck,
                    max_suit, rank_of, sort_cards, split)

# 牌型等级（越大越强）
HAND_RANKS: Dict[str, int] = {
    "single": 1,
    "pair": 2,
    "three": 3,
    "straight": 4,
    "flush": 5,
    "full_house": 6,
    "four_of_a_kind": 7,
    "straight_flush": 8,
}

# 发牌张数：2/3 人各 13 张（3 人局剩 13 张不用），4 人各 13 张
HAND_SIZE = 13


class BigTwoGame:
    def __init__(self, num_players: int = 2, ai_players: Optional[Sequence[int]] = None,
                 rng: Optional[random.Random] = None) -> None:
        if num_players not in (2, 3, 4):
            raise ValueError("玩家数只能是 2、3 或 4")
        self.num_players = num_players
        self.ai_players = list(ai_players or [])
        self.rng = rng or random.Random()

        self.players: Dict[int, List[str]] = {i: [] for i in range(num_players)}
        self.current_player = 0
        self.last_played: Optional[Tuple[int, List[str], str, int, int]] = None
        self.consecutive_passes = 0
        self.first_turn = True
        self.finished = False
        self.winner: Optional[int] = None
        self.first_card: Optional[str] = None
        self.dialogues: List[Tuple[int, str]] = []

        self.create_deck()
        self.deal_cards()
        self.find_starting_player()

    # ---------- 发牌 ----------

    def create_deck(self) -> None:
        self.deck = create_deck(self.rng)

    def deal_cards(self) -> None:
        for i in range(self.num_players):
            self.players[i] = sort_cards(self.deck[i * HAND_SIZE:(i + 1) * HAND_SIZE])

    def find_starting_player(self) -> None:
        """方块 3 在谁手上谁先出；都没有就拿最小牌的人先出。"""
        for player_id, cards in self.players.items():
            if "3♦" in cards:
                self.current_player = player_id
                self.first_card = "3♦"
                return
        smallest = min(
            ((card, pid) for pid, cards in self.players.items() for card in cards),
            key=lambda pair: card_value(pair[0]),
        )
        self.first_card, self.current_player = smallest[0], smallest[1]

    # ---------- 牌型 ----------

    def validate_hand(self, cards: Sequence[str]) -> Tuple[Optional[str], Optional[int]]:
        """返回 (牌型, 比较值)；不合法返回 (None, None)。"""
        if not cards:
            return None, None
        values = [card_value(card) for card in cards]
        ranks = sorted(rank_of(card) for card in cards)
        count = len(cards)

        if count == 1:
            return "single", values[0]

        if count == 2:
            if ranks[0] == ranks[1]:
                return "pair", max(values)          # 同点数看花色
            return None, None

        if count == 3:
            if ranks[0] == ranks[1] == ranks[2]:
                return "three", max(values)         # 三条同样看花色
            return None, None

        if count != 5:
            return None, None

        suits = [split(card)[1] for card in cards]
        is_flush = len(set(suits)) == 1
        is_straight, top_rank = self._straight_top(ranks)

        if is_flush and is_straight:
            return "straight_flush", top_rank * 10 + max_suit(cards)
        if is_straight:
            return "straight", top_rank * 10 + max_suit(cards)
        if is_flush:
            return "flush", max(values)

        counts = counts_by_rank(cards)
        shape = sorted(counts.values())
        if shape == [2, 3]:
            triple = next(rank for rank, n in counts.items() if n == 3)
            return "full_house", triple * 10
        if shape == [1, 4]:
            quad = next(rank for rank, n in counts.items() if n == 4)
            return "four_of_a_kind", quad * 10
        return None, None

    def _straight_top(self, ranks: Sequence[int]) -> Tuple[bool, int]:
        """判断顺子并给出「顶端点数」；3-4-5-6-A 算最小顺子（A 当 1）。"""
        if len(set(ranks)) == 5 and ranks[-1] - ranks[0] == 4:
            return True, ranks[-1]
        if set(ranks) == {1, 2, 3, 4, 12}:      # 3 4 5 6 A
            return True, 0                       # 比 3-4-5-6-7 还小
        return False, 0

    # ---------- 压制 ----------

    def can_play(self, cards: Sequence[str]) -> bool:
        if self.last_played is None:
            return True
        if len(cards) != len(self.last_played[1]):
            return False
        hand_type, hand_value = self.validate_hand(cards)
        if hand_type is None:
            return False
        last_type = self.last_played[2]
        last_value = self.last_played[3]
        current_rank = HAND_RANKS[hand_type]
        last_rank = HAND_RANKS[last_type]
        if current_rank > last_rank:
            return True
        return current_rank == last_rank and hand_value > last_value

    # ---------- 回合 ----------

    def play_turn(self, cards_to_play: Optional[Sequence[str]] = None) -> Tuple[bool, str]:
        player_id = self.current_player

        if not cards_to_play:
            self.consecutive_passes += 1
            if self.consecutive_passes >= self.num_players - 1:
                self.last_played = None          # 三家都不要，出牌权回到上家之后的这人
                self.consecutive_passes = 0
                if player_id in self.ai_players:
                    self.dialogues.append((player_id, "看我轻松拿捏啦～"))
            self.current_player = (player_id + 1) % self.num_players
            return True, "过牌成功"

        cards = list(cards_to_play)
        hand = self.players[player_id]
        if not all(card in hand for card in cards):
            return False, "您没有这些牌"

        hand_type, hand_value = self.validate_hand(cards)
        if hand_type is None:
            return False, "无效牌型"

        if self.first_turn and self.first_card not in cards:
            return False, f"首回合必须包含最小牌: {self.first_card}"

        if not self.can_play(cards):
            return False, "牌不够大"

        self.first_turn = False

        for card in cards:
            hand.remove(card)

        self.last_played = (player_id, cards, hand_type, hand_value, HAND_RANKS[hand_type])
        self.consecutive_passes = 0

        if not hand:
            self.finished = True
            self.winner = player_id
            if player_id in self.ai_players:
                self.dialogues.append((player_id, "弱吱吱就是弱吱吱！"))
            else:
                for ai_id in self.ai_players:
                    self.dialogues.append((ai_id, "你真是泥猛鱼噢！"))
            return True, "出牌成功，游戏胜利!"

        self.current_player = (player_id + 1) % self.num_players
        return True, "出牌成功"

    # ---------- 给 AI 与界面用的信息 ----------

    def generate_possible_plays(self, hand: Sequence[str]) -> List[Tuple[List[str], str, int]]:
        """枚举手牌里所有合法出牌，按「牌型强、牌值小」排好序。"""
        plays: List[Tuple[List[str], str, int]] = []
        cards = sort_cards(hand)

        for card in cards:
            plays.append(([card], "single", card_value(card)))

        for a in range(len(cards) - 1):
            for b in range(a + 1, len(cards)):
                if rank_of(cards[a]) == rank_of(cards[b]):
                    plays.append(([cards[a], cards[b]], "pair", max(card_value(cards[a]), card_value(cards[b]))))

        for a in range(len(cards) - 2):
            for b in range(a + 1, len(cards) - 1):
                for c in range(b + 1, len(cards)):
                    trio = [cards[a], cards[b], cards[c]]
                    if rank_of(cards[a]) == rank_of(cards[b]) == rank_of(cards[c]):
                        plays.append((trio, "three", max(card_value(x) for x in trio)))

        if len(cards) >= 5:
            for combo in combinations(cards, 5):
                five = list(combo)
                hand_type, hand_value = self.validate_hand(five)
                if hand_type:
                    plays.append((five, hand_type, hand_value))

        plays.sort(key=lambda play: (-HAND_RANKS[play[1]], play[2]))
        return plays

    def get_game_state(self, player_id: int) -> dict:
        state = {
            "current_player": self.current_player,
            "last_played": list(self.last_played[1]) if self.last_played else None,
            "last_hand_type": self.last_played[2] if self.last_played else None,
            "consecutive_passes": self.consecutive_passes,
            "finished": self.finished,
            "winner": self.winner,
            "first_turn": self.first_turn,
            "first_card": self.first_card,
            "dialogues": list(self.dialogues),
            "current_player_hand": list(self.players.get(player_id, [])),
        }
        for pid in range(self.num_players):
            state[f"player_{pid}_cards_count"] = len(self.players[pid])
        return state

    # ---------- 与 AI 模块的接口 ----------

    def ai_play_turn(self) -> Tuple[bool, str]:
        from .ai import choose_play

        return self.play_turn(choose_play(self, self.current_player))
