"""Stránka týmů a stránky jednotlivých týmů."""
import json,re,unicodedata
from ..lineups import aggregate_season_lineups,compute_season_onoff
from ..generator import _MIN_MINUTES,_slugify,unify_player_names
from .players import konst,mesto,j
from .paths import DATA,OUT,SRC
def clutch(g,n):
    """Clutch time jednoho zápasu z pohledu týmu n"""
    c=g.get('clutch')
    if not c: return {}
    S=lambda t,k:sum(p.get('clutch',{}).get('stats',{}).get(k,0) for p in g['players'][t]);o='21'[int(n)-1]
    return dict(c_sek=c['seconds'],c_od=c['start']['score'+n],c_ods=c['start']['score'+o],c_opp=S(o,'pts'),**{'c_'+k:S(n,k) for k in('pts','fgm','fga','fg3m','fg3a','ftm','fta','tov')})
def r1(v): return None if v is None else round(v,1)
def tymy(Z,znam,prestav):
    """Z: zápasy, znam: známé profily hráčů; prestav: sezóny s novými daty, ostatní se načtou z docs/"""
    vse={};Z=[z for z in Z if not z.get("bar")]
    for s in sorted({z['s'] for z in Z}):
        faze={z['i']:z['f'] for z in Z if z['s']==s and z.get('f')}
        if s not in prestav:
            f=DATA/f'tymy/{s}.js';vse[s]=json.loads(f.read_text(encoding='utf-8')[len('liga('):-1])
            if vse[s].get('faze')!=faze: vse[s]['faze']=faze;f.write_text('liga('+json.dumps(vse[s],ensure_ascii=False,separators=(',',':'))+')',encoding='utf-8')
            continue
        h=(SRC/f'stats/{s}/teams.html').read_text(encoding='utf-8');T=konst(h,'TEAMS_GAMES');C=konst(h,'COMPARE');SP=konst(h,'SHOT_PROFILE')['by_team'];AP=konst(h,'ASSIST_PAIRS')['by_team']
        hry=[json.load(open(SRC/f"data/{z['i']}.json")) for z in sorted((z for z in Z if z['s']==s),key=lambda z:(z['d'],z['i']))]
        unify_player_names(hry)  # stejná jména jako na stránkách hráčů, jmenovci v týmu celým jménem
        ck={(g['gameId'],_slugify(g['team'+n]['name'])):clutch(g,n) for g in hry for n in'12'}
        for sl,t in T.items():
            for g in t['games']: g.update(ck[g['game_id'],sl])
        K=sorted({k for t in T.values() for g in t['games'] for k in g if k!='opponent'});kc=sorted({k for t in (C or {}).get('teams',{}).values() for g in t['games'] for k in g})
        uplne=[g for g in hry if 'incomplete' not in g];oo=compute_season_onoff(uplne);L=aggregate_season_lineups(uplne,oo)
        zn=lambda t:t if t in znam else None
        sest=lambda c:[c['players'],c['minutes'],c['raw_ortg'],c['raw_drtg'],c['raw_net'],c['stabilized_net'],c['confidence']]
        kom={}
        for n in(2,3,4,5):
            a=sorted(([*sest(c),sl] for sl,t in L.items() for c in t['lineups'].get(n,[]) if c['minutes']>=_MIN_MINUTES[n]),key=lambda c:-c[5]);kom[n]=[a[:5],a[::-1][:5]]
        vse[s]=dict(s=s,klice=K,tymy={sl:dict(n=j(t['name']),k=mesto(t['name']),g=[[g.get(k) for k in K] for g in t['games']]) for sl,t in T.items()},
            zap=[[z['i'],z['d'],_slugify(g['team1']['name']),_slugify(g['team2']['name']),z['x'],z['y'],z['o']] for z,g in ((z,next(g for g in hry if g['gameId']==z['i'])) for z in Z if z['s']==s)],
            srov=dict(s=C['season'],do=C['cutoff'],klice=kc,tymy={sl:dict(n=j(t['name']),g=[[g.get(k) for k in kc] for g in t['games']]) for sl,t in C['teams'].items()}) if C and C.get('teams') else None,kom=kom,min=_MIN_MINUTES,faze=faze)
        d=DATA/'tymy'/s;d.mkdir(parents=True,exist_ok=True)
        (DATA/f'tymy/{s}.js').write_text('liga('+json.dumps(vse[s],ensure_ascii=False,separators=(',',':'))+')',encoding='utf-8')
        for sl,t in T.items():
            f=SRC/f'data/team/{s}/{sl}.json';hr=json.load(open(f))['players'] if f.exists() else [];jm={}
            for g in uplne:
                for n in'12':
                    if _slugify(g['team'+n]['name'])==sl:
                        for p in g['players'][n]: jm[p['name']]=next((x for x in(f"{s}/{sl}-{_slugify(p.get('firstName') or '')}-{_slugify(p.get('familyName') or '')}",) if x in znam),jm.get(p['name']))
            cl={}
            for g in uplne:
                for n in'12':
                    if _slugify(g['team'+n]['name'])!=sl: continue
                    for p in g['players'][n]:
                        if not p.get('clutch'): continue
                        r=cl.setdefault(jm.get(p['name']) or p['name'],[jm.get(p['name']),j(f"{p.get('firstName') or ''} {p.get('familyName') or ''}") or p['name'],*[0]*9]);c=p['clutch']
                        for i,v in enumerate([c['seconds'],c['plusMinus'],*[c['stats'].get(k,0) for k in('pts','fgm','fga','fg3m','fg3a','ftm','fta')]]): r[i+2]+=v
            on=[]
            for key,o in oo.items():
                if not key.startswith(sl+'|'): continue
                a,b=o['on'],o['off'];jn=key[len(sl)+1:]
                if a['poss']<=0 or a['opp_poss']<=0: continue
                ra=[r1(a['pts']/a['poss']*100),r1(a['opp_pts']/a['opp_poss']*100)];ok=b['poss']>0 and b['opp_poss']>0;rb=[r1(b['pts']/b['poss']*100),r1(b['opp_pts']/b['opp_poss']*100)] if ok else [None]*2
                on.append([jn,jm.get(jn),a['minutes'],*ra,r1(ra[0]-ra[1]),b['minutes'] if ok else None,*rb,r1(rb[0]-rb[1]) if ok else None,r1(ra[0]-ra[1]-rb[0]+rb[1]) if ok else None])
            A=lambda p:p['seasonAverages'];Q=['pts','reb','ast','stl','blk','fgPct','fg3Pct','ftPct','tov','pf','plusMinus']
            on.sort(key=lambda r:(-r[2],r[0]))
            X=dict(sl=sl,s=s,n=j(t['name']),cl=sorted(cl.values(),key=lambda r:(-r[2],r[1])),min=L.get(sl,{}).get('total_minutes',0),on=on,sest={n:[sest(c) for c in L.get(sl,{}).get('lineups',{}).get(n,[]) if c['minutes']>=_MIN_MINUTES[n]] for n in(2,3,4,5)},
                hr=[[zn(f"{s}/{p['playerSlug']}"),j(p['firstName']+' '+p['familyName']),j(p['familyName']),p['gp'],A(p)['minPerGame'],*[A(p)[k] for k in Q]] for p in hr if p['gp']],
                par=[[p['passer_name'],zn(f"{s}/{p['passer_slug']}"),p['scorer_name'],zn(f"{s}/{p['scorer_slug']}"),p['ast'],p['ast2'],p['ast3'],p['pts'],p['shared_min'],p.get('ast_per36'),p.get('pts_per36')] for p in next((v for k,v in AP.items() if _slugify(k)==sl),[])],
                strel=[{**{k:p[k] for k in('name','gp','atrim_att','atrim_made','dunk_att','dunk_made','midrange_att','midrange_made','fg3_att','fg3_made','total_fga')},'id':zn(f"{s}/{p['slug']}")} for p in SP.get(sl,{}).get('players',[])])
            (d/f'{sl}.js').write_text('tym('+json.dumps(X,ensure_ascii=False,separators=(',',':'))+')',encoding='utf-8')
    # tentýž tým v jiných sezónách: dvojice sousedních sezón se spojí do jedné skupiny
    M={f'{s}/{sl}':[f'{s}/{sl}'] for s in vse for sl in vse[s]['tymy']}
    for s,v in vse.items():
        for sl in v['tymy']:
            c=(v['srov'] or {}).get('tymy',{}).get(sl)
            if c:
                p=next((q for q,t in vse.get(v['srov']['s'],{'tymy':{}})['tymy'].items() if t['n']==c['n']),None)
                if p and M[a:=f'{s}/{sl}'] is not M[b:=f"{v['srov']['s']}/{p}"]:
                    g=sorted({*M[a],*M[b]},reverse=True)
                    for x in g: M[x]=g
    # seznam týmů pro odkazy a výběr týmu na všech stránkách
    abc=lambda t:unicodedata.normalize('NFD',t[2]).casefold()
    (DATA/'seznam-tymu.js').write_text('const TYMY='+json.dumps({s:sorted(([sl,t['n'],t['k']] for sl,t in v['tymy'].items()),key=abc) for s,v in vse.items()},ensure_ascii=False,separators=(',',':')),encoding='utf-8')
    print('týmů',{s:len(v['tymy']) for s,v in vse.items()})
    return vse,M
VYSV=[('Z, V, P','zápasy, výhry, prohry'),('PTS, REB, AST','body, doskoky, asistence'),('OREB, DREB','útočné a&nbsp;obranné doskoky'),('STL, BLK, TO','zisky, bloky, ztráty'),('PF, PFD','osobní chyby, získané fauly'),('FG%, 2P%, 3P%, FT%','úspěšnost střelby z&nbsp;pole, dvojek, trojek a&nbsp;trestných hodů'),('eFG%, TS%','úspěšnost, která zohledňuje hodnotu trojek, u&nbsp;TS i&nbsp;trestné hody'),('DD, TD','double-double, triple-double'),('Pace','počet útoků týmu za 40&nbsp;minut'),('ORTG, DRTG','vstřelené a&nbsp;inkasované body na 100&nbsp;útoků'),('NET','rozdíl ORTG a&nbsp;DRTG'),('Clutch time','posledních 5&nbsp;minut 4.&nbsp;čtvrtiny a&nbsp;prodloužení, dokud je rozdíl skóre do 5&nbsp;bodů')]
STAB='<details open class="stab"><summary>Co je stabilizovaný NET</summary><p>Čísla sestav s&nbsp;málo minutami hodně kolísají. Sestava s&nbsp;NET +25 za 30&nbsp;minut mohla mít prostě štěstí. Stabilizovaný NET proto spojuje naměřenou hodnotu s&nbsp;očekáváním, které vychází ze síly týmu a&nbsp;z&nbsp;toho, jak se mu daří s&nbsp;jednotlivými hráči na hřišti. Čím víc minut spolu sestava odehrála, tím větší váhu mají naměřená čísla: při 85&nbsp;minutách je to půl na půl.</p><p>Spolehlivost: nízká znamená váhu dat do 35&nbsp;%, střední 35–55&nbsp;%, vysoká 55–70&nbsp;%, velmi vysoká nad 70&nbsp;%.</p></details>'
VYBER='<label class="vtym"><span>Přejít na tým</span><select id="vtym"></select></label>'
def stranky(stranka,vse,M,sez):
    zk='<details open><summary>Vysvětlení zkratek</summary><dl>'+''.join(f'<dt>{a}</dt><dd>{b}</dd>' for a,b in VYSV)+'</dl></details></main><div id="tip" hidden></div>'
    zal=lambda Q:'<div class="zal" id="zal" role="tablist">'+''.join(f'<button role="tab" data-z="{k}" aria-selected="{"true" if i==0 else "false"}">{n}</button>' for i,(k,n) in enumerate(Q))+'</div>'
    js='<script src="js/tabulka.js"></script><script src="js/tymstat.js"></script>'
    stranka('team/index.html',f'Týmy NBL {sez[0]}','tymy','Tabulka ligy, statistiky týmů a nejlepší sestavy.',f'<div class="titul"><h1 id="nadpis">Týmy NBL</h1><div class="sezona" role="group" aria-label="Sezóna">{"".join(f"<button data-s={s}>{s}</button>" for s in sez)}</div>{VYBER}</div>',
      '<main data-zal="tab" class="hracstr tymstr">'+zal([('tab','Tabulka'),('stat','Statistiky'),('sest','Sestavy')])+'<div data-s="tab"><div class="volba sk2" id="cast" role="group" aria-label="Část sezóny" hidden></div><div id="liga"></div><p class="napoveda" id="lpozn"></p></div>'
      '<div data-s="stat"><div class="volba" id="skup" role="group" aria-label="Skupina statistik"></div><div class="filtry"><div id="filtry"></div><div id="srovnat"></div></div><p class="obd" id="obd"></p><div id="stat"></div></div>'
      f'<div data-s="sest"><div class="volba sk2" id="vel" role="group" aria-label="Velikost sestavy"></div><p class="obd" id="spozn"></p><div class="dva" id="sest"></div>{STAB}</div>'+zk,
      f'<script>const SEZ={json.dumps(sez)}</script>{js}<script src="js/tymy.js"></script>')
    for i,S in M.items():
        s,sl=i.split('/');n=vse[s]['tymy'][sl]['n']
        stranka(f'team/{i}.html',f'{n} {s}','tymy',f'Zápasy, hráči, střelba, sestavy a nahrávky týmu v sezóně {s}.','<a class="zpet" href="../index.html">Všechny týmy</a><div class="osoba"><div><h1 id="jmeno"></h1><p id="kde"></p></div>'+VYBER+'<div class="sezona" id="sez" hidden></div></div><div class="cisla" id="cisla"></div>',
      '<main data-zal="zap" class="hracstr tymstr">'+zal([('zap','Zápasy'),('hr','Hráči'),('stat','Statistiky'),('strelba','Střelba'),('sest','Sestavy'),('nahr','Nahrávky'),('clutch','Clutch time'),*([('zkus','Zkušenosti')] if s==sez[0] else [])])+
      f'<div data-s="zap" id="p-zap"></div><div data-s="hr" id="p-hr"></div><div data-s="stat" id="p-stat"></div><div data-s="strelba" id="p-strelba"></div><div data-s="sest"><div class="volba sk2" id="vel" role="group" aria-label="Velikost sestavy"></div><p class="obd" id="spozn"></p><div id="sest"></div>{STAB}</div><div data-s="nahr" id="p-nahr"></div><div data-s="clutch" id="p-clutch"></div><div data-s="zkus" id="p-zkus"></div>'+zk,
      f'<script>const STRANKA="{i}",SEZONY={json.dumps(S)}</script>{js}<script src="js/tym.js"></script>',karta=f'team/{i}',znaky=[n,f'Statistiky týmu, sezóna {s}'])
