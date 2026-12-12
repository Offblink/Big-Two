"""一副牌的表示与比大小：点数 3<4<...<A<2，花色 ♠>♥>♣>♦。"""

from __future__ import annotations

import random
from collections import defaultdict
from typing import Dict, Iterable, List, Tuple

SUITS = ("♠", "♥", "♣", "♦")
RANKS = ("3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K", "A", "2")

RANK_VALUE = {rank: index + 1 for index, rank in enumerate(RANKS)}
SUIT_VALUE = {"♠": 4, "♥": 3, "♣": 2, "♦": 1}


def split(card: str) -> Tuple[str, str]:
    """拆成 (点数, 花色)。要小心 "10♠" 这种三字符的牌。"""
    if not card or card[-1] not in SUIT_VALUE:
        raise ValueError(f"不是一张牌: {card!r}")
    return card[:-1], card[-1]


def rank_of(card: str) -> int:
    rank, _ = split(card)
    return RANK_VALUE[rank]


def suit_of(card: str) -> int:
    _, suit = split(card)
    return SUIT_VALUE[suit]


def card_value(card: str) -> int:
    """比较值 = 点数 * 10 + 花色。点数先比，同点数再看花色。"""
    return rank_of(card) * 10 + suit_of(card)


def sort_cards(cards: Iterable[str]) -> List[str]:
    return sorted(cards, key=card_value)


def create_deck(rng: random.Random | None = None) -> List[str]:
    """52 张，不含鬼牌。"""
    rng = rng or random.Random()
    deck = [f"{rank}{suit}" for suit in SUITS for rank in RANKS]
    rng.shuffle(deck)
    return deck


def counts_by_rank(cards: Iterable[str]) -> Dict[int, int]:
    counts: Dict[int, int] = defaultdict(int)
    for card in cards:
        counts[rank_of(card)] += 1
    return dict(counts)


def max_suit(cards: Iterable[str]) -> int:
    return max(suit_of(card) for card in cards)
