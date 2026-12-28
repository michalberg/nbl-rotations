"""Značka webu: název psaný políčky jako v grafu střídání (a na světelné tabuli) a prvky v pozadí záhlaví."""
P={'N':['#...#','##..#','#.#.#','#..##','#...#'],'B':['###.','#..#','###.','#..#','###.'],'L':['#...','#...','#...','#...','####'],
'D':['###.','#..#','#..#','#..#','###.'],'A':['.##.','#..#','####','#..#','#..#'],'T':['###','.#.','.#.','.#.','.#.'],'Ž':['####','...#','.##.','#...','####']}
def napis(slovo='NBL',M=10,G=1.1):
    """NBL bílou, DATA světlejším odstínem ligy, vodorovná část T oranžová jako obroučka"""
    o=[];x=0;nad=2 if 'Ž' in slovo else 0
    def pis(t,cl):
        nonlocal x
        for z in t:
            for r,q in enumerate(P[z]):
                for c,h in enumerate(q):
                    if h=='#': o.append(f'<rect x="{(x+c)*M:g}" y="{(r+nad)*M:g}" width="{M-G:g}" height="{M-G:g}" class="{"zo" if z=="T" and r==0 else cl}"/>')
            if z=='Ž': o.extend(f'<rect x="{(x+c)*M:g}" y="0" width="{M-G:g}" height="{M-G:g}" class="{cl}"/>' for c in(1,2))
            x+=len(P[z][0])+1
    pis(slovo,'zb');x+=1;pis('DATA','zd')
    return f'<svg class="napis" viewBox="0 0 {(x-1)*M-G:g} {(5+nad)*M-G:g}" role="img" aria-label="{slovo} data">{"".join(o)}</svg>'
KOS='<svg class="kos" viewBox="0 0 32 32" aria-hidden="true"><rect width="32" height="32" rx="5" fill="#fff"/><g fill="none" stroke="var(--liga)" stroke-linejoin="round" stroke-linecap="round"><rect x="4" y="4" width="24" height="14.500" rx="1" stroke-width="2.200"/><rect x="12" y="8.500" width="8" height="6.500" stroke-width="1.800"/><path d="M10.500 22 12.700 29H19.300L21.500 22M14.300 22 18 29M17.700 22 14 29" stroke-width="1.300"/></g><path d="M13.800 16.500H18.200V21H13.800Z" fill="#ff4800"/><path d="M9.300 21.500H22.700" stroke="#ff4800" stroke-width="2.800" stroke-linecap="round"/></svg>'
# pozadí
MIC='<svg class="poz mic" viewBox="0 0 200 200" aria-hidden="true"><circle cx="100" cy="100" r="98" fill="#fff" fill-opacity=".13"/><g fill="none" stroke="var(--liga)" stroke-width="5"><path d="M100 0V200M0 100H200M29 29Q78 100 29 171M171 29Q122 100 171 171"/></g></svg>'
OBLOUKY='<svg class="poz obl" viewBox="0 0 420 200" aria-hidden="true"><g fill="none" stroke="#fff" stroke-opacity=".17" stroke-width="9"><path d="M430 -70H400A170 170 0 0 0 400 270H430M430 40H262V160H430"/><circle cx="262" cy="100" r="60"/><circle cx="20" cy="210" r="78"/></g><circle cx="392" cy="100" r="13" fill="none" stroke="#ff4800" stroke-width="7"/></svg>'
import random
def minuty():
    r=random.Random(11);o=[]
    for y in range(6):
        x=0
        while x<22:
            d=r.randint(2,6);
            if r.random()<.62:
                for i in range(d):
                    if x+i<22: o.append(f'<rect x="{(x+i)*20}" y="{y*34}" width="17" height="29" fill="#fff" fill-opacity="{.20*(x+i)/22*r.choice((.5,.8,1,1)):.3f}"/>')
            x+=d+r.randint(0,2)
    return '<svg class="poz min" viewBox="0 0 440 200" preserveAspectRatio="xMaxYMid slice" aria-hidden="true">'+''.join(o)+'</svg>'
MINUTY=minuty()
# název z písma převedeného na křivky (navrh/krivky.swift)
import json,pathlib
K=json.loads((pathlib.Path(__file__).parent/'nazvy.json').read_text(encoding='utf-8'))
def nazev(pismo='uzke',slovo='NBL'):
    q=K[pismo][slovo];return f'<svg class="napis" viewBox="{" ".join(f"{v:g}" for v in q["box"])}" role="img" aria-label="{slovo} data"><path class="zb" d="{q["d"][0]}"/><path class="zd" d="{q["d"][1]}"/></svg>'
NAZEV=nazev()
def ukazka(N):
    """navrh/znacka.html: název v různých velikostech a varianty pozadí"""
    css='body{margin:0;font:15px -apple-system,sans-serif;padding:20px}:root{--liga:#6000bf}h2{font-size:17px;margin:22px 0 8px}.h{position:relative;overflow:hidden;background:var(--liga);color:#fff;max-width:1240px;height:200px;padding:16px 20px;box-sizing:border-box}.h>*{position:relative}.zn{display:flex;gap:11px;align-items:center}.h p{margin:34px 0 8px;font-size:38px;font-weight:600}.napis{height:26px;display:block}.kos{width:36px;height:36px}.zb{fill:#fff}.zd{fill:color-mix(in srgb,var(--liga) 26%,#fff)}.zo{fill:#ff4800}.poz{position:absolute!important;right:0}.mic{height:330px;top:-20px;right:-50px}.obl,.min{height:100%;top:0}.r{display:flex;gap:12px;flex-wrap:wrap;align-items:center}.r>div{background:var(--liga);padding:16px}'
    h=''.join(f'<h2>{n}</h2><div class="h">{p}<div class="zn">{KOS}{napis()}</div><p>Statistiky české basketbalové ligy</p></div>' for n,p in(('Pozadí 1: míč (použité v modelech)',MIC),('Pozadí 2: prvky hřiště',OBLOUKY),('Pozadí 3: políčka z grafu střídání',MINUTY)))
    V=[(n,lambda t,k=k:nazev(k,t)) for n,k in(('Písmo 1: úzké skloněné (použité v modelech)','uzke'),('Písmo 2: široké skloněné','siroke'),('Písmo 3: úzké rovné','rovne'),('Písmo 4: vysoké štíhlé','din'),('Písmo 5: s patkami','patky'))]
    h='<h1>Název</h1>'+''.join(f'<h2>{n}</h2><div class="r"><div class="velky">{v("NBL")}</div><div class="zn">{KOS}{v("NBL")}</div><div class="zn maly">{KOS}{v("NBL")}</div><div class="zn" style="--liga:#006e4a">{KOS}{v("ŽBL")}</div></div>' for n,v in V)+'<h1>Pozadí</h1>'+h.replace(' (použité v modelech)','').replace('Pozadí 3: políčka z grafu střídání','Pozadí 3: políčka z grafu střídání (vybrané)')
    css+='h1{font-size:22px;margin:26px 0 0}.tb{stroke:#fff}.td{stroke:color-mix(in srgb,var(--liga) 26%,#fff)}.to{stroke:#ff4800}.velky .napis{height:64px}.maly .napis{height:18px}.maly .kos{width:30px;height:30px}.bez{font-size:25px;color:#fff;line-height:1}.velky .bez{font-size:62px}.maly .bez{font-size:18px}'
    h=h.replace(KOS+napis()+'</div><p>',KOS+nazev()+'</div><p>')
    (N/'znacka.html').write_text(f'<!DOCTYPE html><html lang="cs"><meta charset="utf-8"><title>Značka NBL data</title><style>{css}</style>{h}</html>',encoding='utf-8')
