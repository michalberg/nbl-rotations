"""Obrázky 1200×630 pro sdílení odkazů. Vznikají, jen když chybí nebo se změnil jejich obsah."""
import hashlib,json
from PIL import Image,ImageDraw,ImageFont,PngImagePlugin
from .paths import DATA,OUT,STATIC

K=STATIC/'karty';BILA=(255,255,255);ORANZ=(255,72,0);LIGA=(96,0,191)
VERZE=1  # zvýšit při změně vzhledu, obrázky se pak vytvoří znovu


def _mix(a,b,t): return tuple(round(x+(y-x)*t) for x,y in zip(a,b))
SVETLA=_mix(BILA,LIGA,.22)


class Karty:
    def __init__(self): self.nove=0;self._p={};self._z={}

    def _pismo(self,v,tl):
        if (v,tl) not in self._p:
            f=ImageFont.truetype(str(K/'Inter.ttf'),v);f.set_variation_by_axes([32,tl]);self._p[v,tl]=f
        return self._p[v,tl]

    def _podklad(self,n):
        if n not in self._z: self._z[n]=Image.open(K/f'{n}.png').convert('RGB')
        return self._z[n].copy()

    def _radky(self,t,f,w):
        """rozdělí nadpis nejvýš na dva řádky podobné délky"""
        S=t.split(' ')
        if f.getlength(t)<=w or len(S)<2: return [t]
        return min(([' '.join(S[:i]),' '.join(S[i:])] for i in range(1,len(S))),key=lambda r:max(map(f.getlength,r)))

    def _uloz(self,cesta,obsah,kresli):
        rel=f'og/{cesta}.png';f=OUT/rel;otisk=hashlib.md5(json.dumps([VERZE,obsah],ensure_ascii=False).encode()).hexdigest()
        if f.exists():
            with Image.open(f) as o:
                if o.info.get('otisk')==otisk: return rel
        im=kresli();f.parent.mkdir(parents=True,exist_ok=True);m=PngImagePlugin.PngInfo();m.add_text('otisk',otisk)
        im.quantize(48,dither=Image.Dither.NONE).save(f,optimize=True,pnginfo=m);self.nove+=1;return rel

    def obecna(self,cesta,nadpis,podtitul):
        def kresli():
            im=self._podklad('obecna');d=ImageDraw.Draw(im);v=88
            while True:
                f=self._pismo(v,750);R=self._radky(nadpis,f,1072)
                if max(map(f.getlength,R))<=1072 or v<50: break
                v-=6
            y=498-round(v*1.05)*(len(R)-1)
            for i,r in enumerate(R): d.text((64,y+i*round(v*1.05)),r,BILA,f,'ls')
            d.text((64,564),podtitul,BILA,self._pismo(36,500),'ls');return im
        return self._uloz(cesta,[nadpis,podtitul],kresli)

    def zapas(self,cesta,z,datum):
        g=json.loads((DATA/f"zapasy/{z['i']}.js").read_text(encoding='utf-8')[len('vykresli('):-1])
        H=[[[round(m['onCourtSeconds']) for m in p['minutes']] for p in sorted((p for p in g['players'][t] if not p.get('isDNP')),key=lambda p:-p['totalSeconds'])[:8]] for t in'12']
        nad=datum+(', po prodloužení' if z['o'] else '')
        def kresli():
            im=self._podklad('zapas');d=ImageDraw.Draw(im);d.text((1136,84),nad,BILA,self._pismo(30,500),'rs')
            for i,(n,a,b,c) in enumerate(((z['a'],z['x'],z['y'],BILA),(z['b'],z['y'],z['x'],ORANZ))):
                y=194+i*86;v=a>b;bar=BILA if v else SVETLA;f=self._pismo(56,750 if v else 500)
                d.rounded_rectangle((64,y-24,86,y-2),3,c);d.text((106,y),n,bar,f,'ls');d.text((1136,y),str(a),bar,self._pismo(76,750 if v else 500),'rs')
            T=g['totalMinutes'];w=1072/T;r=(230-16)/16
            for k,P in enumerate(H):
                for y,M in enumerate(P):
                    for m,s in enumerate(M):
                        if s: x0=64+m*w;y0=352+(y+k*8)*r+k*16;d.rectangle((round(x0),round(y0),round(x0+w-3),round(y0+r-3)),_mix(LIGA,(BILA,ORANZ)[k],.25+.6*round(s/15)*15/60))
            return im
        return self._uloz(cesta,[z['a'],z['b'],z['x'],z['y'],nad,H],kresli)
