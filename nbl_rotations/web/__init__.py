"""Sestaví web v docs/ z dat a mezivýsledků generátoru."""
import hashlib,html,json,re
from ..generator import is_league_game,_date_to_season,_slugify
from ..scraper import load_games_json
from ..details import load_details
from . import brand,cards,comparison,leaderboards,league,milestones,players,previews,redirects,teams
from .paths import DATA,OUT,SRC,STATIC

WEB='https://nbldata.cz/'
NAZEV='NBL data'
POPISEK='statistiky české basketbalové ligy'
MENU=[('zapasy','Zápasy','index.html'),('hraci','Hráči','player/index.html'),('tymy','Týmy','team/index.html'),('zebricky','Žebříčky','leaderboard/index.html'),('liga','Liga','liga/index.html')]
ZKRATKY=[('MIN','odehrané minuty'),('PTS','body'),('REB','doskoky'),('AST','asistence'),('STL','zisky'),('BLK','bloky'),('FG','střelba z&nbsp;pole, proměněné/vystřelené'),('3PT','trojky'),('FT','trestné hody'),('TO','ztráty'),('PF','osobní chyby'),('+/−','rozdíl skóre v&nbsp;době, kdy byl hráč na hřišti'),('DNP','hráč nenastoupil')]


class Stranky:
    """Zapisuje stránky se společným záhlavím, patičkou a náhledem pro sdílení."""

    def __init__(self):
        self.verze={};self.zapsane=set()
        for d in('css','js'):
            (OUT/'web'/d).mkdir(parents=True,exist_ok=True)
            for f in sorted((STATIC/'web'/d).glob('*.*')):
                b=f.read_bytes();(OUT/'web'/d/f.name).write_bytes(b);self.verze[f'{d}/{f.name}']=hashlib.md5(b).hexdigest()[:8]
        for f in('ikona.svg','ikona-180.png'): (OUT/'web'/f).write_bytes((STATIC/'web'/f).read_bytes())
        self.karty=cards.Karty()

    def __call__(self,cesta,titul,cur,popis,hlava,telo,skripty,karta=None,znaky=None,zapas=None):
        """karta: cesta obrázku pro sdílení, znaky: jeho nadpis a podtitul, zapas: data pro kartu zápasu"""
        koren='../'*cesta.count('/');e=html.escape
        adresa=WEB+re.sub(r'(^|/)index\.html$',r'\1',cesta)
        plny=titul if titul.startswith(NAZEV) else f'{titul} | {NAZEV}'
        obr=self.karty.zapas(karta,**zapas) if zapas else self.karty.obecna(karta or 'web',*(znaky or(POPISEK.capitalize(),'Střídání po minutách, střelba, nahrávky, srovnání sezón')))
        menu=''.join(f'<a href="{koren}{u}"{" aria-current=page" if k==cur else ""}>{n}</a>' for k,n,u in MENU)
        skripty=re.sub(r'src="(js/[a-z]+\.js)"',lambda m:f'src="{koren}web/{m[1]}?v={self.verze[m[1]]}"',skripty)
        t=f'''<!DOCTYPE html>
<html lang="cs"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover"><title>{e(plny)}</title>
<meta name="description" content="{e(popis)}"><link rel="canonical" href="{adresa}">
<meta property="og:site_name" content="{NAZEV}"><meta property="og:locale" content="cs_CZ"><meta property="og:type" content="website"><meta property="og:title" content="{e(titul)}"><meta property="og:description" content="{e(popis)}"><meta property="og:url" content="{adresa}">
<meta property="og:image" content="{WEB}{obr}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{koren}web/ikona.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="{koren}web/ikona-180.png">
<link rel="stylesheet" href="{koren}web/css/styl.css?v={self.verze['css/styl.css']}"><script>const KOREN="{koren}"</script><script src="{koren}web/js/spolecne.js?v={self.verze['js/spolecne.js']}"></script><script src="{koren}data/web/seznam-tymu.js"></script></head><body>
<header class="hlava">{brand.MINUTY}<div class="lista"><a class="znacka" href="{koren}index.html">{brand.KOS}<span>{brand.NAZEV}<small>{POPISEK}</small></span></a><label class="vsez" hidden><span>Sezóna</span><select></select></label><nav class="nav" aria-label="Hlavní navigace">{menu}</nav></div>
{hlava}</header>
{telo}
<footer class="pata">Data: FIBA LiveStats. <a href="https://github.com/michalberg/nbl-rotations">Kód na&nbsp;GitHubu</a></footer>
{skripty}</body></html>
'''
        f=OUT/cesta;f.parent.mkdir(parents=True,exist_ok=True);f.write_text(t,encoding='utf-8');self.zapsane.add(cesta)

    presmeruj=staticmethod(redirects.presmeruj)


def _zapasy(prestav):
    """Data zápasů: seznam pro celý web a minuty hráčů v přestavovaných sezónách"""
    znam={f'{s}/{f.stem}' for s in prestav for f in (SRC/'player'/s).glob('*.html')}
    Z=[];MIN={};j=players.j;(DATA/'zapasy').mkdir(parents=True,exist_ok=True)
    for z in load_games_json():
        i=z['game_id'];s=_date_to_season(z['date']);nova=s in prestav
        # hotové sezóny se v CI znovu nepočítají, stačí jejich data z webu
        g=json.loads((SRC/f'data/{i}.json').read_text() if nova else (DATA/f'zapasy/{i}.js').read_text(encoding='utf-8')[len('vykresli('):-1])
        Z.append(dict(i=i,d=z['date'],s=s,a=j(g['team1']['name']),b=j(g['team2']['name']),x=g['team1']['score'],y=g['team2']['score'],o=g.get('numOT',0),**({'bar':1} if not is_league_game(z) else {}),**({'f':f} if (f:=league.faze(z)) else {})))
        if not nova: continue
        for t in'12':
            for p in g['players'][t]:
                if p.get('firstName') and p.get('familyName'): p['slug']=f"{s}/{_slugify(g['team'+t]['name'])}-{_slugify(p['firstName'])}-{_slugify(p['familyName'])}"
                if p.get('slug') and p['slug'] not in znam: del p['slug']
                p.pop('shotStats',None)
                for m in p['minutes']: m['stats']={k:v for k,v in m['stats'].items() if v}
                if not p.get('isDNP'):
                    st=lambda m:0 if not(m['onCourt'] or m['pts']) else 5 if m['fullMinute'] else 4 if m['onCourtSeconds']>45 else 3 if m['onCourtSeconds']>30 else 2 if m['onCourtSeconds']>15 else 1
                    ctv=[]
                    for q in g['periods']:
                        ms=[m for m in p['minutes'] if q['startMinute']<=m['minute']<q['endMinute']];so={}
                        for m in ms:
                            for k,v in m['stats'].items(): so[k]=so.get(k,0)+v
                        ctv.append([sum(m['onCourtSeconds'] for m in ms),sum(m['plusMinus'] for m in ms if m['onCourt']),so])
                    MIN[i,p.get('firstName'),p.get('familyName')]=MIN[i,p['totalSeconds'],p['totalPlusMinus'],p['gameStats']['pts'],p['gameStats']['fga'],p['gameStats']['reb']]=([st(m)*100+m['pts'] for m in p['minutes']],ctv,[[round(m['onCourtSeconds']),m['plusMinus'],m['stats']] if m['onCourt'] or m['pts'] else 0 for m in p['minutes']],p.get('clutch'))
        for k in('lineups','ratings','assistPairs','teamPlusMinus'): g.pop(k,None)
        (DATA/f'zapasy/{i}.js').write_text('vykresli('+json.dumps(g,ensure_ascii=False,separators=(',',':'))+')',encoding='utf-8')
    Z.sort(key=lambda z:(z['d'],z['i']),reverse=True)
    return Z,MIN


def _stranky_zapasu(stranka,Z):
    tv=previews.prenosy(load_games_json());D=load_details()
    for z in Z:
        d='.\u00a0'.join(str(int(x)) for x in reversed(z['d'].split('-')))
        stranka(f"game/{z['i']}.html",f"{z['a']} {z['x']}:{z['y']} {z['b']}",'zapasy',f'Střídání po minutách, box score a vývoj skóre. NBL, {d}.',
          '<a class="zpet" href="../index.html">Všechny zápasy</a><div class="tabule"><div class="tym" id="t1"></div><div class="skore" id="skore"></div><div class="tym" id="t2"></div></div>',
          '<main data-zal="rotace"><div class="zal jen-mobil" id="zal" role="tablist"><button role="tab" data-z="rotace" aria-selected="true">Rotace</button><button role="tab" data-z="box" aria-selected="false">Box score</button><button role="tab" data-z="vyvoj" aria-selected="false">Vývoj</button><button role="tab" data-z="srov" aria-selected="false">Statistiky</button></div><p class="pozn" id="pozn" hidden></p><div id="tv"></div>'
          '<div id="s-hraci"><div id="posuv" role="group" aria-label="Posun grafu"><button id="vlevo" aria-label="Dřívější čtvrtina"></button><div id="draha"><i id="okno"></i></div><button id="vpravo" aria-label="Další čtvrtina"></button></div><div id="hraci"></div><p class="napoveda jen-rot">Jedno políčko je minuta, číslo v&nbsp;něm body hráče. Čím světlejší políčko, tím kratší část minuty byl na hřišti. Klepnutím na jméno hráče otevřeš statistiky po čtvrtinách.</p></div>'
          '<div class="dve"><section class="sekce" id="s-vyvoj"><h2>Vývoj skóre</h2><p id="stav"></p><div id="vyv"><div id="graf"></div></div><p id="lgd"></p><p id="clutch" hidden></p></section><div><section class="sekce" id="s-srov"><h2>Statistiky týmů</h2><div id="srovtab"></div></section>'+league.udaje(z,D)+'</div></div>'+
          '<details open><summary>Vysvětlení zkratek</summary><dl>'+''.join(f'<dt>{a}</dt><dd>{b}</dd>' for a,b in ZKRATKY)+'</dl></details></main><div id="tip" hidden></div>',
          f'<script>const STRANKA="{z["i"]}",SEZONA="{z["s"]}",TVCOM="{tv.get(z["i"],"")}",LETOS={int(z["s"]==Z[0]["s"])}</script><script src="js/tvcom.js"></script><script src="js/posuv.js"></script><script src="js/zapas.js"></script>',karta=f"game/{z['i']}",zapas=dict(z=z,datum=d))


def build_site(prestav):
    """prestav: sezóny, ke kterým generátor právě připravil mezivýsledky v build/"""
    print('\n=== Web ===')
    Z,MIN=_zapasy(prestav);sez=sorted({z['s'] for z in Z},reverse=True);stranka=Stranky()
    # úvodní stránka nese letošní zápasy, starší sezóny si načte až po výběru
    seznam={s:json.dumps([{k:v for k,v in z.items() if k not in('s','f')} for z in Z if z['s']==s],ensure_ascii=False,separators=(',',':')) for s in sez}
    for s in sez[1:]: (DATA/f'zapasy-{s}.js').write_text(f'nactiZapasy("{s}",{seznam[s]})',encoding='utf-8')
    stranka('index.html',f'{NAZEV} – {POPISEK}','zapasy','Střídání po minutách, podrobné statistiky střelby i nahrávek, srovnání s předchozí sezónou.',
      '<div class="uvod"><h1>Statistiky české basketbalové ligy</h1><p>Střídání po minutách, podrobné statistiky střelby i nahrávek, srovnání s předchozí sezónou.</p></div>',
      f'<main class="hracstr tymstr hrseznam zapstr"><div id="pristi" hidden></div><div class="nadp"><h2 id="nadpis">Zápasy</h2><div class="sezona" role="group" aria-label="Sezóna">{"".join(f"<button data-s={s}>{s}</button>" for s in sez)}</div><label class="vtym vzap"><span>Tým</span><select id="tym"></select></label></div>'
      '<div class="filtry"><div id="filtry"></div></div><div id="seznam"></div></main>',
      f'<script>const SEZ={json.dumps(sez)},ZAPASY={{"{sez[0]}":{seznam[sez[0]]}}}</script><script src="data/web/rozpis.js"></script><script src="js/zapasy.js"></script>')
    _stranky_zapasu(stranka,Z)
    vse,presmer=players.hraci(MIN,prestav);znam=set(vse)|set(presmer)
    players.stranky(stranka,vse,presmer,sez,prestav)
    tym,skupiny=teams.tymy(Z,znam,prestav);teams.stranky(stranka,tym,skupiny,sez)
    milestones.zapis(Z,vse)
    pristi=previews.stranky(stranka,Z,skupiny)
    if sez[0] in prestav: comparison.stranka(stranka,sez[0],znam)
    league.stranky(stranka,Z)
    leaderboards.stranka(stranka,sez,Z,znam,prestav)
    redirects.stare_adresy(sez,skupiny);osirele=redirects.osirele(stranka.zapsane)
    if osirele: print('  osiřelých stránek přesměrováno',osirele)
    print(f'  {len(Z)} zápasů, {pristi} před zápasem, {len(vse)} profilů hráčů, {len(skupiny)} týmů, nových obrázků {stranka.karty.nove}')
