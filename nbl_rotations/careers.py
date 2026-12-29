"""Career totals from before 2017/18, which LiveStats does not cover, from player pages on nbl.basketball.

Milestones ("1000 points in the league") need them. The numbers never change, so they are
downloaded by hand (`main.py --careers`) and kept in data/careers.json; nbl.basketball
does not answer GitHub runners anyway.
"""

import html
import json
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests

from .archive import FIRST_YEAR
from .generator import player_key

SITE = "https://nbl.basketball"
CAREERS_JSON = Path(__file__).parent.parent / "data" / "careers.json"
PLAYERS = Path(__file__).parent.parent / "docs" / "data" / "web" / "hraci"
WORKERS = 3
# Column in the table of games -> our statistic; "3B" is "made/attempted"
COLUMNS = {"B": "pts", "DC": "reb", "AS": "ast", "3B": "fg3m", "M+": "stl", "BL": "blk"}
# Players whose name on nbl.basketball differs from LiveStats
NAMES = {"onyinyechi-brown-eyisi": "eyisi-onyinyechi-brown"}
RECORDS = {"Body": "pts", "Doskoky celkem": "reb", "Asistence": "ast", "3B body": "fg3m"}


def load_careers() -> dict:
    """player_key -> {id, name, seasons, games, pts, reb, ast, fg3m, stl, blk, max: {stat: [value, date]}, official_games,
    gaps: [{date, pts, ...}] games since 2017/18 missing in LiveStats}"""
    return json.loads(CAREERS_JSON.read_text()) if CAREERS_JSON.exists() else {}


def _get(path: str, **params) -> str:
    resp = requests.get(f"{SITE}{path}", params=params, timeout=30, headers={"User-Agent": "Mozilla/5.0"})
    resp.raise_for_status()
    return resp.text


def _text(fragment: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", fragment))).strip()


def _tables(page: str) -> list[list[list[str]]]:
    return [[[_text(c) for c in re.findall(r"(?s)<t[hd][^>]*>(.*?)</t[hd]>", row)]
             for row in re.findall(r"(?s)<tr.*?</tr>", table)]
            for table in re.findall(r"(?s)<table.*?</table>", page)]


def _iso(day: str) -> str:
    d, m, y = re.findall(r"\d+", day)
    return f"{y}-{int(m):02d}-{int(d):02d}"


def _rosters() -> dict[str, str]:
    """Ids of players on the current team pages."""
    teams = sorted(set(re.findall(r"/tym/([a-z0-9-]+)", _get("/tymy"))))
    with ThreadPoolExecutor(WORKERS) as pool:
        pages = list(pool.map(lambda t: _get(f"/tym/{t}"), teams))
    return sorted({i for p in pages for i in re.findall(r"/hrac/(\d+)", p)})


def fetch_career(player_id: str) -> dict:
    page = _get(f"/hrac/{player_id}")
    name = _text(re.search(r"(?s)<title>(.*?)</title>", page)[1]).split("|")[0].strip()
    games = re.search(r"Zápasy v lize\s+(\d+)", _text(page))
    career = {"id": player_id, "name": name, "official_games": int(games[1]) if games else 0,
              "games": 0, **dict.fromkeys(COLUMNS.values(), 0), "max": {}}
    # Links to the table of games of each season and phase, without relegation games
    phases: dict[int, list[str]] = {}
    for year, phase, label in re.findall(r'(?s)href="\?y=(\d{4})&(?:amp;)?p1\[\]=(\d+)#tab-pane-two">(.*?)</a>', page):
        if int(year) < FIRST_YEAR and "bará" not in label.lower():
            phases.setdefault(int(year), []).append(phase)
    seasons = next(t for t in _tables(page) if t and t[0][:3] == ["Sezona", "Tým", "Zápasy"])
    career["seasons"] = sorted(phases)
    for year, ids in phases.items():
        found = False
        for phase in sorted(set(ids)):
            detail = _get(f"/hrac/{player_id}", y=year, **{"p1[]": phase})
            table = next(t for t in _tables(detail) if t and t[0][:2] == ["Datum", "Fáze sezóny"])
            total = next((r for r in table if r[0] == "Celkem"), None)
            if not total or not total[2].isdigit():
                continue
            found = True
            career["games"] += int(total[2])
            for column, stat in COLUMNS.items():
                career[stat] += int(total[table[0].index(column)].split("/")[0] or 0)
        # 2006/07 has only averages; with a handful of games they give the exact totals
        for row in seasons[1:] if not found else ():
            if row[0].startswith(str(year)) and "bará" not in row[0].lower() and row[2].isdigit():
                career["games"] += int(row[2])
                for column, stat in COLUMNS.items():
                    career[stat] += round(float(row[seasons[0].index(column)].split("/")[0]) * int(row[2]))
    for table in _tables(page):
        if table and table[0][:4] == ["Rekord", "Hodnota rekordu", "Soupeř", "Datum"]:
            career["max"] = {RECORDS[r[0]]: [int(r[1]), _iso(r[3])] for r in table if r[0] in RECORDS and r[1].isdigit()}
    return career


def _our_games() -> dict[str, dict[str, set[str]]]:
    """player_key -> season start -> dates of the games he played according to our data."""
    ours: dict[str, dict[str, set[str]]] = {}
    for path in PLAYERS.glob("*/*.js"):
        profile = json.loads(path.read_text()[len("vykresli("):-1])
        seasons = ours.setdefault(player_key(profile["jm"], ""), {})
        seasons.setdefault(profile["s"][:4], set()).update(g["d"] for g in profile["hry"] if not g.get("dnp"))
    return ours


def fetch_gaps(player_id: str, ours: dict[str, set[str]]) -> list[dict]:
    """Games the league counts but LiveStats lacks or has only a part of, with their statistics."""
    seasons = next(t for t in _tables(_get(f"/hrac/{player_id}")) if t and t[0][:3] == ["Sezona", "Tým", "Zápasy"])
    official: dict[str, int] = {}
    for row in seasons[1:]:
        year = row[0][:4]
        if year.isdigit() and int(year) >= FIRST_YEAR and "bará" not in row[0].lower() and row[2].isdigit():
            official[year] = official.get(year, 0) + int(row[2])
    gaps = []
    for year, count in official.items():
        if count == len(ours.get(year, ())):
            continue
        table = next(t for t in _tables(_get(f"/hrac/{player_id}", y=year)) if t and t[0][:2] == ["Datum", "Fáze sezóny"])
        for row in table[1:]:
            if not re.match(r"\d+\. \d+\. \d{4}$", row[0]) or "bará" in row[1].lower():
                continue
            day = _iso(row[0])
            if day not in ours.get(year, ()):
                gaps.append({"date": day, **{stat: int(row[table[0].index(column)].split("/")[0] or 0)
                                             for column, stat in COLUMNS.items()}})
    return sorted(gaps, key=lambda g: g["date"])


def update_careers() -> None:
    known = load_careers()
    done = {c["id"] for c in known.values()}
    missing = [i for i in _rosters() if i not in done]
    print(f"  {len(missing)} new players")
    with ThreadPoolExecutor(WORKERS) as pool:
        for career in pool.map(fetch_career, missing):
            key = player_key(career["name"], "")
            known[NAMES.get(key, key)] = career
    ours = _our_games()
    with ThreadPoolExecutor(WORKERS) as pool:
        gaps = pool.map(lambda k: fetch_gaps(known[k]["id"], ours.get(k, {})), known)
        for career, missing_games in zip(known.values(), gaps):
            career["gaps"] = missing_games
    CAREERS_JSON.write_text(json.dumps(dict(sorted(known.items())), ensure_ascii=False, indent=1))
