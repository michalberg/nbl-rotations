"""Stránky budoucích zápasů: srovnání soupeřů a přenos. Po odehrání je na stejné adrese nahradí stránka zápasu."""
import json
from html import escape
from ..details import load_details
from ..archive import load_old_results
from ..compare import TEAM_PREDECESSORS
from ..generator import _date_to_season,_slugify
from ..scraper import load_schedule_json
from . import players
from .paths import DATA

# kluby před sezónou 2017/18 (názvy z archivu ligy) -> klub, jak ho vrací _klub
STARE={k:v for v,N in {'usk-praha':['USK Praha'],'nh-ostrava':['NH Ostrava','Nová huť Ostrava','BK NH Ostrava'],'bk-opava':['Slovnaft Opava','BK Opava','BK B & W Opava'],
    'cez-basketball-nymburk':['GA Nymburk','BK GA Nymburk','BK ECM Nymburk','ČEZ Basket Nymburk','ČEZ Basketball Nymburk','ERA Basketball Nymburk'],
    'bk-jip-pardubice':['BK Pardubice','Syn. Pardubice','BK KVIS Pardubice'],'bk-armex-decin':['SČE Děčín','BK SČE Děčín','BK Děčín','BK ARMEX ENERGY Děčín'],
    'sluneta-usti-nad-labem':['BKS Ústí n.L.','SČP Ústí n.L.','BK SČP Ústí n.L.','BK Ústí n.L.','SLUNETA Ústí nad Labem'],
    'mmcite-brno':['Draci Brno','BVV Brno','BC BVV ŽS Brno','A Plus Brno BC','A Plus ŽS Brno BC','A Plus OHL ŽS Brno','Basketball Brno','mmcité Brno'],
    'bk-loko-balimania-plzen':['BK Loko Interconex Plzeň'],'kingspan-kralovsti-sokoli':['Královští sokoli'],
    'bc-geosan-kolin':['BC Kolín','BC UNIKOL Kolín','Farfallino Kolín','BC GEOSAN Kolín'],'dekstone-turi-svitavy':['Basketbal QANTO Svitavy','Tuři Svitavy','BOHEMILK Tuři Svitavy']}.items() for k in N}
# klub, který se do ligy vrátil pod jiným názvem
NAVRAT={'bk-gapa-hradec-kralove':'kingspan-kralovsti-sokoli'}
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
    return NAVRAT.get(sl,sl)


def _vzajemne(z,Z,stare):
    """Letošní vzájemné zápasy a bilance domácí/hosté: [první sezóna, výhry a, výhry b, remízy, poslední sezóna] od 2017/18 a předtím"""
    a,b=_klub(z['s'],z['a']),_klub(z['s'],z['b']);V=[y for y in Z if not y.get('bar') and {_klub(y['s'],y['a']),_klub(y['s'],y['b'])}=={a,b}]
    def bil(R): return [min(r[0] for r in R),*(sum(v==w for _,v in R) for w in(a,b,None)),max(r[0] for r in R)] if R else None
    vit=lambda k,l,x,y:k if x>y else l if y>x else None
    nove=[(y['s'],vit(_klub(y['s'],y['a']),_klub(y['s'],y['b']),y['x'],y['y'])) for y in V]
    drive=[(_date_to_season(d),vit(STARE[p],STARE[q],x,y)) for d,p,q,x,y in stare if {STARE.get(p),STARE.get(q)}=={a,b}]
    # kluby, které tehdy hrály pod názvem jiného města
    jina=sorted({players.mesto(y[t]) for y in V for t in'ab'}-{players.mesto(z['a']),players.mesto(z['b'])})
    return dict(l=[[y['i'],y['d'],players.mesto(y['a']),players.mesto(y['b']),y['x'],y['y']] for y in V if y['s']==z['s']],n=bil(nove),d=bil(drive),j=jina)


SKRIPTY='<script src="../data/web/rozpis.js"></script><script src="js/milniky.js"></script>{}<script src="js/obraz.js"></script><script src="js/deje.js"></script><script src="js/prenos.js"></script>'


NAPOVEDA=('<h3>Jak to funguje</h3><p>Po zapnutí se prohlížeč zeptá, jestli může sdílet tuto kartu. Potvrď to, stránka si pak z&nbsp;obrazu čte skóre a&nbsp;čas a&nbsp;podle nich ukazuje statistiky ve správnou chvíli. Obraz se zpracuje jen ve tvém počítači a&nbsp;nikam se neposílá.</p>'
  '<p>Události jsou karty u&nbsp;košů, bloků, zisků, faulů, time-outů a&nbsp;šňůr. Objevují se samy vlevo dole. Hráči na hřišti a&nbsp;srovnání týmů zůstanou v&nbsp;obraze, dokud je zase nevypneš.</p>'
  '<h3>Kdy to nefunguje</h3><ul><li>Na mobilu a&nbsp;v&nbsp;prohlížečích Safari a&nbsp;Firefox. Na počítači použij Chrome, Edge, Brave nebo jiný prohlížeč postavený na Chromiu.</li><li>Když v&nbsp;obraze není skóre a&nbsp;čas, třeba při opakovaném záběru. Jakmile se vrátí, statistiky se samy srovnají.</li><li>Když je obraz malý nebo rozmazaný. Pomůže větší okno a&nbsp;vyšší kvalita videa.</li><li>Když má přenos jinou grafiku než TVCOM nebo Česká televize.</li><li>Na celé obrazovce spuštěné tlačítkem v&nbsp;přehrávači, tam je vidět jen video. Použij tlačítko Celá obrazovka se statistikami.</li></ul>')


def _telo(pred=''):
    """Přenos, statistiky a průběh; pred: srovnání před zápasem, které má u budoucích zápasů vlastní záložku"""
    panely='<button type="button" data-panel="autom">Události</button><button type="button" data-panel="hriste">Hráči na&nbsp;hřišti</button><button type="button" data-panel="tymy">Srovnání týmů</button>'
    return (f'<main class="hracstr prenos{" mapred" if pred else ""}" data-cast="{"pred" if pred else "tymy"}"><div class="hlavni">'
      f'{"""<div class="tv" id="tv"></div>""" if pred else ""}<div id="scena"><div id="video"></div><div id="vrstva"><div id="hriste"></div><div id="tymy"></div><div id="karta" role="status"></div><div class="ovl2">{panely.replace("Hráči na&nbsp;hřišti","Hráči").replace("Srovnání týmů","Týmy")}<button id="zpet">Zmenšit</button></div></div></div>'
      '<p id="stavd"></p><div id="ovladani"><button type="button" id="cist" hidden>Zapnout statistiky v&nbsp;obraze</button><button type="button" id="info" aria-expanded="false" aria-controls="napov" aria-label="Jak statistiky v&nbsp;obraze fungují">i</button><span id="zprava" role="status"></span></div>'
      f'<div id="napov" hidden>{NAPOVEDA}</div>'
      f'<div id="vobraze" role="group" aria-label="Co ukazovat v&nbsp;obraze"><span>Ukazovat</span>{panely}<button type="button" id="cela">Celá obrazovka se&nbsp;statistikami</button></div>'
      '<section id="miln" hidden><h2>Milníky</h2><div></div></section><div class="zal" id="casti" role="tablist"><button role="tab" data-cast="tymy" aria-selected="false">Týmy</button><button role="tab" data-cast="hraci" data-po="box" aria-selected="true">Box&nbsp;score</button><button role="tab" data-cast="hraci" data-po="rot" aria-selected="false">Rotace</button>'
      f'{"""<button role="tab" data-cast="pred" aria-selected="false">Před&nbsp;zápasem</button>""" if pred else ""}</div>'
      '<div id="box" class="dva"></div><section id="vyvoj" hidden><h2>Vývoj skóre</h2><div id="vgraf"></div></section></div>'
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
    _prenos(stranka);D=load_details();stare=load_old_results()
    for z in R:
        r,m,d=map(int,z['d'].split('-'));kdy=f'{d}.\u00a0{m}.\u00a0{r} v\u00a0{z["h"]}'
        stranka(f"game/{z['i']}.html",f"{z['a']} – {z['b']}",'zapasy',f'Srovnání soupeřů před zápasem NBL {kdy}: forma, útok, obrana, vzájemné zápasy a nejlepší střelci.',
          '<a class="zpet" href="../index.html">Všechny zápasy</a><div class="tabule"><div class="tym" id="t1"></div><div class="skore" id="skore"></div><div class="tym" id="t2"></div></div>',
          _telo('<div class="hracstr nahled" id="pred">'+(f'<p class="obd">Hala: {escape(h)}</p>' if (h:=D.get(z['i'],{}).get('hall')) else '')+'<div id="nahled"></div><details open><summary>Vysvětlení zkratek</summary><dl>'+''.join(f'<dt>{a}</dt><dd>{b}</dd>' for a,b in VYSV)+'</dl></details></div>'),
          f'<script>const ZAPAS={json.dumps({**z,"vz":_vzajemne(z,Z,stare)},ensure_ascii=False,separators=(",",":"))}</script>'+SKRIPTY.format('<script src="js/tabulka.js"></script><script src="js/tymstat.js"></script><script src="js/nahled.js"></script>'),
          karta=f"game/{z['i']}",znaky=[f"{z['a']} – {z['b']}",kdy])
    return len(R)
