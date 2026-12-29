"""Sekce Liga: návštěvnost, trenéři a rozhodčí. Údaje o zápasech drží data/details.json, starší sezóny data/history.json."""
import html,json
from collections import defaultdict
from ..details import load_details,load_history
from ..generator import _slugify
from .paths import DATA
from .players import mesto

STRANKY=[('navst','Návštěvnost','liga/index.html'),('tren','Trenéři','liga/treneri.html'),('rozh','Rozhodčí','liga/rozhodci.html'),('srov','Srovnání','comparison/index.html')]
COVID={'2019-20':'Sezóna skončila v\u00a0březnu 2020 předčasně.','2020-21':'Většina zápasů se hrála bez diváků.','2021-22':'Část sezóny platila omezení počtu diváků.'}
BEZ_POROVNANI={'2020-21'}  # sezóna téměř bez diváků nic nevypovídá ani o sobě, ani o té další

sez=lambda rok:f'{rok}-{(int(rok)+1)%100:02d}'
mez=lambda n:f'{n:,}'.replace(',','\u00a0')


def zalozky(akt):
    """Záložky sekce, každá je vlastní stránka"""
    return '<nav class="zal ligazal" aria-label="Liga">'+''.join(f'<a href="../{u}"{" aria-current=page" if k==akt else ""}>{n}</a>' for k,n,u in STRANKY)+'</nav>'


def faze(z):
    """Část soutěže: z základní, a a b nadstavba ve skupinách A1 a A2, p play-off, o play-out; prázdná, dokud ji neznáme"""
    f=(z.get('phase') or '').lower()
    return 'z' if f.startswith('základní') else 'a' if 'skupina a1' in f else 'b' if 'skupina a2' in f else 'o' if 'play out' in f or 'play-out' in f else 'p' if f else ''


def klub(sezona,nazev):
    """Město klubu; J. Hradec měl v sezóně 2017-18 jiný název než později"""
    return 'J. Hradec' if 'J. Hradec' in nazev or 'Jindřichův' in nazev else mesto(nazev)


def udaje(z,D):
    """Část „O zápase“ na stránce zápasu"""
    d=D.get(z['i'],{});e=html.escape;os=lambda a,n:f'<a href="../liga/{a}.html#{_slugify(n)}">{e(n)}</a>'
    R=[]
    if d.get('hall'): R.append(('Hala',e(d['hall'])))
    if d.get('attendance'): R.append(('Diváci',mez(d['attendance'])))
    for i,t in enumerate('ab'):
        c=(d.get('coaches') or ['',''])[i]
        if not c: continue
        a=(d.get('assistants') or [[],[]])[i]
        R.append((f'Trenér {e(klub(z["s"],z[t]))}',os('treneri',c)+(f'<small>{"asistent" if len(a)==1 else "asistenti"} {e(", ".join(a))}</small>' if a else '')))
    if d.get('referees'): R.append(('Rozhodčí',', '.join(os('rozhodci',n) for n in d['referees'])))
    if d.get('commissioner'): R.append(('Komisař',e(d['commissioner'])))
    return '<section class="sekce" id="s-udaje"><h2>O&nbsp;zápase</h2><dl>'+''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a,b in R)+'</dl></section>' if R else ''


def _navstevnost(Z,D,H):
    """Průměry sezón a klubů; letošní rozehraná sezóna se srovnává s loňskem do stejného dne"""
    G=defaultdict(list)
    for z in Z:
        n=D.get(z['i'],{}).get('attendance')
        if n: G[z['s']].append((z['d'],klub(z['s'],z['a']),klub(z['s'],z['b']),n,z['i'],D[z['i']].get('hall'),z['a']))
    hrano=defaultdict(int)
    for z in Z: hrano[z['s']]+=1
    # kapacita z webu ligy u některých hal zjevně neplatí, chodí do nich mnohem víc lidí
    kapac={h:c for h,c in H['capacity'].items() if max((x[3] for L in G.values() for x in L if x[5]==h),default=0)<=c*2}
    pr=lambda L:round(sum(x[3] for x in L)/len(L)) if L else None
    S=sorted(G);letos=S[-1];O={}
    for i,s in enumerate(S):
        L=G[s];P=G[S[i-1]] if i and not {s,S[i-1]}&BEZ_POROVNANI else [];do=None
        if s==letos and P:
            den=max(x[0] for x in L);do=f'{int(den[:4])-1}{den[4:]}';P=[x for x in P if x[0]<=do]
        T=defaultdict(list);TP=defaultdict(list)
        for x in L: T[x[1]].append(x)
        for x in P: TP[x[1]].append(x)
        tymy=[]
        for k,X in T.items():
            m=max(X,key=lambda x:x[3]);kap=[(x[3],kapac[x[5]]) for x in X if x[5] in kapac] if s==letos else []
            tymy.append(dict(k=k,id=f'{s}/{_slugify(X[-1][6])}',n=X[0][6],z=len(X),p=pr(X),l=pr(TP[k]),max=m[3],mi=m[4],ms=m[2],nap=round(100*sum(a for a,_ in kap)/sum(b for _,b in kap)) if kap else None))
        O[s]=dict(z=len(L),h=hrano[s],p=pr(L),c=sum(x[3] for x in L),l=pr(P),do=do,t=sorted(tymy,key=lambda t:-t['p']),top=[[x[3],x[4],x[0],x[1],x[2]] for x in sorted(L,key=lambda x:-x[3])[:10]],pozn=COVID.get(s,''))
    stare={sez(r):(len(L),round(sum(a[3] for a in L)/len(L)),sum(a[3] for a in L)) for r,Q in H['attendance'].items() if (L:=[a for a in Q if a[3]>0]) and len(L)>len(Q)*.8}
    vse=sorted((x for L in G.values() for x in L),key=lambda x:-x[3])[:10]
    return dict(s=O,stare=stare,top=[[x[3],x[4],x[0],x[1],x[2]] for x in vse])


def _rozhodci(Z,D,H):
    R=defaultdict(dict)
    for r,Q in H['referees'].items():
        for n,v in Q.items():
            if v[0]: R[n][sez(r)]=v
    for z in Z:
        for i,n in enumerate(D.get(z['i'],{}).get('referees',[])[:3]):
            v=R[n].setdefault(z['s'],[0,0,0,0]);v[0]+=1;v[i+1]+=1
    return [dict(n=n,id=_slugify(n),s=s) for n,s in R.items()]


def _treneri(Z,D):
    """Sezóna: [výhry, prohry, výhry v play-off, prohry v play-off, týmy]"""
    T=defaultdict(dict)
    for z in reversed(Z):
        for i,n in enumerate(D.get(z['i'],{}).get('coaches',[])[:2]):
            if not n: continue
            v=T[n].setdefault(z['s'],[0,0,0,0,[]]);w=(z['x']>z['y'])==(i==0);v[0 if w else 1]+=1
            if z.get('f')=='p': v[2 if w else 3]+=1
            k=klub(z['s'],z['ab'[i]])
            if k not in v[4]: v[4].append(k)
    return [dict(n=n,id=_slugify(n),s=s) for n,s in T.items()]


def stranky(stranka,Z):
    D,H=load_details(),load_history();Z=[z for z in Z if not z.get('bar')]
    zapis=lambda f,n,o:(DATA/f).write_text(f'const {n}='+json.dumps(o,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
    N=_navstevnost(Z,D,H);S=sorted(N['s'],reverse=True)
    zapis('navstevnost.js','NAVST',N);zapis('rozhodci.js','OSOBY',_rozhodci(Z,D,H));zapis('treneri.js','OSOBY',_treneri(Z,D))
    hl=lambda n,x='':f'<div class="titul"><h1>{n}</h1>{x}</div>'
    stranka('liga/index.html','Návštěvnost NBL','liga','Průměrné návštěvy týmů NBL, změny proti minulé sezóně a nejnavštěvovanější zápasy.',hl('Návštěvnost',f'<div class="sezona" role="group" aria-label="Sezóna">{"".join(f"<button data-s={s}>{s}</button>" for s in S)}</div>'),
        f'<main class="hracstr tymstr ligastr">{zalozky("navst")}<div class="volba sk2" id="nvol" role="group" aria-label="Pohled"></div><div id="obsah"></div></main>',
        '<script src="../data/web/navstevnost.js"></script><script src="js/tabulka.js"></script><script src="js/navstevnost.js"></script>')
    for druh,soubor,n,popis in(('tren','treneri','Trenéři','Žebříček trenérů NBL od sezóny 2017/18: zápasy, výhry, úspěšnost a týmy.'),('rozh','rozhodci','Rozhodčí','Kariérní žebříček rozhodčích NBL od sezóny 1998/99: zápasy a nominace na pozici prvního, druhého a třetího.')):
        stranka(f'liga/{soubor}.html',f'{n} NBL','liga',popis,hl(n,f'<div class="sezona" id="sezony" role="group" aria-label="Sezóna" hidden></div>'),f'<main class="hracstr tymstr ligastr" data-druh="{druh}">{zalozky(druh)}<div class="volba sk2" id="kdo" role="group" aria-label="Období"></div><div id="tab"></div><p class="obd" id="pozn"></p></main>',
            f'<script src="../data/web/{soubor}.js"></script><script src="js/tabulka.js"></script><script src="js/osoby.js"></script>')
