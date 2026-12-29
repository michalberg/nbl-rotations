"""Previous-season data for the season comparison switch."""

from .stats import (
    _TEAM_STAT_KEYS, compute_player_season_stats, compute_team_season_stats, load_season_log, merge_transfers,
)

# Teams that continue under another name: {season: {slug: slug in the previous season}}.
# Teams that kept their name are matched automatically.
TEAM_PREDECESSORS = {
    "2018-19": {"egoe-basket-brno": "mmcite-brno"},
    "2019-20": {"mmcite1-basket-brno": "egoe-basket-brno"},
    "2020-21": {"basket-brno": "mmcite1-basket-brno", "kralovsti-sokoli": "kingspan-kralovsti-sokoli",
                "era-basketball-nymburk": "cez-basketball-nymburk"},
    "2021-22": {"bk-redstone-olomoucko": "bk-olomoucko", "bk-pardubice": "bk-jip-pardubice"},
    "2022-23": {"bk-kvis-pardubice": "bk-pardubice"},
    "2024-25": {"bk-olomoucko": "bk-redstone-olomoucko", "bk-armex-energy-decin": "bk-armex-decin"},
    "2025-26": {"pumpa-basket-brno": "basket-brno"},
    "2026-27": {"sk-slavia-praha-era-nbk": "era-basketball-nymburk"},
}

_PLAYER_KEYS = [
    "gp", "minPerGame", "ptsPerGame", "rebPerGame", "orebPerGame", "drebPerGame",
    "astPerGame", "stlPerGame", "blkPerGame", "tovPerGame", "pfPerGame", "pfdPerGame",
    "plusMinusPerGame", "fg2PerGame", "fg3PerGame", "ftPerGame", "ftmPerGame",
    "fgPct", "fg2Pct", "fg3Pct", "ftPct", "tsPct", "efgPct", "usagePct", "per",
    "h1PerGame", "h2PerGame", "q1PerGame", "q2PerGame", "q3PerGame", "q4PerGame",
    "fga", "fg2a", "fg3a", "fta",  # attempts, to skip percentages of nothing
    "totalMinutes", "pts", "reb", "ast",  # for per-36 rates
]
_GAME_KEYS = [
    "date", "team", "minutes_seconds", "plus_minus",
    "pts", "reb", "oreb", "dreb", "ast", "stl", "blk", "tov", "pf", "pfd",
    "fgm", "fga", "fg2m", "fg2a", "fg3m", "fg3a", "ftm", "fta", "q1", "q2", "q3", "q4",
]


def previous_season(season: str) -> str:
    """"2026-27" -> "2025-26"; empty for an unknown season."""
    if not season[:4].isdigit():
        return ""
    year = int(season[:4])
    return f"{year - 1}-{str(year)[-2:]}"


class PreviousSeason:
    """Data of the season before `season`, or falsy when there is none."""

    def __init__(self, season: str, last_date: str):
        self.season = self.cutoff = ""
        self._teams: dict = {}
        self._players: dict = {}
        self._predecessors = TEAM_PREDECESSORS.get(season, {})
        from .generator import player_key
        self._key = player_key
        prev = previous_season(season)
        if not prev or not last_date:
            return
        log = load_season_log(prev)
        if not log["players"]:
            return
        self.season = prev
        # "Same date" last year; ISO dates compare as strings
        self.cutoff = f"{int(last_date[:4]) - 1}{last_date[4:]}"
        self._teams = log["teams"]
        self._players = {player_key(p["firstName"], p["familyName"]): p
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
            prev = self._players.get(self._key(pdata["firstName"], pdata["familyName"]))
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
        prev = self._players.get(self._key(first, family), {"games": []})
        games = [{k: g.get(k, 0) for k in _GAME_KEYS}
                 for g in prev["games"] if not g.get("isDNP")]
        return {**self._meta(), "games": games}

    def comparison(self, players: dict, teams: dict) -> dict:
        """Both seasons side by side, for players and teams present in both."""
        from .generator import _slugify

        prev_players = self.for_players(players)["players"]
        out_players = []
        for slug, prev in prev_players.items():
            stats = compute_player_season_stats(slug, players[slug])
            if not stats["gp"]:
                continue
            left, joined = prev["teams"][-1], players[slug]["teams"][0]
            joined_slug = _slugify(joined)
            out_players.append({
                "slug": slug,
                "name": f"{players[slug]['firstName']} {players[slug]['familyName']}",
                "teams": players[slug]["teams"],
                "from": left,
                # A renamed club is not a move
                "moved": self._predecessors.get(joined_slug, joined_slug) != _slugify(left),
                "cur": {k: stats[k] for k in _PLAYER_KEYS},
                "full": prev.get("full"), "date": prev.get("date"),
            })

        keys = ("gp", "wins", "ortg", "drtg", "netRtg",
                "fgPct", "fg2Pct", "fg3Pct", "ftPct", "tsPct")
        out_teams = []
        for slug, team in teams.items():
            prev = self._teams.get(self._predecessors.get(slug, slug))
            if not prev:
                continue
            entry = {"name": team["name"], "prevName": prev["name"],
                     "returning": self._returning_share(players, team["name"], prev["name"])}
            to_date = {k: [g for g in prev.get(k, []) if g["date"] <= self.cutoff]
                       for k in ("games", "resultsOnly")}
            for mode, data in (("cur", team), ("full", prev), ("date", to_date)):
                stats = compute_team_season_stats(slug, data)
                entry[mode] = {k: stats[k] for k in keys} if stats["gp"] else None
            out_teams.append(entry)
        return {**self._meta(), "players": out_players, "teams": out_teams}

    def _returning_share(self, players: dict, team: str, prev_team: str) -> int:
        """Percentage of the team's minutes played by last season's players of the club."""
        total = returning = 0
        for pdata in players.values():
            seconds = sum(g["minutes_seconds"] for g in pdata["games"]
                          if g["team"] == team and not g["isDNP"])
            total += seconds
            prev = self._players.get(self._key(pdata["firstName"], pdata["familyName"]))
            if prev and any(g["team"] == prev_team and not g["isDNP"] for g in prev["games"]):
                returning += seconds
        return round(100 * returning / total) if total else 0
