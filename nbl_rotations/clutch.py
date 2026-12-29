"""Clutch time: the last minutes of a close game.

The last 5 minutes of the 4th quarter and all of overtime, as long as the margin
is 5 points or less. Shorter stretches than MIN_SECONDS in total are ignored.
"""

from collections import Counter

from .parser import GameData, parse_time_to_seconds
from .rotations import events_in_play_order
from .rotations import _period_end_seconds

LAST_SECONDS = 300
MAX_MARGIN = 5
MIN_SECONDS = 30


def compute_clutch(game: GameData) -> tuple[dict, dict, set] | None:
    """Return (summary, players, action numbers played in clutch time).

    players maps (team number, shirt number) to [seconds, plus-minus]. Every action
    is judged by the score before it.
    """
    ends = {p: _period_end_seconds(p) for p in range(4, game.num_periods + 1)}
    # Substitutions come as separate in and out events, sometimes with a free throw
    # between them, so a new lineup counts only once it has five players again
    raw = {t: {p.shirt_number for p in game.players if p.team_number == t and p.is_starter}
           for t in (1, 2)}
    court = {t: set(raw[t]) for t in (1, 2)}
    score, last = (0, 0), 0.0
    windows, start, actions = [], None, set()
    seconds, plus_minus = Counter(), Counter()

    for e in events_in_play_order(game):
        t = parse_time_to_seconds(e.game_time, e.period)
        close = abs(score[0] - score[1]) <= MAX_MARGIN
        for period, end in ends.items():
            a, b = max(last, end - LAST_SECONDS), min(t, end)
            if b <= a or not close:
                continue
            if windows and windows[-1][1] == a:
                windows[-1][1] = b
            else:
                windows.append([a, b])
            start = start or {"score1": score[0], "score2": score[1]}
            for team in (1, 2):
                for shirt in court[team]:
                    seconds[team, shirt] += b - a
        last = max(last, t)

        end = ends.get(e.period)
        clutch = close and end is not None and t >= end - LAST_SECONDS
        if clutch:
            actions.add(e.action_number)
        if e.action_type == "substitution" and e.team_number in raw:
            if e.sub_type == "in":
                raw[e.team_number].add(e.shirt_number)
            else:
                raw[e.team_number].discard(e.shirt_number)
            if len(raw[e.team_number]) == 5:
                court[e.team_number] = set(raw[e.team_number])
        # Late corrections come with an older, lower score
        if e.score1 >= score[0] and e.score2 >= score[1]:
            delta = (e.score1 - score[0]) - (e.score2 - score[1])
            score = (e.score1, e.score2)
            if clutch and delta:
                for shirt in court[1]:
                    plus_minus[1, shirt] += delta
                for shirt in court[2]:
                    plus_minus[2, shirt] -= delta

    total = sum(b - a for a, b in windows)
    if total < MIN_SECONDS:
        return None
    players = {k: [round(seconds[k]), plus_minus[k]] for k in seconds.keys() | plus_minus.keys()}
    return {"seconds": round(total), "start": start, "windows": windows}, players, actions
