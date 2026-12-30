"""Milníky: součty a maxima hráčů před každým letošním zápasem, práh a dosažení počítá prohlížeč (milniky.js)."""
import json
from ..careers import load_careers
from ..generator import player_key
from . import previews
from .paths import DATA
from .players import mesto

SOUCTY=['pts','reb','ast','fg3m','stl','blk']
MAXIMA=['pts','reb','ast','fg3m']
POSLEDNICH=5  # hráč patří do soupisky, když byl v zápise některého z posledních zápasů týmu


def _pred(O,z,K):
    """Kariéra hráče před zápasem z; O: jeho profily, K: součty ze sezón před rokem 2017, když je známe"""
    H=[(x['s'],e) for x in O for e in x['hry'] if not e.get('dnp') and (e['d'],e['i'])<(z['d'],z['i'])]
    # zápasy, které zná liga, ale záznam LiveStats chybí nebo je neúplný
    G=[g for g in K['gaps'] if g['date']<z['d'] and g['date'] not in {e['d'] for _,e in H}] if K else []
    letos=[e for s,e in H if s==z['s']];c=lambda e,k:e['s'].get(k,0)
    # rekord z profilu ligy platí, jen když padl před tímto zápasem
    rek=lambda k:next((v for v,d in [K['max'].get(k,[0,''])] if d<z['d']),0) if K else 0
    return dict(z=len(H)+(K['games'] if K else 0)+len(G),nbl=int(bool(K)),c=[sum(c(e,k) for _,e in H)+(K[k] if K else 0)+sum(g[k] for g in G) for k in SOUCTY],
        p=[round(sum(c(e,k) for e in letos)/len(letos),1) if letos else 0 for k in SOUCTY],th=[sum(c(e,k) for e in letos) for k in('ftm','fta')],bz=[sum(c(e,k) for e in letos) for k in('blk','stl')],m=[max([rek(k)]+[c(e,k) for _,e in H]) for k in MAXIMA])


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
    d=DATA/'milniky';d.mkdir(parents=True,exist_ok=True);zapsane=set()
    for z in [*letos,*(z for z in previews.rozpis() if z['s']==s and z['i'] not in znam)]:
        P=[]
        for t,n in enumerate((z['a'],z['b'])):
            posl={y['i'] for y in sorted((y for y in letos if n in(y['a'],y['b']) and (y['d'],y['i'])<(z['d'],z['i'])),key=lambda y:(y['d'],y['i']))[-POSLEDNICH:]}
            for x,O,K in osoby:
                drive=[e for e in x['hry'] if (e['d'],e['i'])<(z['d'],z['i'])]
                # z odehraného zápasu známe soupisku přesně
                if any(e['i']==z['i'] and e['t']==n for e in x['hry']) if z['i'] in znam else drive and drive[-1]['t']==n and any(e['i'] in posl for e in drive):
                    P.append(dict(t=t+1,jm=x['jm'],id=x['id'],**_pred(O,z,K)))
        (d/f"{z['i']}.js").write_text('milniky('+json.dumps(P,ensure_ascii=False,separators=(',',':'))+(','+json.dumps({'hala':h},ensure_ascii=False) if (h:=D.get(z['i'],{}).get('hall')) else '')+')',encoding='utf-8');zapsane.add(z['i'])
    # stav po posledním zápase pro záložku Milníky v žebříčcích a Zkušenosti u týmu, jen hráči, kteří za tým v poslední době byli v zápise
    posl={n:{y['i'] for y in sorted((y for y in letos if n in(y['a'],y['b'])),key=lambda y:(y['d'],y['i']))[-POSLEDNICH:]} for z in letos for n in(z['a'],z['b'])}
    P=[dict(k=mesto(x['hry'][-1]['t']),jm=x['jm'],id=x['id'],sz=_sezony(O,K),sec=round(sum(e['sec'] for e in x['hry'] if not e.get('dnp') and e['t']==x['hry'][-1]['t'])),**_pred(O,dict(d='9999',i='',s=s),K)) for x,O,K in osoby if any(e['i'] in posl[x['hry'][-1]['t']] for e in x['hry'])]
    (d/'liga.js').write_text('milniky('+json.dumps(dict(s=s,h=P),ensure_ascii=False,separators=(',',':'))+')',encoding='utf-8');zapsane.add('liga')
    for f in d.glob('*.js'):
        if f.stem not in zapsane: f.unlink()
