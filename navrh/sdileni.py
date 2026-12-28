"""Karty pro sdílení (1200×630) a ukázka, jak vypadají odkazy. Spuštění: .venv/bin/python navrh/sdileni.py"""
import json,re,html
from pathlib import Path
import znacka
N=Path(__file__).parent;e=html.escape
def zap(i): return json.loads(re.sub(r'^vykresli\(|\)$','',(N/f'data/zapasy/{i}.js').read_text(encoding='utf-8')))
def rotace(g,h=230):
    """skutečné střídání: osm nejvytíženějších hráčů každého týmu, minuta = políčko"""
    T=g['totalMinutes'];w=1072/T;r=(h-16)/16;o=[]
    for k,t in enumerate('12'):
        P=sorted((p for p in g['players'][t] if not p.get('isDNP')),key=lambda p:-p['totalSeconds'])[:8]
        for y,p in enumerate(P):
            for m in p['minutes']:
                s=m['onCourtSeconds']
                if s: o.append(f'<rect x="{m["minute"]*w:.1f}" y="{(y+k*8)*r+k*16:.1f}" width="{w-3:.1f}" height="{r-2.5:.1f}" fill="{"#fff" if k==0 else "#ff4800"}" fill-opacity="{(.25+.6*s/60):.2f}"/>')
    return f'<svg class="rot" width="1072" height="{h}">{"".join(o)}</svg>'
ZN=f'<div class="zn">{znacka.KOS}{znacka.NAZEV}</div>'
def karta(cl,telo): return f'<!DOCTYPE html><meta charset="utf-8"><link rel="stylesheet" href="karta.css"><body class="{cl}">{znacka.MINUTY if cl!="z" else ""}{ZN}{telo}'
CSS='''@font-face{font-family:Inter;src:url(../fonty/Inter.ttf);font-weight:100 900}*{box-sizing:border-box}:root{--liga:#6000bf}body{margin:0;width:1200px;height:630px;overflow:hidden;position:relative;background:var(--liga);color:#fff;font-family:Inter;padding:56px 64px;border-bottom:14px solid #ff4800}
.zn{display:flex;gap:18px;align-items:center;position:relative}.kos{width:68px;height:68px}.napis{height:48px}.zb{fill:#fff}.zd{fill:color-mix(in srgb,var(--liga) 26%,#fff)}.poz{position:absolute;right:0;top:0;height:100%;width:820px;mask-image:linear-gradient(90deg,transparent,#000 45%)}
h1{position:absolute;left:64px;right:64px;bottom:118px;margin:0;font-size:88px;line-height:1.05;font-weight:750;letter-spacing:-.025em;text-wrap:balance}p{position:absolute;left:64px;right:64px;bottom:54px;margin:0;font-size:36px;font-weight:500;line-height:1.3}
.z .zn .kos{width:52px;height:52px}.z .zn .napis{height:36px}.z{padding-top:44px}.dat{position:absolute;right:64px;top:54px;font-size:30px;font-weight:500}.r{display:flex;justify-content:space-between;align-items:baseline;font-size:56px;line-height:1.2;font-weight:500;letter-spacing:-.02em;color:color-mix(in srgb,var(--liga) 22%,#fff)}.r b{font-size:76px;font-weight:inherit;line-height:1.1;font-variant-numeric:tabular-nums}.r.v{color:#fff;font-weight:750}.r span i{display:inline-block;width:22px;height:22px;margin-right:20px;border-radius:3px}.vys{margin-top:22px}.rot{position:absolute;left:64px;bottom:34px}'''
def ikona(liga='#6000bf',r=6):
    """favicon: koš zjednodušený na desku, čtverec, obroučku a síťku"""
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="{r}" fill="{liga}"/><rect x="4.500" y="4.500" width="23" height="14" rx="1" fill="#fff"/><rect x="12" y="8.500" width="8" height="6.500" fill="none" stroke="{liga}" stroke-width="2"/><path d="M10.500 21 12.500 28H19.500L21.500 21" fill="none" stroke="#fff" stroke-width="2.200" stroke-linejoin="round"/><path d="M8 20.500H24" stroke="#ff4800" stroke-width="4" stroke-linecap="round"/></svg>'
def main():
    S=N/'sdileni';(S/'karta.css').write_text(CSS,encoding='utf-8');K=[]
    def dej(jm,cl,telo,url,tit,pop): (S/f'{jm}.html').write_text(karta(cl,telo),encoding='utf-8');K.append((jm,url,tit,pop))
    dej('web','w','<h1>Statistiky české basketbalové ligy</h1><p>Střídání po minutách, střelba, nahrávky, srovnání sezon</p>','nbldata.cz','NBL data – statistiky české basketbalové ligy','Střídání po minutách, podrobné statistiky střelby i nahrávek, srovnání s předchozí sezonou.')
    for jm,i in(('zapas','2962311'),('zapas-prodlouzeni','2943466')):
        g=zap(i);a,b=g['team1'],g['team2'];d='.\u00a0'.join(str(int(x)) for x in reversed(g['date'].split('-'))) if g.get('date') else ''
        o=g.get('numOT',0);rad=lambda x,y,c:f'<div class="r{" v" if x["score"]>y["score"] else ""}"><span><i style="background:{c}"></i>{e(" ".join(x["name"].split()))}</span><b>{x["score"]}</b></div>'
        n=f'{" ".join(a["name"].split())} {a["score"]}:{b["score"]} {" ".join(b["name"].split())}'
        dej(jm,'z',f'<div class="dat">{d}{", po prodloužení" if o else ""}</div><div class="vys">{rad(a,b,"#fff")}{rad(b,a,"#ff4800")}</div>{rotace(g)}','nbldata.cz',n,f'Střídání po minutách, box score a vývoj skóre. NBL, {d}')
    dej('hrac','w','<h1>Martin Svoboda</h1><p>Sršni Photomate Písek, sezona 2026-27</p>','nbldata.cz','Martin Svoboda, Sršni Photomate Písek','Statistiky hráče v sezoně 2026-27: průměry, forma, střelba, spoluhráči a nejlepší výkony.')
    dej('tym','w','<h1>BK Opava</h1><p>Statistiky týmu, sezona 2026-27</p>','nbldata.cz','BK Opava 2026-27','Zápasy, hráči, střelba, sestavy a nahrávky týmu v sezoně 2026-27.')
    dej('zebricky','w','<h1>Žebříčky hráčů</h1><p>NBL, sezona 2026-27</p>','nbldata.cz','Žebříčky NBL 2026-27','Nejlepší hráči ligy, nejlepší výkony, rekordy zápasů a milníky.')
    k=''.join(f'<a class="k"><img src="sdileni/{j}.png" alt=""><span><small>{u}</small><b>{e(t)}</b><em>{e(p)}</em></span></a>' for j,u,t,p in K)
    m=''.join(f'<a class="m"><img src="sdileni/{j}.png" alt=""><span><b>{e(t)}</b><small>{u}</small></span></a>' for j,u,t,p in K[1:4])
    IK='<h2>Ikona v záložce prohlížeče</h2><div class="i">'+''.join(f'<img src="{q}.svg" style="width:{w}px;height:{w}px" alt="">' for q in('ikona','ikona-zbl') for w in(16,32,64,128))+'</div>'
    (N/'sdileni.html').write_text(f'''<!DOCTYPE html><html lang="cs"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Náhledy při sdílení</title><style>body{{margin:0;padding:20px;font:15px/1.35 -apple-system,sans-serif;color:#17130f;background:#eceef1}}h2{{font-size:18px;margin:24px 0 10px}}.g{{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,420px),1fr));gap:18px;max-width:1340px}}.k,.m{{background:#fff;border-radius:8px;overflow:hidden;display:block}}img{{width:100%;aspect-ratio:1200/630;display:block}}.k span{{display:block;padding:10px 14px 12px}}small{{color:#65676b;font-size:13px;display:block}}b{{display:block;font-size:16px}}em{{font-style:normal;color:#65676b;font-size:14px}}.i{{display:flex;gap:16px;align-items:center;flex-wrap:wrap}}.m{{display:flex;align-items:center}}.m img{{width:84px;height:84px;object-fit:cover;flex:none}}.m span{{padding:8px 12px}}.m b{{font-size:14.5px}}</style><h2>Velký náhled (Facebook, LinkedIn, X)</h2><div class="g">{k}</div>{IK}<h2>Malý náhled s oříznutým obrázkem (některé chaty)</h2><div class="g">{m}</div></html>''',encoding='utf-8')
    (N/'ikona.svg').write_text(ikona(),encoding='utf-8');(N/'ikona-zbl.svg').write_text(ikona('#006e4a'),encoding='utf-8')
    print(' '.join(x[0] for x in K))
if __name__=='__main__': main()
