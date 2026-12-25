"""Previous-season data for the season comparison switch."""

from pathlib import Path

from .stats import (
    _TEAM_STAT_KEYS, compute_player_season_stats, load_season_log, merge_transfers,
)

# Teams that continue under another name: {season: {slug: slug in the previous season}}.
# Teams that kept their name are matched automatically.
TEAM_PREDECESSORS = {
    "2026-27": {"sk-slavia-praha-era-nbk": "era-basketball-nymburk"},
}

_PLAYER_KEYS = [
    "gp", "minPerGame", "ptsPerGame", "rebPerGame", "orebPerGame", "drebPerGame",
    "astPerGame", "stlPerGame", "blkPerGame", "tovPerGame", "pfPerGame", "pfdPerGame",
    "plusMinusPerGame", "fg2PerGame", "fg3PerGame", "ftPerGame", "ftmPerGame",
    "fgPct", "fg2Pct", "fg3Pct", "ftPct", "tsPct", "efgPct", "usagePct", "per",
    "h1PerGame", "h2PerGame", "q1PerGame", "q2PerGame", "q3PerGame", "q4PerGame",
    "fga", "fg2a", "fg3a", "fta",  # attempts, to skip percentages of nothing
]
_GAME_KEYS = [
    "date", "team", "minutes_seconds", "plus_minus",
    "pts", "reb", "oreb", "dreb", "ast", "stl", "blk", "tov", "pf", "pfd",
    "fgm", "fga", "fg2m", "fg2a", "fg3m", "fg3a", "ftm", "fta", "q1", "q2", "q3", "q4",
]


def _name_key(first: str, family: str) -> str:
    from .generator import _slugify
    return _slugify(f"{first} {family}")


class PreviousSeason:
    """Data of the season before `season`, or falsy when there is none."""

    def __init__(self, season: str, last_date: str, docs_path: Path):
        self.season = self.cutoff = ""
        self._teams: dict = {}
        self._players: dict = {}
        self._predecessors = TEAM_PREDECESSORS.get(season, {})
        if not season[:4].isdigit() or not last_date:
            return
        year = int(season[:4])
        prev = f"{year - 1}-{str(year)[-2:]}"
        log = load_season_log(docs_path, prev)
        if not log["players"]:
            return
        self.season = prev
        # "Same date" last year; ISO dates compare as strings
        self.cutoff = f"{int(last_date[:4]) - 1}{last_date[4:]}"
        self._teams = log["teams"]
        self._players = {_name_key(p["firstName"], p["familyName"]): p
                         for p in merge_transfers(log["players"]).values()}

    def __bool__(self) -> bool:
        return bool(self.season)

    def _meta(self) -> dict:
        return {"season": self.season, "cutoff": self.cutoff}

    def for_teams(self, slugs) -> dict | None:
        """Game logs of the given teams' previous season, keyed by current slug."""
        if not self:
            return None
        keys = ["date"] + [p + k for p in ("", "opp_") for k in _TEAM_STAT_KEYS]
        teams = {}
        for slug in slugs:
            team = self._teams.get(self._predecessors.get(slug, slug))
            if team:
                games = sorted(team["games"], key=lambda g: g["date"])
                teams[slug] = {"name": team["name"],
                               "games": [{k: g.get(k, 0) for k in keys} for g in games]}
        return {**self._meta(), "teams": teams}

    def for_players(self, players: dict) -> dict | None:
        """Stats for the full season and up to the same date, keyed by current slug."""
        if not self:
            return None
        out = {}
        for slug, pdata in players.items():
            prev = self._players.get(_name_key(pdata["firstName"], pdata["familyName"]))
            if not prev:
                continue
            entry = {}
            to_date = [g for g in prev["games"] if g["date"] <= self.cutoff]
            for mode, games in (("full", prev["games"]), ("date", to_date)):
                stats = compute_player_season_stats(slug, {**prev, "games": games})
                if stats["gp"]:
                    entry[mode] = {k: stats[k] for k in _PLAYER_KEYS}
            if entry:
                out[slug] = {"teams": prev["teams"], **entry}
        return {**self._meta(), "players": out}

    def for_player(self, first: str, family: str) -> dict | None:
        """Games played by one player last season."""
        if not self:
            return None
        prev = self._players.get(_name_key(first, family), {"games": []})
        games = [{k: g.get(k, 0) for k in _GAME_KEYS}
                 for g in prev["games"] if not g.get("isDNP")]
        return {**self._meta(), "games": games}
