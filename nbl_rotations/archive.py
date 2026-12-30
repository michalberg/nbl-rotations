"""Finished games of past seasons from the nbl.basketball archive.

The archive reaches back to 1998/99, but links to FIBA LiveStats, which this site is
built on, are complete only since 2017/18.
"""

import html
import json
import re
from pathlib import Path

import requests

from .generator import is_league_game
from .scraper import load_games_json, save_games_json

ARCHIVE_URL = "https://nbl.basketball/zapasy"
FIRST_YEAR = 2017
OLDEST_YEAR = 1998
OLD_RESULTS_JSON = Path(__file__).parent.parent / "data" / "old_results.json"


def _download(year: int) -> str:
    resp = requests.get(ARCHIVE_URL, params={"y": year, "d_od": "", "d_do": "", "k": 0},
                        headers={"User-Agent": "Mozilla/5.0"}, timeout=60)
    resp.raise_for_status()
    return resp.text


def fetch_season(year: int) -> list[dict]:
    """Games of the season starting in `year`, in the games.json format."""
    return parse_schedule(_download(year))


def _text(fragment: str) -> str:
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", fragment)).split())


def parse_schedule(page: str, livestats: bool = True) -> list[dict]:
    """Rows of the schedule table that have a final score and, unless livestats=False, a LiveStats link."""
    games = []
    for row in re.findall(r"<tr>.*?</tr>", page, re.S):
        cells = re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)
        date = re.search(r'data-sort="(\d{4}-\d\d-\d\d)-', row)
        game_id = re.search(r"fibalivestats\.com/(?:webcast|u)/\w+/(\d+)", row)
        if len(cells) < 7 or not date or livestats and not game_id:
            continue
        teams = [_text(t) for t in re.findall(r'<div class="(?:font-weight-bold)?">([^<]+)</div>', cells[3])]
        score = _text(cells[4]).split()
        if len(teams) != 2 or len(score) != 2 or not all(s.isdigit() for s in score):
            continue
        game = {
            "game_id": game_id[1] if game_id else "", "date": date[1], "team1": teams[0], "team2": teams[1],
            "score1": int(score[0]), "score2": int(score[1]), "phase": _text(cells[6]),
        }
        video = re.search(r"embed\.tvcom\.cz/([0-9a-f-]{36})", row)
        if video:
            game["tvcom"] = video[1]
        games.append(game)
    return games


def add_seasons(first: int, last: int) -> list[dict]:
    """Merge archived seasons into games.json, oldest first. Returns newly added games."""
    if first < FIRST_YEAR:
        raise ValueError(f"LiveStats data are available only since {FIRST_YEAR}")
    known = load_games_json()
    by_id = {g["game_id"]: g for g in known}
    added = []
    for year in range(first, last + 1):
        # Relegation games against second-league teams (baráž) do not belong to the league
        season = [g for g in fetch_season(year) if is_league_game(g)]
        for g in season:
            if g["game_id"] in by_id:
                # Known games only learn the phase and the video
                by_id[g["game_id"]].update({k: g[k] for k in ("phase", "tvcom") if k in g})
            else:
                by_id[g["game_id"]] = g
                added.append(g)
        print(f"  {year}/{(year + 1) % 100:02d}: {len(season)} games")
    save_games_json(sorted(by_id.values(), key=lambda g: g["date"]))
    return added


def load_old_results() -> list[list]:
    """[date, home team, away team, home score, away score] of games before 2017/18, oldest first"""
    return json.loads(OLD_RESULTS_JSON.read_text(encoding="utf-8")) if OLD_RESULTS_JSON.exists() else []


def update_old_results() -> int:
    """Save results from before LiveStats, for head-to-head records. They never change."""
    rows = []
    for year in range(OLDEST_YEAR, FIRST_YEAR):
        season = [g for g in parse_schedule(_download(year), livestats=False)
                  if is_league_game(g) and g["score1"] + g["score2"]]
        if len(season) < 100:
            raise ValueError(f"Only {len(season)} games in the archive of {year}")
        rows += [[g["date"], g["team1"], g["team2"], g["score1"], g["score2"]] for g in season]
        print(f"  {year}/{(year + 1) % 100:02d}: {len(season)} games")
    rows.sort()
    OLD_RESULTS_JSON.write_text("[\n" + ",\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n]\n",
                                encoding="utf-8")
    return len(rows)
