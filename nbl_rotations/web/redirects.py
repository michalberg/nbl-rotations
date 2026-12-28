"""Přesměrování z adres, které web používal před redesignem."""
import html,re
from .paths import OUT


def presmeruj(cesta,kam):
    f=OUT/cesta;f.parent.mkdir(parents=True,exist_ok=True);k=html.escape(kam)
    f.write_text(f'<!DOCTYPE html><html lang="cs"><head><meta charset="utf-8"><title>NBL data</title><link rel="canonical" href="{k}"><meta http-equiv="refresh" content="0; url={k}"></head><body><a href="{k}">Stránka se přesunula</a></body></html>\n',encoding='utf-8')


def osirele(zapsane):
    """Profily a hodnocení, které už web netvoří (jen baráž, dřívější zápisy jmen), vedou na přehled dané sezóny."""
    n=0
    for d in('player','stats'):
        for f in sorted((OUT/d).glob('*/**/*.html')):
            t=f.read_text(encoding='utf-8')
            cesta=f.relative_to(OUT).as_posix();s=cesta.split('/')[1]
            if cesta in zapsane: continue
            m=re.search(r'content="0; url=([^"]+)"',t)
            if m: presmeruj(cesta,html.unescape(m[1]));continue
            hl='../'*cesta.count('/')+('player' if d=='player' else 'team')+'/index.html'+(f'?s={s}' if re.match(r'\d{4}-\d\d$',s) else '')
            presmeruj(cesta,hl);n+=1
    return n


def stare_adresy(sez,tymy):
    for s in sez:
        for a,b in(('players','player/index.html?s='+s),('teams',f'team/index.html?s={s}#zal-stat'),('top_games',f'leaderboard/index.html?s={s}#zal-zapy'),('top_performances',f'leaderboard/index.html?s={s}#zal-vyk'),
                   ('milestones',f'leaderboard/index.html?s={s}#zal-mil'),('ratings',f'team/index.html?s={s}#zal-sest'),('comparison','comparison/index.html')): presmeruj(f'stats/{s}/{a}.html','../../'+b)
        presmeruj(f'leaderboard/{s}/players.html',f'../index.html?s={s}');presmeruj(f'leaderboard/{s}/teams.html',f'../../team/index.html?s={s}#zal-stat')
    for t in tymy: s,sl=t.split('/');presmeruj(f'stats/{s}/ratings/{sl}.html',f'../../../team/{t}.html#zal-sest')
