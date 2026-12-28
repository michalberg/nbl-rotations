"""Download game data from FIBA LiveStats API with local caching."""

import json
import os
from pathlib import Path

import requests

LIVESTATS_URL = "https://www.fibalivestats.com/data/{game_id}/data.json"
CACHE_DIR = Path(__file__).parent.parent / "cache"


def fetch_game(game_id: str) -> dict:
    """Fetch game data, using cache if available."""
    CACHE_DIR.mkdir(exist_ok=True)
    cache_path = CACHE_DIR / f"{game_id}.json"

    if cache_path.exists():
        with open(cache_path) as f:
            return json.load(f)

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
