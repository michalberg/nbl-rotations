"""Stránka Srovnání sezón."""
import json
from ..generator import _slugify
from .players import konst,mesto,j
from .league import zalozky
from .paths import SRC
VYSV=[('ORTG, DRTG','vstřelené a&nbsp;inkasované body na 100&nbsp;útoků'),('NET','rozdíl ORTG a&nbsp;DRTG'),('Minuty loňských hráčů','podíl letošních minut, které odehráli loňští hráči klubu'),('USG%','podíl týmových útoků, které hráč zakončil, když byl na hřišti'),('PER','souhrnné hodnocení efektivity'),('FG%, 2P%, 3P%, FT%','úspěšnost střelby z&nbsp;pole, dvojek, trojek a&nbsp;trestných hodů'),('TS%','úspěšnost střelby včetně trojek a&nbsp;trestných hodů'),('p.&nbsp;b.','procentní body')]
def stranka(stranka,s,znam):
    D=konst((SRC/f'stats/{s}/comparison.html').read_text(encoding='utf-8'),'DATA')
    zk=lambda x:[mesto(t) for t in x]
    for t in D['teams']: t.update(id=f"{s}/{_slugify(t['name'])}",k=mesto(t['name']),name=j(t['name']),prevName=j(t['prevName']))
    for p in D['players']: p.update(id=f"{s}/{p['slug']}" if f"{s}/{p['slug']}" in znam else None,teams=zk(p['teams']),**{'from':mesto(p['from']) if p.get('from') else None})
    print('srovnání:',len(D['teams']),'týmů',len(D['players']),'hráčů, bez profilu',sum(not p['id'] for p in D['players']))
    zal=''.join(f'<button role="tab" data-z="{k}" aria-selected="{"true" if i==0 else "false"}">{n}</button>' for i,(k,n) in enumerate([('tym','Týmy'),('hrac','Hráči'),('klub','Změna klubu')]))
    stranka('comparison/index.html',f'Srovnání NBL {s} a {D["season"]}','liga','Které týmy a kteří hráči se proti minulé sezóně nejvíc zlepšili a zhoršili.',f'<div class="titul"><h1>Srovnání NBL <span class="rok">{s}</span> <span class="rok">a&nbsp;{D["season"]}</span></h1></div>',
      f'<main data-zal="tym" class="hracstr tymstr srovstr">{zalozky("srov")}<div class="volba sk2 podzal" id="zal" role="tablist">{zal}</div><div class="volba" id="skup" role="group" aria-label="Skupina statistik"></div><div class="filtry" id="volby"></div>'
      '<div data-s="tym"><div id="tymy"></div><h2 class="podt">Střelecká úspěšnost</h2><p class="obd">Loni → letos, v&nbsp;procentech. Změna je v&nbsp;procentních bodech.</p><div id="tymstrelba"></div></div><div data-s="hrac"><p class="obd" id="limit"></p><div class="dva" id="hraci"></div></div><div data-s="klub"><p class="obd" id="klimit"></p><div id="klub"></div></div>'
      '<details open><summary>Vysvětlení zkratek</summary><dl>'+''.join(f'<dt>{a}</dt><dd>{b}</dd>' for a,b in VYSV)+'</dl></details></main>',
      f'<script>const DATA={json.dumps(D,ensure_ascii=False,separators=(",",":"))}</script><script src="js/tabulka.js"></script><script src="js/tymstat.js"></script><script src="js/srovnani.js"></script>')
