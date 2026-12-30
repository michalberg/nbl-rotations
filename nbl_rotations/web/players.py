"""Seznam hráčů a stránky hráčů."""
import json,re
from collections import Counter
from ..generator import player_key
from .paths import DATA,OUT,SRC
MESTA=[('Děčín','Děčín'),('Plzeň','Plzeň'),('USK','USK Praha'),('Slavia','Slavia'),('Opava','Opava'),('Ostrava','Ostrava'),('Pardubice','Pardubice'),('Brno','Brno'),('Ústí','Ústí'),('Písek','Písek'),('Olomouc','Olomouc'),('Jindřichův','J.\u00a0Hradec'),('Hradec','Hradec'),('sokoli','Hradec'),('Svitavy','Svitavy'),('Nymburk','Nymburk'),('Kolín','Kolín'),('Zlín','Zlín')]
j=lambda t:' '.join(t.split())
def mesto(t): return next((k for h,k in MESTA if h in t),j(t))
def konst(h,n):
    m=re.search(rf'const {n} = ',h)
    return json.JSONDecoder().raw_decode(h,m.end())[0] if m else None
VYSV=[('Z','odehrané zápasy'),('MIN','minuty'),('PTS','body'),('REB','doskoky, z&nbsp;toho OREB útočné a&nbsp;DREB obranné'),('AST','asistence'),('STL','zisky'),('BLK','bloky'),('TO','ztráty'),('+/−','rozdíl skóre v&nbsp;době, kdy byl hráč na hřišti'),('PER','souhrnné hodnocení efektivity'),('FG','střelba z&nbsp;pole'),('2PT, 3PT','dvojky, trojky'),('FT','trestné hody'),('eFG','úspěšnost střelby, která zohledňuje vyšší hodnotu trojek'),('TS','úspěšnost střelby včetně trojek a&nbsp;trestných hodů'),('PF, PFD','osobní chyby, získané fauly'),('ORTG, DRTG','vstřelené a&nbsp;inkasované body týmu na 100&nbsp;útoků'),('NET','rozdíl ORTG a&nbsp;DRTG')]
STAT=['pts','reb','oreb','dreb','ast','stl','blk','tov','pf','pfd','technical','fgm','fga','fg2m','fg2a','fg3m','fg3a','ftm','fta']
def hraci(MIN,prestav):
    """MIN: (zápas, jméno, příjmení) -> minuty a čtvrtiny; prestav: sezóny s novými daty, ostatní se načtou z docs/"""
    vse={};presmer={};chybi=[];mest=set()
    for d in sorted((DATA/'hraci').glob('20*')):
        if d.name in prestav: continue
        for f in sorted(d.glob('*.js')):
            t=f.read_text(encoding='utf-8');x=json.loads(t[len('vykresli('):-1]);vse[x['id']]=x
        for f in sorted((OUT/'player'/d.name).glob('*.html')):
            m=re.search(r'http-equiv="refresh" content="0; url=([^".]+)\.html"',f.read_text(encoding='utf-8'))
            if m: presmer[f'{d.name}/{f.stem}']=f'{d.name}/{m[1]}'
    for f in sorted(f for s in prestav for f in (SRC/'player'/s).glob('*.html')):
        h=f.read_text(encoding='utf-8');s=f.parent.name
        if 'const PLAYER_GAMES' not in h:
            presmer[f'{s}/{f.stem}']=f"{s}/{re.search(r'url=([^.]+).html',h)[1]}";continue
        p=json.load(open(SRC/f'data/player/{s}/{f.stem}.json'));hry=[]
        for g in p['games']:
            mest.add(mesto(g['opponent']));e=dict(i=g['gameId'],d=g['date'],t=j(g['teamName']),o=j(g['opponent']),k=mesto(g['opponent']),h=int(g['isHome']),sc=g['score'],ot=g['numOT'])
            if g['isDNP']: e['dnp']=1
            else:
                m=MIN.get((g['gameId'],p['firstName'],p['familyName'])) or MIN.get((g['gameId'],g['totalSeconds'],g['totalPlusMinus'],g['gameStats']['pts'],g['gameStats']['fga'],g['gameStats']['reb']))  # jméno bývá v zápisech psané různě
                if not m: chybi.append((f.stem,g['gameId']));m=([],[],[],None)
                e.update(sec=g['totalSeconds'],pm=g['totalPlusMinus'],s={k:g['gameStats'][k] for k in STAT if g['gameStats'].get(k)},m=m[0],q=m[1],mi=m[2],sh=g.get('shotStats'),**({'c':m[3]} if m[3] else {}))
            hry.append(e)
        hry.sort(key=lambda e:(e['d'],e['i']))
        c=konst(h,'COMPARE')
        if c: c['games']=[{**{k:g.get(k,0) for k in STAT},'date':g['date'],'sec':g.get('minutes_seconds',0),'pm':g.get('plus_minus',0),'team':j(g.get('team','')),**{q:g.get(q,0) for q in('q1','q2','q3','q4')}} for g in c['games'] if not g.get('isDNP')]
        vse[f'{s}/{f.stem}']=dict(id=f'{s}/{f.stem}',s=s,jm=j(p['firstName']+' '+p['familyName']),pr=j(p['familyName']),tymy=[j(t) for t in p['teams']],hry=hry,srov=c,
            bil={j(k):v for k,v in konst(h,'TEAM_RECORDS').items() if k in p['teams']},neup=[{**x,'team':j(x['team'])} for x in konst(h,'RESULTS_ONLY')],
            onoff=konst(h,'ONOFF_DATA'),petky=konst(h,'BEST_QUINTETS'),useky=konst(h,'TOP_STINTS'),dvojice=konst(h,'PLAYER_PAIRS'),kr=next((n for n,c in Counter(n for q in konst(h,'BEST_QUINTETS') for n in q['players']).items() if c==len(konst(h,'BEST_QUINTETS')) and (n.split('. ')[-1].lower()==j(p['familyName']).lower() or n==j(p['firstName']+' '+p['familyName']))),''),pru=p['seasonAverages'],gp=p['seasonTotals']['gp'])
    # tentýž hráč v dalších sezónách, i když ho zdroj píše jinak
    osoby={}
    for x in vse.values(): osoby.setdefault(player_key(x['jm'],''),[]).append(x)
    for O in osoby.values():
        O.sort(key=lambda y:y['s'],reverse=True);kar=kariera(O);sou=souperi(O)
        for x in O: x['sez']=[{'s':y['s'],'id':y['id']} for y in O];x['kar']=kar;x['sou']=sou
    # srovnání s minulou sezónou z přepočtených dat
    for x in vse.values():
        c=x['srov'];m=next((y for y in vse.values() if c and y['jm']==x['jm'] and y['s']==c['season']),None)
        if m: c['games']=[dict(date=e['d'],sec=e['sec'],pm=e['pm'],team=e['t'],**e['s'],**{f'q{i+1}':q[2].get('pts',0) for i,q in enumerate(e['q'][:4])}) for e in m['hry'] if not e.get('dnp')]
        if not c or not c['games']: x['srov']=None
    for s in prestav: poradi_clutch(vse,s);percentily(vse,s)
    for x in vse.values():
        d=DATA/'hraci'/x['s'];d.mkdir(parents=True,exist_ok=True)
        (DATA/f"hraci/{x['id']}.js").write_text('vykresli('+json.dumps({k:v for k,v in x.items() if k not in('pru','pr')},ensure_ascii=False,separators=(',',':'))+')',encoding='utf-8')
    # stránky podle dřívějšího zápisu jména by se příště načetly jako další hráči
    for f in (DATA/'hraci').glob('*/*.js'):
        if f'{f.parent.name}/{f.stem}' not in vse: f.unlink()
    print(len(vse),'hráčů, přesměrování',len(presmer),', bez minut',len(chybi),chybi[:3])
    return vse,presmer
KAR=['sec','pts','reb','oreb','dreb','ast','stl','blk','tov','pf','fgm','fga','fg2m','fg2a','fg3m','fg3a','ftm','fta','pm']
MAXIMA=['pts','reb','ast','stl','blk','fg3m','sec','pm']
def kariera(O):
    """Součty hráče po sezónách a týmech a jeho kariérní maxima; O: jeho profily od nejnovějšího"""
    R=[];M={}
    for x in reversed(O):
        T={}
        for e in x['hry']:
            if e.get('dnp'): continue
            h={**e['s'],'sec':round(e['sec']),'pm':e['pm']};t=T.setdefault(e['t'],[0]*(len(KAR)+1));t[0]+=1
            for i,k in enumerate(KAR,1): t[i]+=h.get(k,0)
            for k in MAXIMA:
                if h.get(k,0)>M.get(k,[0])[0]: M[k]=[h[k],e['i'],e['d'],e['k'],e['h'],x['s']]
        if T: R.append([x['s'],x['id'],[[t,mesto(t),*v] for t,v in T.items()]])
    return dict(K=['z',*KAR],R=R,M=M)
def souperi(O):
    """Součty hráče proti jednotlivým soupeřům po sezónách; klub, který změnil název, zůstává jedním soupeřem"""
    R=[]
    for x in reversed(O):
        T={}
        for e in x['hry']:
            if e.get('dnp'): continue
            h={**e['s'],'sec':round(e['sec']),'pm':e['pm']};t=T.setdefault(e['k'],[0]*(len(KAR)+3));a,b=map(int,e['sc'].split(':'))
            t[0]+=1;t[1]+=a>b;t[2]+=a<b
            for i,k in enumerate(KAR,3): t[i]+=h.get(k,0)
        R+=[[k,x['s'],*v] for k,v in T.items()]
    return dict(K=['z','v','p',*KAR],S=R)
def clutch(hry):
    """Součet clutch time ze zápasů hráče"""
    C=[e['c'] for e in hry if e.get('c')];S=lambda k:sum(c['stats'].get(k,0) for c in C);pc=lambda a,b:round(a/b*100,1) if b else None
    return dict(c_z=sum(c['seconds']>0 for c in C),c_sek=sum(c['seconds'] for c in C),**{'c_'+k:S(k) for k in('pts','fgm','fga','fg3m','fg3a','ftm','fta','reb','ast','tov')},
        c_fgP=pc(S('fgm'),S('fga')),c_fg3P=pc(S('fg3m'),S('fg3a')),c_ftP=pc(S('ftm'),S('fta')),c_pm=sum(c['plusMinus'] for c in C))
def poradi_clutch(vse,s):
    """Pořadí v clutch time mezi hráči s aspoň 10 minutami; úspěšnost až od 5 pokusů"""
    V={i:c for i,x in vse.items() if x['s']==s and (c:=clutch(x['hry']))['c_sek']>=600}
    POK={'c_fgP':'c_fga','c_fg3P':'c_fg3a','c_ftP':'c_fta'}
    for i,c in V.items():
        r={'n':len(V)}
        for k in('pts','reb','ast','pm','fgP','fg3P','ftP'):
            k='c_'+k;H=[v[k] for v in V.values() if k not in POK or v[POK[k]]>=5]
            if k not in POK or c[POK[k]]>=5: r[k[2:]]=1+sum(v>c[k] for v in H)
        vse[i]['cr']=r
def percentily(vse,s):
    """Kolik procent srovnávaných hráčů je horších; jen hráči s aspoň 10 minutami na zápas a třetinou zápasů"""
    V={}
    for i,x in vse.items():
        H=[e for e in x['hry'] if not e.get('dnp')]
        if x['s']==s and H: V[i]=(H,len(H),sum(e['sec'] for e in H)/len(H))
    mx=max((v[1] for v in V.values()),default=0);R={}
    for i,(H,n,m) in V.items():
        if m<600 or n*3<mx: continue
        S={k:sum(e['s'].get(k,0) for e in H) for k in STAT};r={k:S[k]/n for k in('pts','reb','oreb','dreb','ast','stl','blk','pfd')}
        r.update(tov=-S['tov']/n,pf=-S['pf']/n,pm=sum(e['pm'] for e in H)/n)
        r['per']=(sum(S[k] for k in('pts','reb','ast','stl','blk'))-(S['fga']-S['fgm'])-(S['fta']-S['ftm'])-S['tov'])/n
        # úspěšnost až od jednoho pokusu na zápas
        for k in('fg','fg2','fg3','ft'):
            if S[k+'a']>=n: r[k]=S[k+'m']/S[k+'a']
        if S['fga']>=n: r.update(efg=(S['fgm']+.5*S['fg3m'])/S['fga'],ts=S['pts']/2/(S['fga']+.44*S['fta']))
        R[i]={k:round(v,6) for k,v in r.items()}
    for i,r in R.items():
        p={}
        for k,v in r.items():
            J=[q[k] for h,q in R.items() if h!=i and k in q]
            if J: p[k]=int((sum(y<v for y in J)+.5*sum(y==v for y in J))/len(J)*100+.5)
        vse[i]['pct']=dict(n=len(R),**p)
def seznam(s,vse):
    """data/hraci-seznam-{s}.js: všechny skupiny statistik hráčů, hodnoty z dnešní stránky Statistiky hráčů"""
    h=(SRC/f'stats/{s}/players.html').read_text(encoding='utf-8');P=konst(h,'PLAYERS');C=konst(h,'COMPARE');G=konst(h,'GAME_META')
    R={r['slug']:r for r in konst(h,'RATINGS')};S={}
    for t in konst(h,'SHOT_PROFILE')['by_team'].values():
        for x in t['players']:
            y=S.setdefault(x['slug'],{})
            for k,v in x.items():
                if isinstance(v,(int,float)): y[k]=y.get(k,0)+v
    pc=lambda a,b: round(a/b*100,1) if b else None
    B=['pts','reb','ast','stl','blk','fg3m','ftm','minutes_seconds','plus_minus'];L=[];hry=set()
    for p in P:
        if not p['gp']: continue
        x=S.get(p['slug'],{});g=lambda k:x.get(k,0);A=g('atrim_att')+g('midrange_att')+g('fg3_att')
        b={k:[v['value'],v['game_id']] for k,v in p['best'].items() if k in B and v and v.get('game_id') and v['value'] not in(None,-9999)};hry|={v[1] for v in b.values()}
        L.append({**{k:v for k,v in p.items() if not isinstance(v,(list,dict)) and k not in('firstName','familyName','team') and not k.startswith('max')},
            'jm':j(p['firstName']+' '+p['familyName']),'pr':j(p['familyName']),'teams':[mesto(t) for t in p['teams']],'best':b,**{'r_'+k:R.get(p['slug'],{}).get(k) for k in('on_min','on_ortg','on_drtg','on_net','off_min','off_ortg','off_drtg','off_net','delta_net')},
            'sme':g('dunk_made'),'smeA':g('dunk_att'),'smeP':pc(g('dunk_made'),g('dunk_att')),'smeZ':round(g('dunk_made')/p['gp'],2),'stA':g('total_fga'),
            'kosR':pc(g('atrim_att'),g('total_fga')),'kosF':pc(g('atrim_made'),g('atrim_att')),'strR':pc(g('midrange_att'),g('total_fga')),'strF':pc(g('midrange_made'),g('midrange_att')),'troR':pc(g('fg3_att'),g('total_fga')),'troF':pc(g('fg3_made'),g('fg3_att')),
            'uzeR':pc(g('paint_att'),g('total_fga')),'scR':pc(g('secondchance_fg_att'),g('total_fga')),'ftoR':pc(g('fromturnover_fg_att'),g('total_fga')),'blR':pc(g('blocked_att'),g('total_fga')),**clutch(vse[f"{s}/{p['slug']}"]['hry'])})
    K=list(L[0]);z={i:f"{int(G[i]['date'][8:])}. {int(G[i]['date'][5:7])}. {mesto(G[i]['team1'])} – {mesto(G[i]['team2'])} {G[i]['score1']}:{G[i]['score2']}" for i in sorted(hry) if i in G}
    MZ={'fgPct':'fga','fg2Pct':'fg2a','fg3Pct':'fg3a','ftPct':'fta'}  # bez pokusu není co srovnávat
    cis=lambda d:d and {k:v for k,v in d.items() if (k.endswith('PerGame') or k.endswith('Pct') or k=='per') and not(k in MZ and not d.get(MZ[k]))}
    D=dict(s=s,K=K,P=[[x[k] for k in K] for x in L],z=z,C=C and dict(s=C['season'],do=C['cutoff'],h={k:dict(celek=cis(v.get('full')),datum=cis(v.get('date'))) for k,v in C['players'].items()}))
    (DATA/f'hraci-seznam-{s}.js').write_text('nactiHrace('+json.dumps(D,ensure_ascii=False,separators=(',',':'))+')',encoding='utf-8')
    print('seznam hráčů',s,len(L))
def stranky(stranka,vse,presmer,sez,prestav):
    for x in prestav: seznam(x,vse)
    vy=[('Z, MIN','odehrané zápasy, minuty'),('PTS, REB, AST','body, doskoky, asistence'),('OREB, DREB','útočné a&nbsp;obranné doskoky'),('STL, BLK, TO','zisky, bloky, ztráty'),('PF, PFD','osobní chyby, získané fauly'),('FG, 2P, 3P, FT','střelba z&nbsp;pole, dvojky, trojky, trestné hody'),('eFG%, TS%','úspěšnost, která zohledňuje hodnotu trojek, u&nbsp;TS i&nbsp;trestné hody'),('USG%','podíl týmových útoků, které hráč zakončil, když byl na hřišti'),('PER','souhrnné hodnocení efektivity'),('+/−','rozdíl skóre v&nbsp;době, kdy byl hráč na hřišti'),('DD, TD','double-double, triple-double'),('ORTG, DRTG','vstřelené a&nbsp;inkasované body týmu na 100&nbsp;útoků'),('NET','rozdíl ORTG a&nbsp;DRTG'),('Clutch time','posledních 5&nbsp;minut 4.&nbsp;čtvrtiny a&nbsp;prodloužení, dokud je rozdíl skóre do 5&nbsp;bodů')]
    stranka('player/index.html',f'Hráči NBL {sez[0]}','hraci','Statistiky všech hráčů ligy: základní, střelba, pokročilé, po čtvrtinách i s hráčem na hřišti.',f'<div class="titul"><h1 id="nadpis">Hráči NBL</h1><div class="sezona" role="group" aria-label="Sezóna">{"".join(f"<button data-s={s}>{s}</button>" for s in sez)}</div></div>',
      '<main class="hracstr tymstr hrseznam"><div class="filtr"><label>Jméno <input id="hledej" type="search" autocomplete="off" spellcheck="false"></label><label>Tým <select id="tym"></select></label></div><div class="volba" id="skup" role="group" aria-label="Skupina statistik"></div><div class="filtry"><div id="filtry"></div><div id="srovnat"></div></div><p class="obd" id="obd"></p><div id="stat"></div><p class="napoveda" id="nic" hidden>Žádný hráč neodpovídá výběru.</p><details open><summary>Vysvětlení zkratek</summary><dl>'+''.join(f'<dt>{a}</dt><dd>{b}</dd>' for a,b in vy)+'</dl></details></main>',
      f'<script>const SEZ={json.dumps(sez)}</script><script src="js/tabulka.js"></script><script src="js/tymstat.js"></script><script src="js/hraci.js"></script>')
    zal=[('stat','Statistiky'),('rotace','Zápasy'),('forma','Forma'),('strelba','Střelba'),('spolu','Spoluhráči'),('max','Nejlepší výkony'),('clutch','Clutch time'),('kar','Kariéra'),('sou','Soupeři')]
    for x in vse.values(): stranka(f"player/{x['id']}.html",f"{x['jm']}, {x['tymy'][-1]}",'hraci',f"Statistiky hráče v sezóně {x['s']}: průměry, forma, střelba, spoluhráči a nejlepší výkony.",'<a class="zpet" href="../index.html">Všichni hráči</a><div class="osoba"><div><h1 id="jmeno"></h1><p id="kde"></p></div><div class="sezona" id="sez" hidden></div></div><div class="cisla" id="cisla"></div>',
      '<main data-zal="stat" class="hracstr"><div class="zal" id="zal" role="tablist">'+''.join(f'<button role="tab" data-z="{k}" aria-selected="{"true" if k=="stat" else "false"}">{n}</button>' for k,n in zal)+'</div>'
      '<div data-s="stat"><div class="filtry"><div id="filtry"></div><div id="srovnat"></div></div><div id="stat"></div></div>'
      '<div data-s="rotace"><div id="posuv" role="group" aria-label="Posun grafu"><button id="vlevo" aria-label="Dřívější čtvrtina"></button><div id="draha"><i id="okno"></i></div><button id="vpravo" aria-label="Další čtvrtina"></button></div><div id="hry"></div><p class="napoveda">Jedno políčko je minuta, číslo v&nbsp;něm body hráče. Čím světlejší políčko, tím kratší část minuty byl na hřišti. Klepnutím na zápas otevřeš statistiky po čtvrtinách. Zavináč znamená zápas venku.</p></div>'
      '<div data-s="forma"><div class="volba" id="fvol" role="group" aria-label="Statistika"></div><p id="fstav"></p><div id="fgraf"></div></div><div data-s="strelba" id="strelba"></div><div data-s="spolu" id="spolu"></div><div data-s="max" id="max"></div><div data-s="clutch" id="p-clutch"></div><div data-s="kar" id="p-kar"></div><div data-s="sou" id="p-sou"></div><details open><summary>Vysvětlení zkratek</summary><dl>'+''.join(f'<dt>{a}</dt><dd>{b}</dd>' for a,b in VYSV)+'</dl></details></main><div id="tip" hidden></div>',
      f'<script>const STRANKA="{x["id"]}"</script><script src="js/posuv.js"></script><script src="js/tabulka.js"></script><script src="js/kariera.js"></script><script src="js/hrac.js"></script>',karta=f"player/{x['id']}",znaky=[x['jm'],f"{x['tymy'][-1]}, sezóna {x['s']}"])
    for a,b in presmer.items(): stranka.presmeruj(f'player/{a}.html',b.split('/')[1]+'.html')
