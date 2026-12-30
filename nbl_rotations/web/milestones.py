"""Milníky: součty a maxima hráčů před každým letošním zápasem, práh a dosažení počítá prohlížeč (milniky.js)."""
import json,re
from ..careers import load_careers
from ..details import load_history
from ..generator import player_key
from . import previews
from .paths import DATA
from .league import klub
from .players import mesto

SOUCTY=['pts','reb','ast','fg3m','stl','blk']
MAXIMA=['pts','reb','ast','fg3m']
POSLEDNICH=5  # hráč patří do soupisky, když byl v zápise některého z posledních zápasů týmu


def _desitky(e):
    return sum(e['s'].get(k,0)>=10 for k in('pts','reb','ast','stl','blk'))


def _snury(i):
    """Nejdelší šňůra bodů bez odpovědi v zápase pro oba týmy"""
    f=DATA/'zapasy'/f'{i}.js'
    if not f.exists(): return [0,0]
    T=json.loads(re.search(r'\{.*\}',f.read_text(encoding='utf-8'),re.S)[0]).get('scoreTimeline') or [];naj=[0,0];b=[0,0]
    for x,y in zip(T,T[1:]):
        for t,k in enumerate(('s1','s2')):
            if (v:=y[k]-x[k])>0: b[t]+=v;b[1-t]=0;naj[t]=max(naj[t],b[t])
    return naj


def _pred(O,z,K):
    """Kariéra hráče před zápasem z; O: jeho profily, K: součty ze sezón před rokem 2017, když je známe"""
    H=[(x['s'],e) for x in O for e in x['hry'] if not e.get('dnp') and (e['d'],e['i'])<(z['d'],z['i'])]
    # zápasy, které zná liga, ale záznam LiveStats chybí nebo je neúplný
    G=[g for g in K['gaps'] if g['date']<z['d'] and g['date'] not in {e['d'] for _,e in H}] if K else []
    letos=[e for s,e in H if s==z['s']];c=lambda e,k:e['s'].get(k,0)
    # rekord z profilu ligy platí, jen když padl před tímto zápasem
    rek=lambda k:next((v for v,d in [K['max'].get(k,[0,''])] if d<z['d']),0) if K else 0
    return dict(z=len(H)+(K['games'] if K else 0)+len(G),nbl=int(bool(K)),c=[sum(c(e,k) for _,e in H)+(K[k] if K else 0)+sum(g[k] for g in G) for k in SOUCTY],
        p=[round(sum(c(e,k) for e in letos)/len(letos),1) if letos else 0 for k in SOUCTY],th=[sum(c(e,k) for e in letos) for k in('ftm','fta')],bz=[sum(c(e,k) for e in letos) for k in('blk','stl')],tp=[sum(c(e,k) for e in letos) for k in('fg3m','fg3a')],
        # letos: zápasy, průměrné sekundy a fauly, kolikrát double-double, triple-double, 20+ a 30+ bodů
        lt=[len(letos),*(round(x/max(1,len(letos)),1) for x in(sum(e.get('sec') or 0 for e in letos),sum(c(e,'pf') for e in letos))),*(sum(_desitky(e)>=n for e in letos) for n in(2,3)),*(sum(c(e,'pts')>=n for e in letos) for n in(20,30))],m=[max([rek(k)]+[c(e,k) for _,e in H]) for k in MAXIMA])


def _souper(O,z,k):
    """Zápasy hráče proti klubu k (i pod dřívějším názvem) před zápasem z, i za jiné týmy: počet, výhry, prohry, součty a nejlepší výkony [hodnota, zápas, datum]"""
    H=[e for x in O for e in x['hry'] if not e.get('dnp') and previews._klub(x['s'],e['o'])==k and (e['d'],e['i'])<(z['d'],z['i'])];S=[[*map(int,e['sc'].split(':'))] for e in H];r=[len(H),sum(a>b for a,b in S),sum(a<b for a,b in S)]
    return r+[sum(e['s'].get(q,0) for e in H) for q in('pts','reb','ast')]+[max(([e['s'].get(q,0),e['i'],e['d']] for e in H),key=lambda v:(v[0],v[2])) if H else None for q in('pts','reb','ast')]


def _lide(Z,D):
    """Trenéři a rozhodčí po zápasech v pořadí, jak se hrály. Vrací {zápas: osoby se součty před ním} a stav po posledním zápase"""
    ro={};tr={};pred={};posl={}
    for Q in load_history()['referees'].values():
        for n,v in Q.items(): ro[n]=ro.get(n,0)+v[0]
    def osoby(z,trenis,rozh):
        return [dict(t=i+1,k=klub(z['s'],z['ab'[i]]),n=n,z=tr.get(n,[0,0])[0],v=tr.get(n,[0,0])[1]) for i,n in enumerate(trenis) if n]+[dict(n=n,z=ro.get(n,0)) for n in rozh]
    for z in sorted((z for z in Z if not z.get('bar')),key=lambda z:(z['d'],z['i'])):
        d=D.get(z['i'],{});T=(d.get('coaches') or ['',''])[:2];R=d.get('referees',[])[:3];pred[z['i']]=osoby(z,T,R)
        for i,n in enumerate(T):
            if n: v=tr.setdefault(n,[0,0]);v[0]+=1;v[1]+=z['x']!=z['y'] and (z['x']>z['y'])==(i==0)
            posl[z['s'],z['ab'[i]]]=n
        for n in R: ro[n]=ro.get(n,0)+1
    # před zápasem je trenérem ten, kdo tým vedl naposledy
    return pred,lambda z:osoby(z,[posl.get((z['s'],z[t]),'') for t in'ab'],D.get(z['i'],{}).get('referees',[])[:3])


def _sezony(O,K):
    """Počet sezón, ve kterých hráč v lize nastoupil"""
    S={int(x['s'][:4]) for x in O if any(not e.get('dnp') for e in x['hry'])}
    if K: S|={*K['seasons'],*(int(g['date'][:4])-(g['date'][5:7]<'08') for g in K['gaps'])}
    return len(S)


def zapis(Z,vse):
    """Z: odehrané zápasy, vse: profily hráčů. Pro každý letošní zápas i zápas z rozpisu vznikne data/web/milniky/{id}.js"""
    s=max(z['s'] for z in Z);osoby={};kariery=load_careers()
    for x in vse.values(): osoby.setdefault(player_key(x['jm'],''),[]).append(x)
    osoby=[(next(x for x in O if x['s']==s),O,kariery.get(k)) for k,O in osoby.items() if any(x['s']==s for x in O)]
    letos=[z for z in Z if z['s']==s and not z.get('bar')];znam={z['i'] for z in letos};D=previews.load_details()
    d=DATA/'milniky';d.mkdir(parents=True,exist_ok=True);zapsane=set();snury={z['i']:_snury(z['i']) for z in letos};lide,lide_pred=_lide(Z,D)
    for z in [*letos,*(z for z in previews.rozpis() if z['s']==s and z['i'] not in znam)]:
        P=[];sn=[]
        for t,n in enumerate((z['a'],z['b'])):
            # rekord týmu má smysl až po pár zápasech
            tym=[snury[y['i']][y['b']==n] for y in letos if n in(y['a'],y['b']) and (y['d'],y['i'])<(z['d'],z['i'])];sn.append(max(tym) if len(tym)>=5 else 0)
            posl={y['i'] for y in sorted((y for y in letos if n in(y['a'],y['b']) and (y['d'],y['i'])<(z['d'],z['i'])),key=lambda y:(y['d'],y['i']))[-POSLEDNICH:]}
            for x,O,K in osoby:
                drive=[e for e in x['hry'] if (e['d'],e['i'])<(z['d'],z['i'])]
                # z odehraného zápasu známe soupisku přesně
                if any(e['i']==z['i'] and e['t']==n for e in x['hry']) if z['i'] in znam else drive and drive[-1]['t']==n and any(e['i'] in posl for e in drive):
                    P.append(dict(t=t+1,jm=x['jm'],id=x['id'],**_pred(O,z,K),**({} if z['i'] in znam else {'so':_souper(O,z,previews._klub(s,z['b'] if t==0 else z['a']))})))
        (d/f"{z['i']}.js").write_text('milniky('+json.dumps(P,ensure_ascii=False,separators=(',',':'))+','+json.dumps({'sn':sn,'lide':lide[z['i']] if z['i'] in znam else lide_pred(z),**({'hala':h} if (h:=D.get(z['i'],{}).get('hall')) else {})},ensure_ascii=False,separators=(',',':'))+')',encoding='utf-8');zapsane.add(z['i'])
    # stav po posledním zápase pro záložku Milníky v žebříčcích a Zkušenosti u týmu, jen hráči, kteří za tým v poslední době byli v zápise
    posl={n:{y['i'] for y in sorted((y for y in letos if n in(y['a'],y['b'])),key=lambda y:(y['d'],y['i']))[-POSLEDNICH:]} for z in letos for n in(z['a'],z['b'])}
    P=[dict(k=mesto(x['hry'][-1]['t']),jm=x['jm'],id=x['id'],sz=_sezony(O,K),sec=round(sum(e['sec'] for e in x['hry'] if not e.get('dnp') and e['t']==x['hry'][-1]['t'])),**_pred(O,dict(d='9999',i='',s=s),K)) for x,O,K in osoby if any(e['i'] in posl[x['hry'][-1]['t']] for e in x['hry'])]
    (d/'liga.js').write_text('milniky('+json.dumps(dict(s=s,h=P),ensure_ascii=False,separators=(',',':'))+')',encoding='utf-8');zapsane.add('liga')
    for f in d.glob('*.js'):
        if f.stem not in zapsane: f.unlink()
