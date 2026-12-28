"""Sestaví klikací modely stránek z dat v docs/data. Spuštění: .venv/bin/python navrh/sestav.py"""
import json,re,sys,unicodedata
from pathlib import Path
N=Path(__file__).parent;R=N.parent
sys.path[:0]=[str(R),str(N)]
from nbl_rotations.parser import parse_game
from nbl_rotations.generator import _build_pbp_events,_collect_player_stats
import hraci,tymy,srovnani,zebricky,prepocet,znacka
HOTOVE={'zapasy.html','zapas.html','hraci.html','hrac.html','tymy.html','tym.html','srovnani.html','zebricky.html'}
MENU=[('Zápasy','zapasy.html'),('Hráči','hraci.html'),('Týmy','tymy.html'),('Žebříčky','zebricky.html'),('Srovnání','srovnani.html')]
def odkaz(t,h,cur): return f'<a href="{h}"{" aria-current=page" if h==cur else ""}>{t}</a>' if h in HOTOVE else f'<a aria-disabled="true" title="Model této stránky se připravuje">{t}</a>'
def stranka(soubor,titul,cur,hlava,telo,skripty):
    v=lambda t:re.sub(r'((?:css|js)/[a-z]+\.(?:css|js))"',lambda m:f'{m[1]}?v={int((N/m[1]).stat().st_mtime)}"',t)
    (N/soubor).write_text(v(f'''<!DOCTYPE html>
<html lang="cs"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover"><title>{titul if titul.startswith('NBL data') else titul+' | NBL data'}</title>
<link rel="icon" href="ikona.svg" type="image/svg+xml"><link rel="stylesheet" href="css/styl.css"><script src="js/spolecne.js"></script></head><body>
<header class="hlava">{znacka.MINUTY}<div class="lista"><a class="znacka" href="zapasy.html">{znacka.KOS}<span>{znacka.NAZEV}<small>statistiky české basketbalové ligy</small></span></a><label class="vsez" hidden><span>Sezóna</span><select></select></label><nav class="nav" aria-label="Hlavní navigace">{"".join(odkaz(t,h,cur) for t,h in MENU)}</nav></div>
{hlava}</header>
{telo}
<footer class="pata">Data: FIBA LiveStats. <a href="https://github.com/michalberg/nbl-rotations">Kód na&nbsp;GitHubu</a></footer>
{skripty}</body></html>
'''),encoding='utf-8')
sl=lambda t:re.sub(r'^-|-$','',re.sub(r'[^a-z0-9]+','-',re.sub(r'[\u0300-\u036f]','',unicodedata.normalize('NFKD',t)).lower()))
def sezona(d): r,m=int(d[:4]),int(d[5:7]);r-=m<9;return f'{r}-{(r+1)%100:02d}'
def main():
    zd=N/'zdroj/docs';zdroje=[R/'games.json',R/'main.py',N/'prepocet.py',*(R/'nbl_rotations').glob('*.py'),*(R/'templates').glob('*.html'),*(R/'cache').glob('*.json'),*(R/'docs/data').glob('*.json')]  # cache a docs/data se mění i při pozdějším doplnění dat zápasu
    hot=N/'zdroj/hotovo'
    if not hot.exists() or hot.stat().st_mtime<max(f.stat().st_mtime for f in zdroje): prepocet.prepocti()
    H0={f'{f.parent.name}/{f.stem}' for f in (zd/'player').glob('20*/*.html')}
    Z=[];MIN={}
    (N/'data/zapasy').mkdir(parents=True,exist_ok=True)
    for z in json.load(open(R/'games.json')):
        g=json.load(open(R/f"docs/data/{z['game_id']}.json"));s=sezona(z['date'])
        # Vlastní akce hráče patří do své minuty i ve vteřině střídání a s koncovou sirénou
        ev=_build_pbp_events(parse_game(json.load(open(R/f"cache/{z['game_id']}.json")),z['game_id']));T=g['totalMinutes'];po={}
        for e in ev: po.setdefault((str(e.team_number),e.shirt_number,min(T-1,int(e.abs_time//60))),[]).append(e)
        for t in'12':
            for p in g['players'][t]:
                if p.get('firstName') and p.get('familyName'): p['slug']=f"{s}/{sl(g['team'+t]['name'])}-{sl(p['firstName'])}-{sl(p['familyName'])}"
                if p.get('slug') and p['slug'] not in H0: del p['slug']
                p.pop('shotStats',None)
                for m in p['minutes']:
                    m['stats']={k:v for k,v in _collect_player_stats(po.get((t,p['shirtNumber'],m['minute']),[]),p['shirtNumber'],int(t)).items() if v}
                    m['pts']=m['stats'].get('pts',0)
                if not p.get('isDNP'):
                    st=lambda m:0 if not(m['onCourt'] or m['pts']) else 5 if m['fullMinute'] else 4 if m['onCourtSeconds']>45 else 3 if m['onCourtSeconds']>30 else 2 if m['onCourtSeconds']>15 else 1
                    ctv=[]
                    for q in g['periods']:
                        ms=[m for m in p['minutes'] if q['startMinute']<=m['minute']<q['endMinute']];so={}
                        for m in ms:
                            for k,v in m['stats'].items(): so[k]=so.get(k,0)+v
                        ctv.append([sum(m['onCourtSeconds'] for m in ms),sum(m['plusMinus'] for m in ms if m['onCourt']),so])
                    MIN[z['game_id'],p.get('firstName'),p.get('familyName')]=MIN[z['game_id'],p['totalSeconds'],p['totalPlusMinus'],p['gameStats']['pts'],p['gameStats']['fga'],p['gameStats']['reb']]=([st(m)*100+m['pts'] for m in p['minutes']],ctv,[[round(m['onCourtSeconds']),m['plusMinus'],m['stats']] if m['onCourt'] or m['pts'] else 0 for m in p['minutes']])
        for k in('lineups','ratings','assistPairs','teamPlusMinus'): g.pop(k,None)
        (N/f"data/zapasy/{z['game_id']}.js").write_text('vykresli('+json.dumps(g,ensure_ascii=False,separators=(',',':'))+')',encoding='utf-8')
        j=lambda n:' '.join(n.split())
        Z.append(dict(i=z['game_id'],d=z['date'],s=s,a=j(g['team1']['name']),b=j(g['team2']['name']),x=g['team1']['score'],y=g['team2']['score'],o=g.get('numOT',0),**({'bar':1} if z['game_id'] in prepocet.BARAZ else {})))
    Z.sort(key=lambda z:(z['d'],z['i']),reverse=True)
    sez=sorted({z['s'] for z in Z},reverse=True)
    stranka('zapasy.html','NBL data – statistiky české basketbalové ligy','zapasy.html','<div class="uvod"><h1>Statistiky české basketbalové ligy</h1><p>Střídání po minutách, podrobné statistiky střelby i nahrávek, srovnání s předchozí sezonou.</p></div>',
      f'<main class="hracstr tymstr hrseznam zapstr"><div class="nadp"><h2 id="nadpis">Zápasy {sez[0]}</h2><div class="sezona" role="group" aria-label="Sezóna">{"".join(f"<button data-s={s}>{s}</button>" for s in sez)}</div></div>'
      '<div class="filtr"><label>Tým <select id="tym"></select></label></div><div class="filtry"><div id="filtry"></div></div><div id="seznam"></div></main>',
      f'<script>const ZAPASY={json.dumps(Z,ensure_ascii=False,separators=(",",":"))}</script><script src="js/zapasy.js"></script>')
    vysv=[('MIN','odehrané minuty'),('PTS','body'),('REB','doskoky'),('AST','asistence'),('STL','zisky'),('BLK','bloky'),('FG','střelba z&nbsp;pole, proměněné/vystřelené'),('3PT','trojky'),('FT','trestné hody'),('TO','ztráty'),('PF','osobní chyby'),('+/−','rozdíl skóre v&nbsp;době, kdy byl hráč na hřišti'),('DNP','hráč nenastoupil')]
    stranka('zapas.html','Zápas','zapasy.html','<a class="zpet" href="zapasy.html">Všechny zápasy</a><div class="tabule"><div class="tym" id="t1"></div><div class="skore" id="skore"></div><div class="tym" id="t2"></div></div>',
      '<main data-zal="rotace"><div class="zal jen-mobil" id="zal" role="tablist"><button role="tab" data-z="rotace" aria-selected="true">Rotace</button><button role="tab" data-z="box" aria-selected="false">Box score</button><button role="tab" data-z="vyvoj" aria-selected="false">Vývoj</button><button role="tab" data-z="srov" aria-selected="false">Statistiky</button></div><p class="pozn" id="pozn" hidden></p>'
      '<div id="s-hraci"><div id="posuv" role="group" aria-label="Posun grafu"><button id="vlevo" aria-label="Dřívější čtvrtina"></button><div id="draha"><i id="okno"></i></div><button id="vpravo" aria-label="Další čtvrtina"></button></div><div id="hraci"></div><p class="napoveda jen-rot">Jedno políčko je minuta, číslo v&nbsp;něm body hráče. Čím světlejší políčko, tím kratší část minuty byl na hřišti. Klepnutím na jméno hráče otevřeš statistiky po čtvrtinách.</p></div>'
      '<div class="dve"><section class="sekce" id="s-vyvoj"><h2>Vývoj skóre</h2><p id="stav"></p><div id="vyv"><div id="graf"></div></div><p id="lgd"></p></section><section class="sekce" id="s-srov"><h2>Statistiky týmů</h2><div id="srovtab"></div></section></div>'
      '<details open><summary>Vysvětlení zkratek</summary><dl>'+''.join(f'<dt>{a}</dt><dd>{b}</dd>' for a,b in vysv)+'</dl></details></main><div id="tip" hidden></div>',
      f'<script>const VYCHOZI="{Z[0]["i"]}",HRAC_HOTOVO={"true" if "hrac.html" in HOTOVE else "false"}</script><script src="js/posuv.js"></script><script src="js/zapas.js"></script>')
    znacka.ukazka(N)
    H,znam=hraci.hraci(MIN);hraci.stranky(stranka,H);tymy.stranky(stranka,*tymy.tymy(Z,znam));srovnani.stranka(stranka,sez[0],znam);zebricky.stranka(stranka,sez,Z,znam)
    print(len(Z),'zápasů',sez,'prodloužení:',[z['i'] for z in Z if z['o']][:4])
if __name__=='__main__': main()
