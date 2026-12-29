"""Get finished games from the nbl.basketball schedule and FIBA LiveStats."""

import json
import re
import time
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import requests

from .fetcher import fetch_game, fetch_if_finished, is_complete

# nbl.basketball returns 403 to GitHub runners, so a Czech hosting downloads the
# schedule for us (hosting/nbl-rozpis.php)
SCHEDULE_URL = "https://michalberg.savana-hosting.cz/nbl-rozpis.php"
# Game IDs are published about two weeks ahead, so a short outage does no harm
MAX_SCHEDULE_AGE = timedelta(days=4)
PRAGUE = ZoneInfo("Europe/Prague")
SCHEDULE_JSON = Path(__file__).parent.parent / "schedule.json"
ATTEMPTS = 3
GAMES_JSON = Path(__file__).parent.parent / "games.json"
GAME_DATA_DIR = Path(__file__).parent.parent / "docs" / "data" / "web" / "zapasy"
# How long to keep asking LiveStats for the rest of a game that broke off
RETRY_WINDOW = timedelta(days=14)


def fetch_schedule() -> list[dict]:
    """Return the schedule: game_id, date, time, teams, and score once finished.

    Falls back to the copy saved in the repository when the hosting is unreachable.
    """
    saved = None
    if SCHEDULE_JSON.exists():
        with open(SCHEDULE_JSON) as f:
            saved = json.load(f)

    try:
        data = _download_schedule()
        error = data["chyba"]
    except (requests.RequestException, ValueError, KeyError, TypeError) as e:
        if saved is None:
            raise
        data, error = saved, f"{type(e).__name__}: {e}"

    age = datetime.now().timestamp() - data["stazeno"]
    if age > MAX_SCHEDULE_AGE.total_seconds():
        raise RuntimeError(f"Schedule is {age / 86400:.0f} days old, last error: {error}")
    if error:
        print(f"  Warning: using a schedule {age / 3600:.0f} h old, last error: {error}")

    # Without changes save once a day only, every save means a commit and a deployment
    if (saved is None or data["zapasy"] != saved["zapasy"]
            or data["stazeno"] - saved["stazeno"] > 86400):
        with open(SCHEDULE_JSON, "w") as f:
            json.dump({"stazeno": data["stazeno"], "zapasy": data["zapasy"]}, f,
                      indent=1, ensure_ascii=False)
    return data["zapasy"]


def _download_schedule() -> dict:
    """Download and validate the schedule; the hosting sometimes does not answer GitHub."""
    for attempt in range(1, ATTEMPTS + 1):
        try:
            resp = requests.get(SCHEDULE_URL, timeout=(15, 60))
            resp.raise_for_status()
            break
        except requests.RequestException as e:
            print(f"  Schedule attempt {attempt}/{ATTEMPTS} failed: {type(e).__name__}")
            if attempt == ATTEMPTS:
                raise
            time.sleep(10)
    data = resp.json()
    for g in data["zapasy"]:
        _validate(g)
    return data


def _validate(g: dict) -> None:
    """Schedule values end up in unescaped HTML, so accept only clean ones."""
    ok = (
        re.fullmatch(r"[0-9]+", g["game_id"])
        and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", g["date"])
        and re.fullmatch(r"[0-9]{2}:[0-9]{2}", g["time"])
        and all(re.fullmatch(r"[\w .,\-]{2,60}", g[t]) for t in ("team1", "team2"))
        and all(type(g[s]) is int for s in ("score1", "score2") if s in g)
        and re.fullmatch(r"[0-9a-f-]{36}", g.get("tvcom") or "0" * 36)
        and re.fullmatch(r"[0-9]+", g.get("liga") or "0")
    )
    if not ok:
        raise ValueError(f"Unexpected value in schedule: {g!r}")


def find_finished_games(schedule: list[dict], known_ids: set[str]) -> list[dict]:
    """Return finished games not in known_ids, in the games.json format."""
    now = datetime.now(PRAGUE)
    games = []
    for g in schedule:
        if g["game_id"] in known_ids:
            continue
        if "score1" in g and "score2" in g:
            score = (g["score1"], g["score2"])
        else:
            # The schedule is refreshed only every few hours, LiveStats knows sooner
            start = datetime.fromisoformat(f"{g['date']}T{g['time']}").replace(tzinfo=PRAGUE)
            if start > now:
                continue
            raw = fetch_if_finished(g["game_id"])
            if raw is None:
                continue
            score = (int(raw["tm"]["1"]["score"]), int(raw["tm"]["2"]["score"]))
        games.append({
            "game_id": g["game_id"],
            "date": g["date"],
            "team1": g["team1"],
            "team2": g["team2"],
            "score1": score[0],
            "score2": score[1],
            **({"tvcom": g["tvcom"]} if g.get("tvcom") else {}),
        })
    return games


def find_repaired_games(games: list[dict]) -> list[dict]:
    """Return recent games published as incomplete whose data are complete by now."""
    oldest = (datetime.now(PRAGUE) - RETRY_WINDOW).date().isoformat()
    repaired = []
    for g in games:
        path = GAME_DATA_DIR / f"{g['game_id']}.js"
        if g["date"] < oldest or not path.exists():
            continue
        if '"incomplete":' not in path.read_text(encoding="utf-8"):
            continue
        try:
            raw = fetch_game(g["game_id"])
        except requests.HTTPError as e:
            if e.response.status_code not in (403, 404):
                raise
            continue  # LiveStats still does not have the game
        if is_complete(raw):
            repaired.append(g)
    return repaired


def load_schedule_json() -> list[dict]:
    """Load the saved schedule, return empty list if not found."""
    if not SCHEDULE_JSON.exists():
        return []
    with open(SCHEDULE_JSON) as f:
        return json.load(f)["zapasy"]


def load_games_json() -> list[dict]:
    """Load existing games.json, return empty list if not found."""
    if not GAMES_JSON.exists():
        return []
    with open(GAMES_JSON) as f:
        return json.load(f)


def save_games_json(games: list[dict]):
    """Save games list to games.json."""
    with open(GAMES_JSON, "w") as f:
        json.dump(games, f, indent=2, ensure_ascii=False)


def update_games(scraped: list[dict]) -> list[dict]:
    """Merge scraped games into games.json. Returns list of newly added games."""
    existing = load_games_json()
    existing_ids = {g["game_id"] for g in existing}

    new_games = [g for g in scraped if g["game_id"] not in existing_ids]
    if new_games:
        existing.extend(new_games)
        save_games_json(existing)

    return new_games
