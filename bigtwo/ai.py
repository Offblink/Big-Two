"""AI 出牌策略：能压就压、优先不拆牌、对手快赢了先出多张。"""

from __future__ import annotations

from typing import List, Optional, Sequence, Tuple

from .rules import HAND_RANKS


def _pick_five(plays: Sequence[Tuple[List[str], str, int]],
               game) -> Optional[Tuple[List[str], str, int]]:
    """五张牌型里挑最不心疼的一张：从最弱的开始，尽量不拆散更强的牌型。"""
    ordered = sorted(plays, key=lambda play: (HAND_RANKS[play[1]], play[2]))
    for index, play in enumerate(ordered):
        cards = set(play[0])
        if any(cards & set(stronger[0]) for stronger in ordered[index + 1:]):
            continue
        return play
    return ordered[-1] if ordered else None


def choose_play(game, player_id: int) -> Optional[List[str]]:
    """返回要出的牌；返回 None 表示过牌。"""
    hand = game.players[player_id]

    if game.first_turn:
        return [game.first_card] if game.first_card in hand else None

    opponent_one_card = any(
        len(game.players[pid]) == 1 for pid in range(game.num_players) if pid != player_id
    )
    if opponent_one_card:
        game.dialogues.append((player_id, "这么快就报警了？！"))

    plays = game.generate_possible_plays(hand)
    if game.last_played is None:
        candidates = plays
    else:
        candidates = [play for play in plays if game.can_play(play[0])]

    if not candidates:
        if game.last_played:
            game.dialogues.append((player_id, "哇，你怎么这么猛！"))
        return None

    five = [play for play in candidates if len(play[0]) == 5]
    if five:
        pick = _pick_five(five, game)
        if pick:
            return pick[0]

    if opponent_one_card:
        multi = [play for play in candidates if len(play[0]) > 1]
        if multi:
            return multi[0][0]
        singles = sorted((p for p in candidates if len(p[0]) == 1), key=lambda p: -p[2])
        return singles[0][0] if singles else None

    if game.consecutive_passes > 0 and game.last_played is not None:
        game.dialogues.append((player_id, "说你弱你就弱啦！"))
    return candidates[0][0]
