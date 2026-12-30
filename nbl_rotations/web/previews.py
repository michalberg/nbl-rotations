"""Stránky budoucích zápasů: srovnání soupeřů a přenos. Po odehrání je na stejné adrese nahradí stránka zápasu."""
import json
from html import escape
from ..details import load_details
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
    return not f.exists() or not f.read_text(encoding='utf-8').startswith(_soubor(rozpis())+',')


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


SKRIPTY='<script src="../data/web/rozpis.js"></script><script src="js/milniky.js"></script>{}<script src="js/obraz.js"></script><script src="js/deje.js"></script><script src="js/prenos.js"></script>'


def _telo(pred=''):
    """Přenos, statistiky a průběh; pred: srovnání před zápasem, které má u budoucích zápasů vlastní záložku"""
    panely='<button type="button" data-panel="autom">Automaticky</button><button type="button" data-panel="hriste">Hráči na&nbsp;hřišti</button><button type="button" data-panel="tymy">Srovnání týmů</button><button type="button" data-panel="hlid" hidden>Šňůry, fauly, milníky</button>'
    return (f'<main class="hracstr prenos{" mapred" if pred else ""}" data-cast="{"pred" if pred else "tymy"}"><div class="hlavni">'
      f'{"""<div class="tv" id="tv"></div>""" if pred else ""}<div id="scena"><div id="video"></div><div id="vrstva"><div id="hriste"></div><div id="tymy"></div><div id="hlid"></div><div id="karta" role="status"></div><div class="ovl2">{panely}<button id="cela">Celá obrazovka</button></div></div></div>'
      f'<div id="vobraze" role="group" aria-label="Statistiky v&nbsp;obraze"><span>V&nbsp;obraze</span>{panely}</div>'
      '<p id="stavd"></p><form id="ladit"><div class="lhl"><button type="button" class="hl" id="cist" aria-pressed="false" hidden>Číst čas z&nbsp;obrazu</button><button type="button" id="rucne" aria-expanded="false" hidden>Sladit ručně</button><button type="button" id="padl">Teď padl koš</button></div><div id="kos" hidden><button type="button" data-kos="-1" aria-label="Předchozí koš">‹</button><span id="kosco"></span><button type="button" data-kos="1" aria-label="Další koš">›</button></div><label for="hodiny">Čas zápasu v&nbsp;obraze</label><select id="ctv" aria-label="Čtvrtina"></select><input id="hodiny" inputmode="numeric" placeholder="7:34" autocomplete="off" size="5"><button>Sladit</button>'
      '<button type="button" id="beh" class="jen-zaz">Spustit hodiny</button><span class="posuny"><button type="button" data-pos="-1">Statistiky o&nbsp;1&nbsp;s později</button><button type="button" data-pos="1">o&nbsp;1&nbsp;s dřív</button></span><span id="cas"></span><span id="zprava" role="status"></span></form>'
      '<div class="zal" id="casti" role="tablist"><button role="tab" data-cast="tymy" aria-selected="true"><span class="naw">Zápas</span><span class="nam">Týmy</span></button><button role="tab" data-cast="hraci" aria-selected="false">Hráči</button>'
      f'{"""<button role="tab" data-cast="pred" aria-selected="false">Před&nbsp;zápasem</button>""" if pred else ""}</div>'
      '<section id="miln" hidden><h2>Milníky</h2><div></div></section><div class="sk2" id="pohled" role="group" aria-label="Podoba tabulky hráčů"><button type="button" data-po="box">Box score</button><button type="button" data-po="rot">Rotace</button></div><div id="box" class="dva"></div><section id="vyvoj" hidden><h2>Vývoj skóre</h2><div id="vgraf"></div></section></div>'
      '<aside id="stranou" hidden><section id="prave"><div id="ctvrtiny"></div><p id="posl5"></p><div id="deje"></div><div id="prub"><h2>Průběh</h2><button type="button" id="vic" aria-expanded="false" aria-controls="akce">Zobrazit celý</button><div id="pvol" role="group" aria-label="Čtvrtina" hidden></div><ol id="akce" class="akce"></ol></div></section>'
      '<section id="stat"><h2>Statistiky týmů</h2><div id="obdobi" role="group" aria-label="Období"></div><div id="tymstat"></div></section><section id="ozap" hidden><h2>O&nbsp;zápase</h2><dl></dl></section></aside>'
      f'{pred}</main>')


def _prenos(stranka):
    """Společná stránka záznamů se statistikami, zápas dostane v adrese (?z=číslo&tv=přenos). Budoucí zápasy mají přenos na své stránce"""
    stranka('prenos/index.html','Přenos se statistikami','zapasy','Přenos zápasu NBL se živými statistikami přímo v obraze.',
      '<a class="zpet" href="../index.html">Všechny zápasy</a><div class="tabule"><div class="tym" id="t1"></div><div class="skore proti" id="skore">–</div><div class="tym" id="t2"></div></div>',
      _telo(),SKRIPTY.format(''))


def stranky(stranka,Z,skupiny):
    """Z: odehrané zápasy od nejnovějšího, skupiny: stránky týmů"""
    odehrane={z['i'] for z in Z};R=[z for z in rozpis() if z['i'] not in odehrane]
    # na začátku sezóny ještě není co srovnávat, takové zápasy stránku nemají
    R=[z for z in R if all(f"{z['s']}/{_slugify(z[t])}" in skupiny for t in'ab')]
    (DATA/'rozpis.js').write_text(_soubor(rozpis())+',NAHLEDY='+json.dumps([z['i'] for z in R]),encoding='utf-8')
    _prenos(stranka);D=load_details()
    for z in R:
        r,m,d=map(int,z['d'].split('-'));kdy=f'{d}.\u00a0{m}.\u00a0{r} v\u00a0{z["h"]}'
        stranka(f"game/{z['i']}.html",f"{z['a']} – {z['b']}",'zapasy',f'Srovnání soupeřů před zápasem NBL {kdy}: forma, útok, obrana, vzájemné zápasy a nejlepší střelci.',
          '<a class="zpet" href="../index.html">Všechny zápasy</a><div class="tabule"><div class="tym" id="t1"></div><div class="skore" id="skore"></div><div class="tym" id="t2"></div></div>',
          _telo('<div class="hracstr nahled" id="pred">'+(f'<p class="obd">Hala: {escape(h)}</p>' if (h:=D.get(z['i'],{}).get('hall')) else '')+'<div id="nahled"></div><details open><summary>Vysvětlení zkratek</summary><dl>'+''.join(f'<dt>{a}</dt><dd>{b}</dd>' for a,b in VYSV)+'</dl></details></div>'),
          f'<script>const ZAPAS={json.dumps({**z,"vz":_vzajemne(z,Z)},ensure_ascii=False,separators=(",",":"))}</script>'+SKRIPTY.format('<script src="js/tabulka.js"></script><script src="js/tymstat.js"></script><script src="js/nahled.js"></script>'),
          karta=f"game/{z['i']}",znaky=[f"{z['a']} – {z['b']}",kdy])
    return len(R)
