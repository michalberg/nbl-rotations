"""Přepočítá součty pro modely bez zápasů baráže do navrh/zdroj/docs (ostrý web nemění)."""
import contextlib,io,sys,shutil
from multiprocessing import Pool
from pathlib import Path
N=Path(__file__).parent;R=N.parent;D=N/'zdroj/docs'
sys.path.insert(0,str(R))
BARAZ={'2842864','2842865'}  # Zlín – Hradec Králové, 27. a 29. 4. 2026
def hra(z):
    import main
    with contextlib.redirect_stdout(io.StringIO()): return main.process_game(z['game_id'],z)
def prepocti():
    import main
    from nbl_rotations import generator as G
    H=[z for z in main.load_games_json() if z['game_id'] not in BARAZ]
    with Pool(6) as p: data=p.map(hra,H,8)
    if D.exists(): shutil.rmtree(D)
    (D/'data').mkdir(parents=True)
    # druhy střel, herní situace a domácí/hosté bere generátor z dat jednotlivých zápasů
    for z in H: (D/'data'/f"{z['game_id']}.json").symlink_to(R/f"docs/data/{z['game_id']}.json")
    meta={z['game_id']:z for z in H}
    G.DOCS_DIR=D
    with contextlib.redirect_stdout(io.StringIO()):
        for s in sorted({main.date_to_season(g['date']) for g in data}):
            g=[x for x in data if main.date_to_season(x['date'])==s];G.unify_player_names(g)
            ne=[x for x in g if 'incomplete' in x];g=[x for x in g if 'incomplete' not in x]
            G.generate_player_pages(g,ne);G.generate_team_data(g)
            for f in(G.generate_top_games_page,G.generate_ratings_pages,G.generate_assist_pairs_data): f(g,D)
            log=main.empty_season_log()
            for x in g: main.update_season_log(log,x,x['gameId'],meta[x['gameId']])
            for x in ne: main.add_result_only(log,x)
            main.save_season_log(log,D,s)
            for f in(G.generate_stats_pages,G.generate_leaderboard_pages,G.generate_milestones_page,G.generate_top_performances_page,G.generate_comparison_page): f(s,D)
    (N/'zdroj/hotovo').touch()
    print('přepočteno bez baráže:',len(data),'zápasů')
if __name__=='__main__': prepocti()
