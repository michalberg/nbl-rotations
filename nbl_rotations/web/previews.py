"""Stránky budoucích zápasů: srovnání soupeřů a přenos. Po odehrání je na stejné adrese nahradí stránka zápasu."""
import json
from ..compare import TEAM_PREDECESSORS
from ..generator import _date_to_season,_slugify
from ..scraper import load_schedule_json
from . import players
from .paths import DATA

VZAJEMNYCH=5
DNY=['po','út','st','čt','pá','so','ne']
VYSV=[('ORTG','body na 100&nbsp;útoků'),('DRTG','body soupeře na 100&nbsp;útoků, méně je lépe'),('NET','rozdíl ORTG a&nbsp;DRTG'),('Pace','útoky týmu za 40&nbsp;minut'),('eFG%','úspěšnost střelby z&nbsp;pole, trojka má váhu 1,5'),('Ztráty','podíl útoků, které skončily ztrátou'),('Útočný doskok','podíl doskočených míčů po vlastních nedaných střelách'),('Trestné hody','proměněné trestné hody na 100&nbsp;střel z&nbsp;pole')]


def rozpis():
    """Neodehrané zápasy z rozpisu ligy, od nejbližšího"""
    j=players.j
    R=[dict(i=g['game_id'],d=g['date'],h=g['time'],s=_date_to_season(g['date']),a=j(g['team1']),b=j(g['team2']),**({'tv':g['tvcom']} if g.get('tvcom') else {})) for g in load_schedule_json() if 'score1' not in g]
    return sorted(R,key=lambda z:(z['d'],z['h'],z['i']))


def prenosy(zapasy):
    """Adresy záznamů: letošní z rozpisu, starší z games.json"""
    return {g['game_id']:g['tvcom'] for g in [*zapasy,*load_schedule_json()] if g.get('tvcom')}


def zastarale():
    """Změnil se rozpis budoucích zápasů od posledního sestavení webu?"""
    f=DATA/'rozpis.js'
    return not f.exists() or f.read_text(encoding='utf-8')!=_soubor(rozpis())


def _soubor(R): return 'const ROZPIS='+json.dumps(R,ensure_ascii=False,separators=(',',':'))


def _klub(sezona,nazev):
    """Klub napříč sezónami: jméno, které měl v nejstarší navazující sezóně"""
    sl=_slugify(nazev)
    for s in sorted(TEAM_PREDECESSORS,reverse=True):
        if s<=sezona: sl=TEAM_PREDECESSORS[s].get(sl,sl)
    return sl


def _vzajemne(z,Z):
    dv={_klub(z['s'],z['a']),_klub(z['s'],z['b'])}
    return [[y['i'],y['d'],players.mesto(y['a']),players.mesto(y['b']),y['x'],y['y']] for y in Z if not y.get('bar') and {_klub(y['s'],y['a']),_klub(y['s'],y['b'])}==dv][:VZAJEMNYCH]


def stranky(stranka,Z,skupiny):
    """Z: odehrané zápasy od nejnovějšího, skupiny: stránky týmů"""
    odehrane={z['i'] for z in Z};R=[z for z in rozpis() if z['i'] not in odehrane]
    (DATA/'rozpis.js').write_text(_soubor(rozpis()),encoding='utf-8')
    for z in R:
        # na začátku sezóny ještě není co srovnávat
        if any(f"{z['s']}/{_slugify(z[t])}" not in skupiny for t in'ab'): continue
        r,m,d=map(int,z['d'].split('-'));kdy=f'{d}.\u00a0{m}.\u00a0{r} v\u00a0{z["h"]}'
        stranka(f"game/{z['i']}.html",f"{z['a']} – {z['b']}",'zapasy',f'Srovnání soupeřů před zápasem NBL {kdy}: forma, útok, obrana, vzájemné zápasy a nejlepší střelci.',
          '<a class="zpet" href="../index.html">Všechny zápasy</a><div class="tabule"><div class="tym" id="t1"></div><div class="skore" id="skore"></div><div class="tym" id="t2"></div></div>',
          '<main class="hracstr nahled"><div id="tv"></div><div id="nahled"></div><details open><summary>Vysvětlení zkratek</summary><dl>'+''.join(f'<dt>{a}</dt><dd>{b}</dd>' for a,b in VYSV)+'</dl></details></main>',
          f'<script>const ZAPAS={json.dumps({**z,"vz":_vzajemne(z,Z)},ensure_ascii=False,separators=(",",":"))}</script><script src="js/tvcom.js"></script><script src="js/tabulka.js"></script><script src="js/tymstat.js"></script><script src="js/nahled.js"></script>',
          karta=f"game/{z['i']}",znaky=[f"{z['a']} – {z['b']}",kdy])
    return len(R)
