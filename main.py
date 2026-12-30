#!/usr/bin/env python3
"""NBL Rotations - CLI entry point."""

import argparse
import json
import shutil
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from nbl_rotations.fetcher import fetch_game, load_game_ids, load_raw
from nbl_rotations.parser import parse_game
from nbl_rotations.rotations import calculate_rotations
from nbl_rotations.ratings import calculate_player_ratings
from nbl_rotations.generator import (
    DOCS_DIR as BUILD_DIR, is_league_game,
    build_game_json, apply_result, prepare_build_dir, save_game_data,
    generate_player_pages, generate_team_data,
    generate_stats_pages, generate_leaderboard_pages,
    generate_top_games_page, generate_milestones_page,
    generate_ratings_pages, generate_assist_pairs_data,
    generate_top_performances_page, generate_comparison_page,
    unify_player_names,
    _date_to_season as date_to_season,
)
from nbl_rotations.stats import (
    add_result_only, empty_season_log, prune_season_logs, save_season_log, season_log_path, update_season_log,
)
from nbl_rotations.web import build_site, previews
from nbl_rotations.archive import add_seasons, update_old_results
from nbl_rotations.careers import update_careers
from nbl_rotations.details import add_livestats, fetch_league_pages, load_details, update_recent
from nbl_rotations.scraper import (
    fetch_schedule, find_finished_games, find_repaired_games,
    load_games_json,
    save_games_json, update_games,
)


# Seasons built at once by --all, each takes about 1 GB of memory
WORKERS = 3


def process_game(game_id: str, meta: dict | None = None) -> dict:
    """Fetch, parse, and process a single game. Returns game JSON data.

    meta is the games.json entry with the date and the official result.
    """
    print(f"Processing game {game_id}...")

    print(f"  Fetching data...")
    raw = load_raw(meta, date_to_season(meta["date"])) if meta else fetch_game(game_id)

    print(f"  Parsing PBP...")
    game = parse_game(raw, game_id)
    print(f"  {game.team1_name} {game.final_score1} : {game.final_score2} {game.team2_name}")
    print(f"  {len(game.events)} events, {len(game.players)} players, {game.num_periods} periods")

    print(f"  Calculating rotations...")
    rotations = calculate_rotations(game)

    # Print stint validation
    for tno in [1, 2]:
        team_name = game.team1_name if tno == 1 else game.team2_name
        print(f"  {team_name}:")
        for pr in rotations[tno]:
            calc_min = pr.total_seconds / 60
            # Find sMinutes from player data
            matching = [p for p in game.players
                        if p.shirt_number == pr.shirt_number and p.team_number == tno]
            stats_min = matching[0].stats_minutes if matching else ""
            marker = ""
            if stats_min:
                try:
                    parts = stats_min.split(":")
                    stat_total = int(parts[0]) + int(parts[1]) / 60 if len(parts) == 2 else float(stats_min)
                    diff = abs(calc_min - stat_total)
                    if diff > 2:
                        marker = f" ⚠️ diff={diff:.1f}"
                except (ValueError, IndexError):
                    pass
            print(f"    #{pr.shirt_number} {pr.player_name}: {calc_min:.1f}min (stats: {stats_min}){marker}")

    print(f"  Calculating ratings...")
    ratings = calculate_player_ratings(rotations, game)

    print(f"  Building JSON...")
    game_json = build_game_json(game, rotations, ratings)

    apply_result(game_json, raw, meta)
    if "incomplete" in game_json:
        print("  Incomplete LiveStats data, left out of season statistics")
    if meta:
        game_json["date"] = meta["date"]

    return game_json



def fill_phases(new_games: list[dict]) -> set[str]:
    """The schedule has no phase; the league's game page tells it, and with it relegation games.

    Returns seasons that already count a game which turned out to be a relegation one.
    """
    games, details = load_games_json(), load_details()
    missing = [g for g in [*games, *new_games] if not g.get("phase") and details.get(g["game_id"], {}).get("phase")]
    for g in missing:
        g["phase"] = details[g["game_id"]]["phase"]
    if missing:
        save_games_json(games)
    new_ids = {g["game_id"] for g in new_games}
    return {date_to_season(g["date"]) for g in missing
            if g["game_id"] not in new_ids and not is_league_game(g)}


def main():
    parser = argparse.ArgumentParser(description="NBL Rotations - play-by-play analysis")
    parser.add_argument("games_file", nargs="?", help="Text file with game IDs (one per line)")
    parser.add_argument("--game-id", help="Process a single game by ID")
    parser.add_argument("--fetch-only", action="store_true", help="Only fetch data, don't generate HTML")
    parser.add_argument("--scrape", action="store_true", help="Find newly finished games in the schedule")
    parser.add_argument("--generate", action="store_true", help="Generate HTML (use with --scrape for new games only)")
    parser.add_argument("--archive", nargs=2, type=int, metavar=("FIRST", "LAST"),
                        help="Add past seasons by their starting years, e.g. 2017 2024")
    parser.add_argument("--all", action="store_true", help="Process all games from games.json")
    parser.add_argument("--details", action="store_true", help="Fetch halls, referees, coaches and attendance of all games")
    parser.add_argument("--old-results", action="store_true", help="Fetch results from before 2017/18 for head-to-head records")
    parser.add_argument("--careers", action="store_true", help="Fetch pre-2017 career totals of current players")
    args = parser.parse_args()

    # --scrape mode
    if args.scrape:
        print("Fetching schedule...")
        schedule = fetch_schedule()
        print(f"  {len(schedule)} games in the schedule.")

        known_ids = {g["game_id"] for g in load_games_json()}
        new_games = update_games(find_finished_games(schedule, known_ids))
        if new_games:
            print(f"  {len(new_games)} new games added to games.json:")
            for g in new_games:
                print(f"    {g['date']} {g['team1']} {g['score1']}:{g['score2']} {g['team2']} (ID: {g['game_id']})")
        else:
            print("  No new games found.")

        if args.generate:
            repaired = find_repaired_games(load_games_json())
            for g in repaired:
                print(f"  LiveStats data completed: {g['date']} {g['team1']} - {g['team2']}")
            new_games = new_games + repaired

        raw = {g["game_id"]: load_raw(g, date_to_season(g["date"])) for g in new_games}
        details_changed = update_recent(schedule, raw)
        outdated = fill_phases(new_games)

        if args.generate and (new_games or outdated):
            # Process only new games (fetch FIBA data + generate per-game HTML)
            new_games_data = []
            for g in new_games:
                game_json = process_game(g["game_id"], g)
                new_games_data.append(game_json)

            save_game_data(new_games_data)
            # Rebuild only the seasons the new games belong to
            seasons = sorted(outdated | {date_to_season(g["date"]) for g in new_games})
            for season in seasons:
                _generate_season(season)
            build_site(seasons)
            print(f"\nDone! {len(new_games)} new games processed.")
        elif args.generate and (details_changed or previews.zastarale()):
            print("  Upcoming games or game details changed.")
            build_site([])
        elif args.generate:
            print("  No new games to generate.")
        return

    # --details mode: halls, referees and attendance from the league site, coaches from the cache
    if args.details:
        print("Fetching game details...")
        games = load_games_json()
        fetch_league_pages(games)
        paths = {g["game_id"]: Path("cache") / f"{g['game_id']}.json" for g in games}
        add_livestats({i: json.loads(p.read_text()) for i, p in paths.items() if p.exists()})
        fill_phases([])
        return

    # --old-results mode: only saves data/old_results.json
    if args.old_results:
        print(f"Saved {update_old_results()} results")
        return

    # --careers mode: totals from before 2017/18 for players new in the league
    if args.careers:
        print("Fetching careers...")
        update_careers()
        return

    # --archive mode: only extends games.json and the cache, --all builds the pages
    if args.archive:
        added = add_seasons(*args.archive)
        for g in added:
            load_raw(g, date_to_season(g["date"]))
        print(f"Done! {len(added)} games added, now run --all.")
        return

    # --all mode: process everything from games.json
    if args.all:
        games = load_games_json()
        if not games:
            print("No games in games.json. Run --scrape first.")
            sys.exit(1)
        # Oldest first, the comparison reads the previous season. One season at a time,
        # the data of all of them would not fit in memory.
        seasons = sorted({date_to_season(g["date"]) for g in games})
        for season in seasons:
            season_log_path(season).unlink(missing_ok=True)
        with ProcessPoolExecutor(WORKERS) as pool:
            for _ in pool.map(_build_season, seasons, [None, *seasons]):
                pass
        build_site(seasons)
        prune_season_logs(seasons[-2:])
        print(f"\nDone! {len(games)} games processed.")
        return

    # Legacy mode: games_file or --game-id
    if not args.games_file and not args.game_id:
        parser.print_help()
        sys.exit(1)

    # Collect game IDs
    game_ids = []
    if args.game_id:
        game_ids.append(args.game_id)
    if args.games_file:
        game_ids.extend(load_game_ids(args.games_file))

    if not game_ids:
        print("No game IDs found.")
        sys.exit(1)

    if args.fetch_only:
        for gid in game_ids:
            print(f"Fetching game {gid}...")
            fetch_game(gid)
            print(f"  Cached.")
        return

    # Process the given games and rebuild the seasons they belong to
    games_meta = {g["game_id"]: g for g in load_games_json()}
    unknown = [gid for gid in game_ids if gid not in games_meta]
    if unknown:
        print(f"Not in games.json: {', '.join(unknown)}. Run --scrape first.")
        sys.exit(1)
    save_game_data([process_game(gid, games_meta[gid]) for gid in game_ids])
    seasons = sorted({date_to_season(games_meta[gid]["date"]) for gid in game_ids})
    for season in seasons:
        _ensure_previous_log(season)
        _generate_season(season)
    build_site(seasons)
    prune_season_logs(sorted({date_to_season(g["date"]) for g in games_meta.values()})[-2:])
    print("\nDone! Open docs/index.html in your browser.")


def _ensure_previous_log(season: str) -> None:
    """The comparison needs the log of the season before, only the last two are kept."""
    previous = f"{int(season[:4]) - 1}-{season[2:4]}"
    if season_log_path(previous).exists():
        return
    games_meta = [g for g in load_games_json() if is_league_game(g)]
    league = {g["game_id"] for g in games_meta}
    games_data = [g for g in _load_and_build_games(previous) if g["gameId"] in league]
    if not games_data:
        return
    unify_player_names(games_data)
    _update_log([g for g in games_data if "incomplete" not in g],
                [g for g in games_data if "incomplete" in g], load_games_json(), previous)


def _build_season(season: str, previous: str | None) -> None:
    """Process one season from scratch, in its own process."""
    games_data = _load_and_build_games(season)
    save_game_data(games_data)
    _generate_season(season, games_data, previous)


def _generate_season(season: str, games_data: list[dict] | None = None,
                     wait_for: str | None = None) -> None:
    """Regenerate all aggregated pages of one season (seasons are never mixed)."""
    print(f"\n=== Season {season} ===")
    if games_data is None:
        games_data = _load_and_build_games(season)
        save_game_data(games_data)
    league = {g["game_id"] for g in load_games_json() if is_league_game(g)}
    games_data = [g for g in games_data if g["gameId"] in league]
    unify_player_names(games_data)
    # Everything of the season is generated anew, so nothing outdated may stay behind
    prepare_build_dir()
    for old in ("data/player", "data/team", "player", "stats", "leaderboard"):
        shutil.rmtree(BUILD_DIR / old / season, ignore_errors=True)
    # Incomplete games count only into wins and losses, not into any other statistics
    incomplete = [g for g in games_data if "incomplete" in g]
    games_data = [g for g in games_data if "incomplete" not in g]
    docs_path = BUILD_DIR

    print("Updating season log...")
    _update_log(games_data, incomplete, load_games_json(), season)
    # The comparison reads the log of the previous season, which may still be in the making
    deadline = time.monotonic() + 300
    while wait_for and not season_log_path(wait_for).exists():
        if time.monotonic() > deadline:
            raise RuntimeError(f"Season {wait_for} was not finished, see the error above")
        time.sleep(0.2)

    print("Generating player and team pages...")
    generate_player_pages(games_data, incomplete)
    generate_team_data(games_data)
    print("Generating top games page...")
    generate_top_games_page(games_data, docs_path)
    print("Generating ratings pages...")
    generate_ratings_pages(games_data, docs_path)
    print("Generating assist pairs...")
    generate_assist_pairs_data(games_data, docs_path)
    # Stats pages read the assist pairs and ratings generated above
    _generate_stats(season)


def _update_log(games_data: list[dict], incomplete: list[dict],
                games_meta: list[dict], season: str) -> None:
    """Save the season log, the source of all stats and leaderboard pages."""
    # games_data always holds the whole season, so corrections replace old entries
    log = empty_season_log()
    meta_by_id = {g["game_id"]: g for g in games_meta}

    for game_json in games_data:
        game_id = game_json["gameId"]
        meta = meta_by_id.get(game_id, {
            "game_id": game_id,
            "date": game_json.get("date", ""),
            "team1": game_json["team1"]["name"],
            "team2": game_json["team2"]["name"],
            "score1": game_json["team1"]["score"],
            "score2": game_json["team2"]["score"],
        })
        update_season_log(log, game_json, game_id, meta)
    for game_json in incomplete:
        add_result_only(log, game_json)

    save_season_log(log, season)
    print(f"  Season log: {len(log['processed_games'])} games total")


def _generate_stats(season: str) -> None:
    docs_path = BUILD_DIR
    print("Generating stats pages...")
    generate_stats_pages(season, docs_path)
    print("Generating leaderboard pages...")
    generate_leaderboard_pages(season, docs_path)
    print("Generating milestones page...")
    generate_milestones_page(season, docs_path)
    print("Generating top performances page...")
    generate_top_performances_page(season, docs_path)
    print("Generating comparison page...")
    generate_comparison_page(season, docs_path)


def _load_and_build_games(season: str | None = None) -> list[dict]:
    """Process games from games.json (optionally one season), return their JSON data."""
    return [
        process_game(g["game_id"], g)
        for g in load_games_json()
        if season is None or date_to_season(g["date"]) == season
    ]


if __name__ == "__main__":
    main()
