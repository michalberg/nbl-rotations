"""Stránka Žebříčky: hráči, výkony, zápasy, milníky."""
import html,json,re
from ..stats import load_season_log,merge_transfers
from .players import konst,mesto,j
from .paths import DATA,SRC as D
PRU=['ptsPerGame','rebPerGame','astPerGame','stlPerGame','blkPerGame','plusMinusPerGame','orebPerGame','drebPerGame','tovPerGame','pfPerGame','pfdPerGame','fg2PerGame','fg3PerGame','ftmPerGame','ftPerGame']
CIS=['gp','totalMinutes','pts','reb','oreb','dreb','ast','stl','blk','tov','pf','pfd','technical','fgm','fga','fg2m','fg2a','fg3m','fg3a','ftm','fta','plusMinus','fgPct','fg2Pct','fg3Pct','ftPct','tsPct','efgPct','usagePct','per','doubleDoubles','tripleDoubles','foulsOut','pts20','pts30','q1PerGame','q2PerGame','q3PerGame','q4PerGame','h1PerGame','h2PerGame']+PRU
VYK=dict(pts='Body',per='PER',pm='+/−',q1='1.&nbsp;čtvrtina',q2='2.&nbsp;čtvrtina',q3='3.&nbsp;čtvrtina',q4='4.&nbsp;čtvrtina',reb='Doskoky',oreb='Útočné doskoky',dreb='Obranné doskoky',ast='Asistence',stl='Zisky',blk='Bloky',tov='Ztráty',fgm='Proměněné střely z&nbsp;pole',fga='Vystřelené střely z&nbsp;pole',fg2m='Proměněné dvojky',fg2a='Vystřelené dvojky',fg3m='Proměněné trojky',fg3a='Vystřelené trojky',ftm='Proměněné trestné hody',fta='Vystřelené trestné hody',fg='FG%',fg2='2P%',fg3='3P%',ft='FT%')
MINP=dict(fg=10,fg2=10,fg3=5,ft=5)
text=lambda x:j(html.unescape(re.sub(r'<[^>]+>',' ',x)))
def radky(t): return [re.findall(r'<td[^>]*>(.*?)</td>',r,re.S) for r in re.findall(r'<tr[^>]*>(.*?)</tr>',t,re.S) if '<td' in r]
def odk(x,c):
    m=re.search(c+r'/([^"]+?)\.html',x);return m[1] if m else None
def oddily(h):
    for m in re.finditer(r'<div class="section-title">(.*?)</div>(.*?)(?=<div class="section-title">|</body>)',h,re.S): yield text(m[1]),radky(m[2])
def stranka(stranka,sez,Z,znam,prestav):
    V={};G={z['i']:z for z in Z}
    for s in prestav:
        cti=lambda c:(D/c).read_text(encoding='utf-8');pl=cti(f'stats/{s}/players.html');lb=cti(f'leaderboard/{s}/players.html')
        SM={}
        for t in konst(pl,'SHOT_PROFILE')['by_team'].values():  # po přestupu je hráč u obou týmů
            for p in t['players']: SM[p['slug']]=SM.get(p['slug'],0)+(p.get('dunk_made') or 0)
        zn=lambda x:x if x in znam else None
        L=[]
        for p in konst(lb,'PLAYERS'):
            if not p['gp']: continue
            L.append([zn(f"{s}/{p['slug']}"),j(p['firstName']+' '+p['familyName']),' → '.join(mesto(t) for t in p['teams']),*[p[k] for k in CIS],SM.get(p['slug'],0),{k:[b['value'],b['game_id']] for k,b in (p.get('best') or {}).items() if b and b.get('game_id')}])
        R=[[zn(f"{r['season']}/{r['slug']}"),j(r['first_name']+' '+r['family_name']),' → '.join(mesto(t) for t in r['team'].split(' → ')),r['on_min'],r['on_ortg'],r['on_drtg'],r['on_net'],r['off_net'],r['delta_net']] for r in konst(lb,'RATINGS')]
        A=konst(pl,'ASSIST_PAIRS_DATA');hr=lambda x:[zn(f"{x['season']}/{x['slug']}"),j(x['name']),mesto(x['team']),x['ast'],x['pts'],x.get('ast2') or 0,x.get('ast3') or 0]
        # nejlepší výkony v jednom zápase, stejná pravidla jako na dnešní stránce, deset jmen
        zaz={k:[] for k in VYK};td=[]
        for slug,p in merge_transfers(load_season_log(s)['players']).items():
            for g in p['games']:
                if g.get('isDNP'): continue
                n=lambda k:g.get(k) or 0;kdo=[zn(f'{s}/{slug}'),j(p['firstName']+' '+p['familyName']),mesto(g.get('team') or p['team']),g['game_id']]
                h={k:n(k) for k in VYK if k not in MINP};h['pm']=n('plus_minus');h['per']=sum(map(n,('pts','reb','ast','stl','blk')))-(n('fga')-n('fgm'))-(n('fta')-n('ftm'))-n('tov')
                for k,v in h.items(): zaz[k].append([*kdo,v])
                for k,m in MINP.items():
                    if n(k+'a')>=m: zaz[k].append([*kdo,round(n(k+'m')/n(k+'a')*100,1),f"{n(k+'m')}/{n(k+'a')}"])
                q=[(b,n(k)) for k,b in(('pts','PTS'),('reb','REB'),('ast','AST'),('stl','STL'),('blk','BLK'))]
                if sum(v>=10 for _,v in q)>=3: td.append([*kdo,', '.join(f'{b} {v}' for b,v in q if v>=9)])
        td.sort(key=lambda x:G[x[3]]['d'])
        zap=[];use=[]
        for n,r in oddily(cti(f'stats/{s}/top_games.html')):
            if n.startswith('Nejdelší'): use=[[(lambda x:zn(x))(odk(c[1],'player')),text(c[1]),mesto(text(c[2])),int(re.sub(r'\D','',text(c[3]))),odk(c[4],'game')] for c in r]
            else: zap.append([n,[[text(c[1]).replace(' - ',' – '),text(c[2]),text(c[3]),': '.join(mesto(x) for x in re.sub(r'^–$','',text(c[4])).split(': ')),odk(c[5],'game')] for c in r]])
        mil=[]
        if s==sez[0]:
            for n,r in oddily(cti(f'stats/{s}/milestones.html')):
                P=[]
                for c in r:
                    ma,cil=re.match(r'([\d.]+) → (\d+)',text(c[3])).groups();P.append([zn(odk(c[1],'player')),text(c[1]),' → '.join(mesto(t) for t in text(c[2]).split(' → ')),float(ma),int(cil),float(text(c[4])),float(text(c[5]))])
                mil.append([n,P])
        V[s]=dict(L=L,R=R,par=[[zn(f"{x['passer_season']}/{x['passer_slug']}"),j(x['passer_name']),zn(f"{x['scorer_season']}/{x['scorer_slug']}"),j(x['scorer_name']),mesto(x['team']),x['ast'],x['pts'],x.get('ast2') or 0,x.get('ast3') or 0,x['shared_min'],x['ast_per36']] for x in A['league']],nah=[hr(x) for x in A['best_passers']],stl=[hr(x) for x in A['best_scorers']],
            vyk={k:sorted(v,key=lambda x:-x[4] if k not in MINP else -int(x[5].split('/')[0])/int(x[5].split('/')[1]))[:10] for k,v in zaz.items()},td=td,zap=zap,use=use,mil=mil)
        i={x[3] for v in V[s]['vyk'].values() for x in v}|{x[3] for x in td}|{r[4] for _,b in zap for r in b}|{u[4] for u in use}|{b[1] for l in L for b in l[-1].values()}
        V[s]['g']={k:[G[k]['d'],mesto(G[k]['a']),mesto(G[k]['b']),G[k]['x'],G[k]['y']] for k in sorted(i)}
        (DATA/f'zebricky-{s}.js').write_text('nactiZeb('+json.dumps(dict(s=s,**V[s]),ensure_ascii=False,separators=(',',':'))+')',encoding='utf-8')
        print('žebříčky',s,len(L),'hráčů, bez profilu',sum(not l[0] for l in L),'milníky',sum(len(m[1]) for m in mil))
    vy=[('PTS, REB, AST','body, doskoky, asistence'),('FG, 2P, 3P, FT','střelba z&nbsp;pole, dvojky, trojky, trestné hody'),('eFG%, TS%','úspěšnost, která zohledňuje hodnotu trojek, u&nbsp;TS i&nbsp;trestné hody'),('USG%','podíl týmových útoků, které hráč zakončil, když byl na hřišti'),('PER','souhrnné hodnocení efektivity'),('+/−','rozdíl skóre v&nbsp;době, kdy byl hráč na hřišti'),('ORTG, DRTG','vstřelené a&nbsp;inkasované body na 100&nbsp;útoků'),('NET','rozdíl ORTG a&nbsp;DRTG')]
    zal=''.join(f'<button role="tab" data-z="{k}" aria-selected="{"true" if i==0 else "false"}">{n}</button>' for i,(k,n) in enumerate([('hr','Hráči'),('vyk','Výkony'),('zapy','Zápasy'),('mil','Milníky')]))
    stranka('leaderboard/index.html',f'Žebříčky NBL {sez[0]}','zebricky','Nejlepší hráči ligy, nejlepší výkony, rekordy zápasů a milníky.',f'<div class="titul"><h1 id="nadpis">Žebříčky NBL {sez[0]}</h1><div class="sezona" role="group" aria-label="Sezóna">{"".join(f"<button data-s={s}>{s}</button>" for s in sez)}</div></div>',
      f'<main data-zal="hr" class="hracstr tymstr srovstr zebstr"><div class="zal" id="zal" role="tablist">{zal}</div><div class="volba" id="skup" role="group" aria-label="Skupina statistik"></div><div class="filtry" id="volby"></div><p class="obd" id="popis"></p><div class="dva" id="obsah"></div>'
      '<details open><summary>Vysvětlení zkratek</summary><dl>'+''.join(f'<dt>{a}</dt><dd>{b}</dd>' for a,b in vy)+'</dl></details></main>',
      f'<script>const SEZ={json.dumps(sez)},CIS={json.dumps(CIS+["dunk"])},VYK={json.dumps(VYK,ensure_ascii=False)}</script><script src="js/tabulka.js"></script><script src="js/tymstat.js"></script><script src="js/milniky.js"></script><script src="js/zebricky.js"></script>')
