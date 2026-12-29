"""Download game data from FIBA LiveStats API with local caching."""

import json
import os
from pathlib import Path

import requests

LIVESTATS_URL = "https://www.fibalivestats.com/data/{game_id}/data.json"
CACHE_DIR = Path(__file__).parent.parent / "cache"
PUBLISHED_DIR = Path(__file__).parent.parent / "docs" / "data" / "web" / "zapasy"
REGULATION_SECONDS = 4 * 600


def last_event(raw: dict) -> dict | None:
    """Return the latest play-by-play event: elapsed seconds, period, clock, score."""
    last = None
    for e in raw.get("pbp", []):
        minutes, seconds = e["gt"].split(":")
        left = int(minutes) * 60 + int(seconds)
        # LiveStats numbers overtimes from 1 again
        if e.get("periodType") == "OVERTIME":
            elapsed = REGULATION_SECONDS + 300 - left
        else:
            elapsed = e["period"] * 600 - left
        key = (elapsed, e.get("actionNumber", 0))
        if last is None or key > last["key"]:
            last = {"key": key, "elapsed": elapsed, "period": e["period"], "clock": e["gt"]}
    return last


def is_complete(raw: dict) -> bool:
    """False if the LiveStats feed broke off before the end of regulation."""
    last = last_event(raw)
    return last is not None and last["elapsed"] >= REGULATION_SECONDS


# Clubs that LiveStats writes differently during one season, usually after a change of sponsor.
# One spelling per season keeps their games together.
TEAM_NAMES = {
    "2017-18": {"Tuři Svitavy": "DEKSTONE Tuři Svitavy", "BK KVIS Pardubice": "BK JIP Pardubice",
                "ERA Basketball Nymburk": "ČEZ Basketball Nymburk", "BK ARMEX ENERGY Děčín": "BK ARMEX Děčín",
                "Basket Brno": "mmcité+ Brno",
                "Fio banka J. Hradec": "Basket Fio banka Jindřichův Hradec"},
    "2018-19": {n: "egoé Basket Brno" for n in (
                    "egoé BASKET Brno", "mmcité+ Brno", "EGOÉ Basket Brno", "Egoe Basket Brno",
                    "Egoé Basket Brno", "EGOÉ Brno")} | {"Královští sokoli": "Kingspan Královští sokoli"},
    "2019-20": {"ERA Basketball Nymburk": "ČEZ Basketball Nymburk"},
    "2020-21": {"mmcité1 Basket Brno": "Basket Brno", "ČEZ Basketball Nymburk": "ERA Basketball Nymburk",
                "Kingspan Královští sokoli": "Královští sokoli"},
    "2021-22": {"BK JIP Pardubice": "BK Pardubice"},
}


# Two players of the same name in the league, told apart by the year of birth:
# {(first name, family name): {year of birth: {season: part of the team name}}}
NAMESAKES = {
    ("Filip", "Novotný"): {
        1999: {"2017-18": "Nymburk", "2018-19": ("Nymburk", "Kolín"), "2019-20": "Brno",
               "2020-21": "Kolín", "2021-22": "Kolín", "2022-23": "Kolín", "2023-24": "Kolín",
               "2024-25": "Pardubice"},
        2000: {"2021-22": "Hradec", "2022-23": "Pardubice", "2023-24": "Písek", "2024-25": "Písek"},
    },
}


def tell_namesakes_apart(team: dict, season: str) -> None:
    """Add the year of birth to the family name of players who share their name."""
    for player in team.get("pl", {}).values():
        years = NAMESAKES.get((player.get("firstName"), player.get("familyName")), {})
        for year, clubs in years.items():
            club = clubs.get(season, ())
            if any(c in team["name"] for c in ((club,) if isinstance(club, str) else club)):
                player["familyName"] += f" ({year})"
                break


def number_events(pbp: list[dict]) -> None:
    """Add what LiveStats did not record before 2019/20: event numbers and links of assists.

    Those feeds list the events from the last to the first one, an assist follows the
    basket or free throw it belongs to.
    """
    events = pbp[::-1]
    for number, e in enumerate(events, 1):
        e["actionNumber"] = number
        if e["actionType"] != "assist":
            continue
        for shot in reversed(events[max(0, number - 5):number - 1]):
            if (shot["tno"] == e["tno"] and shot["success"]
                    and shot["actionType"] in ("2pt", "3pt", "freethrow")):
                e["previousAction"] = shot["actionNumber"]
                break


def _published(game_id: str) -> bool:
    """Whether the web already has full data of the game, which a refused request must not wipe out."""
    path = PUBLISHED_DIR / f"{game_id}.js"
    return path.exists() and '"incomplete":' not in path.read_text(encoding="utf-8")


def load_raw(meta: dict, season: str) -> dict:
    """Game data with unified team names. Games LiveStats does not have come without events."""
    try:
        raw = fetch_game(meta["game_id"])
    except requests.HTTPError as e:
        if e.response.status_code not in (403, 404) or _published(meta["game_id"]):
            raise
        raw = {"tm": {t: {"name": meta[f"team{t}"], "score": 0, "pl": {}} for t in ("1", "2")}, "pbp": []}
    if raw["pbp"] and "actionNumber" not in raw["pbp"][0]:
        number_events(raw["pbp"])
    for team in (raw["tm"]["1"], raw["tm"]["2"]):
        name = " ".join(team["name"].split())
        if name in TEAM_NAMES.get(season, {}):
            team["name"] = TEAM_NAMES[season][name]
        tell_namesakes_apart(team, season)
    return raw


def fetch_game(game_id: str) -> dict:
    """Fetch game data, using cache if it holds a complete game."""
    CACHE_DIR.mkdir(exist_ok=True)
    cache_path = CACHE_DIR / f"{game_id}.json"

    if cache_path.exists():
        with open(cache_path) as f:
            cached = json.load(f)
        if is_complete(cached):
            return cached

    url = LIVESTATS_URL.format(game_id=game_id)
    resp = requests.get(url, timeout=30)
    resp.raise_for_status()
    data = resp.json()

    with open(cache_path, "w") as f:
        json.dump(data, f)

    return data


def fetch_if_finished(game_id: str) -> dict | None:
    """Fetch game data, or None if the game has not ended. Caches only finished games."""
    resp = requests.get(LIVESTATS_URL.format(game_id=game_id), timeout=30)
    if resp.status_code in (403, 404):  # no data before the game starts
        return None
    resp.raise_for_status()
    data = resp.json()
    if not any(e.get("actionType") == "game" and e.get("subType") == "end"
               for e in data.get("pbp", [])):
        return None

    CACHE_DIR.mkdir(exist_ok=True)
    with open(CACHE_DIR / f"{game_id}.json", "w") as f:
        json.dump(data, f)
    return data


def load_game_ids(filepath: str) -> list[str]:
    """Read game IDs from a text file (one per line)."""
    ids = []
    with open(filepath) as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#"):
                ids.append(line)
    return ids
