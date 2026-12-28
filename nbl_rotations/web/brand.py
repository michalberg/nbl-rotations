"""Značka webu: koš, název psaný křivkami a políčka střídání v pozadí záhlaví."""
KOS='<svg class="kos" viewBox="0 0 32 32" aria-hidden="true"><rect width="32" height="32" rx="5" fill="#fff"/><g fill="none" stroke="var(--liga)" stroke-linejoin="round" stroke-linecap="round"><rect x="4" y="4" width="24" height="14.500" rx="1" stroke-width="2.200"/><rect x="12" y="8.500" width="8" height="6.500" stroke-width="1.800"/><path d="M10.500 22 12.700 29H19.300L21.500 22M14.300 22 18 29M17.700 22 14 29" stroke-width="1.300"/></g><path d="M13.800 16.500H18.200V21H13.800Z" fill="#ff4800"/><path d="M9.300 21.500H22.700" stroke="#ff4800" stroke-width="2.800" stroke-linecap="round"/></svg>'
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
K=json.loads((pathlib.Path(__file__).parent/'wordmark.json').read_text(encoding='utf-8'))
def nazev(pismo='uzke',slovo='NBL'):
    q=K[pismo][slovo];return f'<svg class="napis" viewBox="{" ".join(f"{v:g}" for v in q["box"])}" role="img" aria-label="{slovo} data"><path class="zb" d="{q["d"][0]}"/><path class="zd" d="{q["d"][1]}"/></svg>'
NAZEV=nazev()
