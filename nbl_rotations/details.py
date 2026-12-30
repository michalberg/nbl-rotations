"""Hall, attendance, referees and coaches of every game, kept in data/details.json.

Coaches come from FIBA LiveStats. Referees, commissioner, hall and attendance come from
game pages on nbl.basketball: LiveStats has no hall and its referees are typed by hand
("Salvetr" is there in eight spellings). LiveStats fills them in until the league page
is known, with names matched to the known ones.
"""

import difflib
import html
import json
import re
import unicodedata
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

import requests

from .scraper import SCHEDULE_URL

SITE = "https://nbl.basketball"
DETAILS_JSON = Path(__file__).parent.parent / "data" / "details.json"
HISTORY_JSON = DETAILS_JSON.with_name("history.json")
WORKERS = 3


def load_details() -> dict:
    """game_id -> {hall, attendance, referees: [1st, 2nd, 3rd], commissioner, coaches: [home, away], assistants, league}

    `league` marks games whose page on nbl.basketball has been read.
    """
    return json.loads(DETAILS_JSON.read_text()) if DETAILS_JSON.exists() else {}


def save_details(details: dict) -> None:
    rows = (f"{json.dumps(k)}: {json.dumps(details[k], ensure_ascii=False)}" for k in sorted(details, key=int))
    DETAILS_JSON.write_text("{\n" + ",\n".join(rows) + "\n}\n")


def _get(path: str, **params) -> str:
    resp = requests.get(f"{SITE}{path}", params=params, timeout=60, headers={"User-Agent": "Mozilla/5.0"})
    resp.raise_for_status()
    return resp.text


def league_ids(year: int) -> dict[str, str]:
    """LiveStats id -> id of the game page on nbl.basketball."""
    ids = {}
    for row in re.findall(r"<tr>.*?</tr>", _get("/zapasy", y=year, d_od="", d_do="", k=0), re.S):
        ours = re.search(r"fibalivestats\.com/(?:webcast|u)/\w+/(\d+)", row)
        theirs = re.search(r'href="/zapas/(\d+)', row)
        if ours and theirs:
            ids[ours[1]] = theirs[1]
    return ids


def parse_page(page: str) -> dict:
    body = re.sub(r"<(script|style).*?</\1>", "", page, flags=re.S)
    lines = [" ".join(html.unescape(x).split()) for x in re.sub(r"<[^>]+>", "\n", body).split("\n")]
    return parse_header([x for x in lines if x])


def parse_header(lines: list[str]) -> dict:
    """Header of a game page: "date - time | hall | phase | Rozhodčí: ... | Komisař: ... | Diváci: ..."."""
    start = next((i for i, x in enumerate(lines) if re.match(r"\d+\. \d+\. \d{4} - \d", x)), None)
    if start is None:
        return {}
    head = lines[start + 1:start + 16]
    out: dict = {}
    if head and not re.search(r"část|kolo|play|skupina|baráž|rozhodčí", head[0], re.I):
        out["hall"] = head[0]
    phase = next((x for x in head[:2] if re.match(r"základní|nadstavb|skupina|play|předkolo|baráž", x, re.I)), "")
    if phase:
        out["phase"] = re.sub(r"\s*\(.*", "", phase)
    text = "\n".join(head)
    if m := re.search(r"Rozhodčí:\s*([^\n:]+)", text):
        names = [_first_last(n) for n in m[1].split(",") if n.strip() and "Delegováno" not in n]
        if names and names[0] != "Komisař":
            out["referees"] = names
    if m := re.search(r"Komisař:\s*([^\n:]+)", text):
        if m[1].strip() not in ("Diváci", "Delegováno"):
            out["commissioner"] = _first_last(m[1])
    if m := re.search(r"Diváci:\s*([\d ]+)", text):
        out["attendance"] = int(m[1].replace(" ", ""))
    return out


def _first_last(name: str) -> str:
    """The league writes "Salvetr Rudolf"."""
    family, _, first = name.strip().rpartition(" ")
    return f"{first} {family}".strip()


def fetch_league_pages(games: list[dict]) -> None:
    """Read league pages of finished games that have not been read yet."""
    details = load_details()
    missing = [g for g in games if not details.get(g["game_id"], {}).get("league")]
    years = {int(g["date"][:4]) - (g["date"][5:7] < "08") for g in missing}
    ids: dict[str, str] = {}
    with ThreadPoolExecutor(WORKERS) as pool:
        for found in pool.map(league_ids, sorted(years)):
            ids.update(found)
        todo = [g["game_id"] for g in missing if g["game_id"] in ids]
        print(f"  {len(missing)} games to read, {len(missing) - len(todo)} without a league page", flush=True)
        for start in range(0, len(todo), 150):
            part = todo[start:start + 150]
            for game_id, page in zip(part, pool.map(lambda i: _try(f"/zapas/{ids[i]}"), part)):
                if page and (found := parse_page(page)):
                    details.setdefault(game_id, {}).update({**found, "league": 1})
            save_details(details)
            print(f"  {start + len(part)}/{len(todo)}", flush=True)


def update_recent(schedule: list[dict], new_raw: dict[str, dict]) -> bool:
    """Details of games around today through our hosting (the league site refuses GitHub).

    Reads finished games until the league publishes the attendance, at most two weeks,
    and halls and referees of games in the coming week. Returns whether anything changed.
    """
    before = load_details()
    details = load_details()
    today = date.today()
    for g in schedule:
        age = (today - date.fromisoformat(g["date"])).days
        entry = details.get(g["game_id"], {})
        # Referees are named only a few days ahead, later than the hall
        done = entry.get("league") if "score1" in g else entry.get("hall") and (entry.get("referees") or age < -4)
        if not g.get("liga") or done or not -7 <= age <= 14:
            continue
        try:
            resp = requests.get(SCHEDULE_URL, params={"zapas": g["liga"]}, timeout=(15, 60))
            resp.raise_for_status()
            found = {k: v for k, v in parse_header(resp.json()["radky"]).items() if _clean(v)}
        except (requests.RequestException, ValueError, KeyError, TypeError) as e:
            print(f"  Details of game {g['game_id']} failed: {type(e).__name__}")
            continue
        # The page shows zero until the league fills the attendance in
        if not found.get("attendance"):
            found.pop("attendance", None)
        elif "score1" in g:
            found["league"] = 1
        if found:
            details.setdefault(g["game_id"], {}).update(found)
    if details != before:
        save_details(details)
    if new_raw:
        add_livestats(new_raw)
    return load_details() != before


def _clean(value) -> bool:
    """Texts end up in HTML and in links, refuse anything that does not look like a name."""
    values = value if isinstance(value, list) else [value]
    return all(isinstance(v, int) or re.fullmatch(r"[\w .,()/\-–]{2,60}", v) for v in values)


def _try(path: str) -> str | None:
    try:
        return _get(path)
    except requests.RequestException:
        return None


def _key(name: str) -> str:
    plain = unicodedata.normalize("NFD", name.lower())
    return " ".join(sorted(re.sub(r"[^a-z ]", "", plain).split()))


def known_name(name: str, known: dict[str, str]) -> str | None:
    """The usual spelling of a hand-typed name; None when it is too far from every known one."""
    key = _key(name)
    if not key or key == "none":
        return None
    if key in known:
        return known[key]
    close = difflib.get_close_matches(key, known, n=1, cutoff=0.85)
    return known[close[0]] if close else None


def _person(value) -> str:
    if isinstance(value, dict):
        value = f"{value.get('firstName') or ''} {value.get('familyName') or ''}"
    return " ".join(str(value or "").split())


def add_livestats(raw_by_id: dict[str, dict]) -> None:
    """Coaches from LiveStats, and whatever the league page has not told yet."""
    details = load_details()
    known = {_key(n): n for d in details.values() if d.get("league")
             for n in (*d.get("referees", []), d.get("commissioner", "")) if n}
    coach_count = Counter(c for d in details.values() for c in d.get("coaches", []) if c)
    known_coaches = {_key(n): n for n, _ in reversed(coach_count.most_common()) if coach_count[n] > 1}
    for game_id, raw in raw_by_id.items():
        entry = details.setdefault(game_id, {})
        teams = raw.get("tm", {})
        coaches = [_person(teams.get(t, {}).get("coachDetails")) for t in "12"]
        coaches = [known_name(c, known_coaches) or c for c in coaches]
        if any(coaches):
            entry["coaches"] = coaches
        assistants = [[n for k in ("assistcoach1Details", "assistcoach2Details")
                       if (n := _person(teams.get(t, {}).get(k)))] for t in "12"]
        if any(assistants):
            entry["assistants"] = assistants
        people = raw.get("officials") or {k: raw.get(f"officials_{k}") for k in
                                          ("referee1", "referee2", "referee3", "commissioner")}
        if "referees" not in entry:
            names = [_person(people.get(f"referee{i}")) for i in (1, 2, 3)]
            names = [known_name(n, known) or n for n in names if n and n != "None"]
            if names:
                entry["referees"] = names
        if "commissioner" not in entry and (n := _person(people.get("commissioner"))) and n != "None":
            entry["commissioner"] = known_name(n, known) or n
        # Covid games without spectators have 1 in LiveStats
        if "attendance" not in entry and (raw.get("attendance") or 0) > 1:
            entry["attendance"] = int(raw["attendance"])
    save_details(details)


def fetch_history(first: int = 1998, last: int = 2016) -> None:
    """Referee nominations and attendance of the seasons before LiveStats, and hall capacities."""
    def referees(year):
        rows = {}
        for row in re.findall(r"<tr.*?</tr>", _get("/rozhodci", y=year), re.S):
            cells = [" ".join(html.unescape(re.sub(r"<[^>]+>", " ", c)).split()) for c in re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)]
            if len(cells) >= 5 and all(c.isdigit() for c in cells[-4:]):
                rows[_first_last(cells[-5])] = [int(c) for c in cells[-4:]]
        return rows

    def attendance(year):
        rows = []
        for row in re.findall(r"<tr.*?</tr>", _get("/navstevnost", y=year), re.S):
            cells = [" ".join(html.unescape(re.sub(r"<[^>]+>", " ", c)).split()) for c in re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)]
            day = cells and re.match(r"(\d+)\. (\d+)\. (\d{4})", cells[0])
            if day and len(cells) >= 4 and cells[3].replace(" ", "").isdigit():
                rows.append([f"{day[3]}-{int(day[2]):02d}-{int(day[1]):02d}", cells[1], cells[2], int(cells[3].replace(" ", ""))])
        return rows

    def capacity(team):
        page = _get(f"/tym/{team}")
        text = [" ".join(html.unescape(x).split()) for x in re.sub(r"<[^>]+>", "\n", page).split("\n")]
        text = [x for x in text if x]
        i = next((i for i, x in enumerate(text) if x.startswith("kapacita ")), None)
        return (text[i + 1], int(re.sub(r"\D", "", text[i]))) if i else None

    years = range(first, last + 1)
    teams = sorted(set(re.findall(r"/tym/([a-z0-9-]+)", _get("/tymy"))))
    with ThreadPoolExecutor(WORKERS) as pool:
        history = {"referees": dict(zip(map(str, years), pool.map(referees, years))),
                   "attendance": dict(zip(map(str, years), pool.map(attendance, years))),
                   "capacity": dict(filter(None, pool.map(capacity, teams)))}
    HISTORY_JSON.write_text(json.dumps(history, ensure_ascii=False, separators=(",", ":")))


def load_history() -> dict:
    """Before 2017: referees {year: {name: [games, 1st, 2nd, 3rd]}}, attendance {year: [[date, home, away, n]]};
    capacity {hall: seats} of the current halls."""
    return json.loads(HISTORY_JSON.read_text())
