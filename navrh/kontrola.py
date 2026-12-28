"""Porovná přepočet modelu s ostrým webem: letošní sezóna musí sedět úplně, loňská až na baráž."""
import json,sys
from pathlib import Path
N=Path(__file__).parent;R=N.parent;sys.path[:0]=[str(N),str(R)]
from hraci import konst
from prepocet import BARAZ
A=R/'docs';B=N/'zdroj/docs';ok=True
for s in('2026-27',):
    for d in(f'stats/{s}',f'leaderboard/{s}',f'data/player/{s}',f'data/team/{s}',f'player/{s}'):
        x=[];n=0
        for f in sorted((B/d).rglob('*.*')):
            a=A/f.relative_to(B);n+=1
            if not a.exists() or a.read_bytes()!=f.read_bytes(): x.append(f.name)
        print(d,'souborů',n,'odlišných',len(x),x[:14])
    for k in('season_log','shot_profile','assist_pairs','player_ratings'):
        f=f'data/{k}_{s}.json';print(f,'shodný' if (A/f).read_bytes()==(B/f).read_bytes() else 'JINÝ')
s='2025-26';h=lambda b:konst((b/f'stats/{s}/teams.html').read_text(),'TEAMS_GAMES');a,b=h(A),h(B)
for t in a:
    g=[x for x in a[t]['games'] if x['game_id'] not in BARAZ]
    if g!=(b[t]['games'] if t in b else []): print('LONI JINÝ',t)
print('loni týmy zkontrolovány',len(a),'→',len(b))
