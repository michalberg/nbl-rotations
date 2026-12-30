// Záložka Před zápasem: srovnání soupeřů podle letošní sezóny. Přenos a živé statistiky na téže stránce řídí prenos.js
{const Z=ZAPAS,N='\u00a0',DN=['ne','po','út','st','čt','pá','so'],slug=n=>TYMY[Z.s].find(t=>t[1]===n)?.[0],zac=new Date(`${Z.d}T${Z.h}`)
$('t1').innerHTML=odkTym(Z.s,Z.a);$('t2').innerHTML=odkTym(Z.s,Z.b)
$('skore').innerHTML=`<span class="cas">${Z.h}</span><small>${DN[zac.getDay()]} ${datum(Z.d)}</small>`
let L,H,M,LIDE=[];const hotovo=()=>{if(L&&H&&M)kresli()}
window.milniky=(d,m)=>{M=d;LIDE=m?.lide||[];hotovo()}
window.liga=d=>{L=d;hotovo()};window.nactiHrace=d=>{H=d;hotovo()}
function kresli(){
 const P=poradi(L),V=Object.fromEntries(Object.entries(L.tymy).map(([k,t])=>{const s=spocti(rozbal(L.klice,t.g));if(!s)return[k,null]
  // čtyři faktory útoku a obrany
  for(const[p,q]of[['','opp_'],['opp_','']]){s[p+'tovR']=pc(s[p+'tov'],s[p+'fga']+.44*s[p+'fta']+s[p+'tov']);s[p+'orebR']=pc(s[p+'oreb'],s[p+'oreb']+s[q+'dreb']);s[p+'ftR']=pc(s[p+'ftm'],s[p+'fga'])}return[k,s]}).filter(x=>x[1]))
 const A=slug(Z.a),B=slug(Z.b),pa=P.find(p=>p.sl===A),pb=P.find(p=>p.sl===B),ob=k=>k===A?Z.a:Z.b
 // pořadí v lize; méně: nižší hodnota je lepší
 const por=(k,t,mene)=>1+Object.values(V).filter(x=>mene?x[k]<V[t][k]-1e-9:x[k]>V[t][k]+1e-9).length
 const rad=(n,k,mene,bez,cis=c1)=>{const a=V[A][k],b=V[B][k],l=!bez&&a!==b?(mene?a<b:a>b)?1:2:0,h=(t,v,x)=>`<span class="n ${l===x?'v':''}">${cis(v)}${bez?'':` <small>${por(k,t,mene)}.</small>`}</span>`;return`<div class="par">${h(A,a,1)}<span>${n}</span>${h(B,b,2)}</div>`}
 const txt=(n,a,b,l)=>`<div class="par"><span class="n ${l===1?'v':''}">${a}</span><span>${n}</span><span class="n ${l===2?'v':''}">${b}</span></div>`
 const zh=`<div class="par"><b>${esc(Z.a)}</b><span></span><b>${esc(Z.b)}</b></div>`,f=p=>p.v/p.z,lep=(a,b)=>a>b?1:b>a?2:0,po=(v,p)=>v+p?v/(v+p):0
 const forma=(p,n)=>`<section><h2>Forma, ${esc(n)}</h2><table class="tab radky form"><tbody>${p.H.slice(-5).reverse().map(h=>`<tr><td><span class="vp ${h.w?'vy':'pr'}">${h.w?'V':'P'}</span></td><td class="vlevo"><a href="${U.zapas(h.i)}">${h.h?'':'@'+N}${esc(L.tymy[h.o]?.k||h.o)}</a></td><td class="n">${h.m}:${h.s}</td><td class="n">${krd(h.d)}</td></tr>`).join('')}</tbody></table></section>`
 const hraci=(k,n)=>{const I=Object.fromEntries(H.K.map((x,i)=>[x,i])),kr=L.tymy[k].k,min=Math.max(1,V[k].gp*.25),X=H.P.filter(p=>p[I.teams].at(-1)===kr&&p[I.gp]>=min).sort((a,b)=>b[I.ptsPerGame]-a[I.ptsPerGame]).slice(0,5)
  return`<section><h2>Nejlepší střelci, ${esc(n)}</h2><table class="tab radky strl"><thead><tr><th></th><th>MIN</th><th>PTS</th><th>REB</th><th>AST</th><th>FG%</th></tr></thead><tbody>${X.map(p=>`<tr><td class="vlevo"><a href="${U.hrac(`${Z.s}/${p[I.slug]}`)}">${esc(p[I.jm])}</a></td><td class="n">${p[I.minPerGame]}</td><td class="n">${c1(p[I.ptsPerGame])}</td><td class="n">${c1(p[I.rebPerGame])}</td><td class="n">${c1(p[I.astPerGame])}</td><td class="n">${c1(p[I.fgPct])}</td></tr>`).join('')}</tbody></table></section>`}
 const mil=()=>{const X=M.flatMap(p=>milnikyHrace(p).map(m=>({p,m}))).sort((a,b)=>a.m.vaha-b.m.vaha);const O=LIDE.flatMap(o=>milnikyOsoby(o).map(m=>({o,m})));return X.length||O.length?`<section><h2>Milníky</h2><table class="tab radky miln"><tbody>${X.map(({p,m})=>`<tr><td class="vlevo"><a href="${U.hrac(p.id)}#zal-kar">${esc(p.jm)}</a><small>${esc(L.tymy[p.t===1?A:B].k)}</small></td><td class="vlevo">${m.co}<small>${m.stav}</small></td></tr>`).join('')}${O.map(({o,m})=>`<tr><td class="vlevo"><a href="${odkOsoby(o)}">${esc(o.n)}</a><small>${esc(roleOsoby(o))}</small></td><td class="vlevo">${m.co}<small>${m.stav}</small></td></tr>`).join('')}</tbody></table></section>`:''}
 // vzájemné zápasy: letošní jednotlivě, všechny od roku 1998 jako bilance b: [první sezóna, výhry domácích, výhry hostů, remízy]
 const vzajemne=()=>{const{l,b,j}=Z.vz
  return`<h3>Letos</h3>${l.length?`<table class="tab radky vzaj"><tbody>${l.map(([i,dt,a,b,x,y])=>`<tr><td class="vlevo"><a href="${U.zapas(i)}"><span class="${x>y?'v':''}">${esc(a)}</span><span class="${y>x?'v':''}">${esc(b)}</span></a></td><td class="n dvoj"><span class="${x>y?'v':''}">${x}</span><span class="${y>x?'v':''}">${y}</span></td><td class="n">${datum(dt)}</td></tr>`).join('')}</tbody></table>`:'<p>Letos spolu ještě nehrály.</p>'}
  <h3>Bilance výher</h3>${b?`<div class="par"><b>${esc(L.tymy[A].k)}</b><span></span><b>${esc(L.tymy[B].k)}</b></div><div class="par"><span class="n ${b[1]>b[2]?'v':''}">${b[1]}</span><span>${b[0]===Z.s?'sezóna':`od${N}sezóny`} ${b[0].replace('-','\u2011')}</span><span class="n ${b[2]>b[1]?'v':''}">${b[2]}</span></div>${b[3]||j.length?`<p class="napoveda">${b[3]?`Remízy ve dvojzápasech: ${b[3]}. `:''}${j.length?`Včetně zápasů pod názvem ${esc(j.join(', '))}.`:''}</p>`:''}`:'<p>V'+N+'lize spolu zatím nehrály.</p>'}`}
 // kariéra hráčů proti soupeři; so: [zápasy, výhry, prohry, body, doskoky, asistence, nejlepší výkony v nich]
 const MINP=3,MINV=5,proti=(t,n)=>{const X=M.filter(p=>p.t===t&&p.so?.[0]),od=(p,h='#zal-sou')=>`<a href="${U.hrac(p.id)}${h}">${esc(p.jm)}</a>`,pr=X.filter(p=>p.so[0]>=MINP).sort((a,b)=>b.so[3]/b.so[0]-a.so[3]/a.so[0]).slice(0,3),usp=p=>p.so[1]/p.so[0]
  const vy=X.filter(p=>p.so[0]>=MINV&&p.so[1]).sort((a,b)=>usp(b)-usp(a)||b.so[1]-a.so[1]).slice(0,3),mx=[['Body',6],['Doskoky',7],['Asistence',8]].map(([s,i])=>[s,X.reduce((a,p)=>p.so[i][0]>(a?a.so[i][0]:0)?p:a,null),i]).filter(x=>x[1])
  const tb=(hl,R)=>`<table class="tab radky strl"><thead><tr><th></th>${hl.map(h=>`<th>${h}</th>`).join('')}</tr></thead><tbody>${R.map(([j,...b])=>`<tr><td class="vlevo">${j}</td>${b.map(x=>`<td class="n">${x}</td>`).join('')}</tr>`).join('')}</tbody></table>`
  return X.length?`<section class="proti"><h2>Kariéra proti soupeři, ${esc(n)}</h2>${pr.length?`<h3>Nejvíc bodů na${N}zápas</h3>${tb(['Z','PTS','REB','AST'],pr.map(p=>[od(p),p.so[0],...[3,4,5].map(i=>c1(p.so[i]/p.so[0]))]))}`:''}${vy.length?`<h3>Nejlepší bilance</h3>${tb(['Z','Výhry','%'],vy.map(p=>[od(p),p.so[0],`${p.so[1]}–${p.so[2]}`,Math.round(usp(p)*100)]))}`:''}
  <h3>Nejlepší výkony v${N}jednom zápase</h3><table class="tab radky strl vyk"><tbody>${mx.map(([s,p,i])=>`<tr><td class="vlevo">${od(p)}</td><td class="n">${p.so[i][0]}</td><td class="vlevo">${sklon(p.so[i][0],...SLOVA[['pts','reb','ast'][i-6]]).split(N)[1]}</td><td class="n"><a href="${U.zapas(p.so[i][1])}">${datum(p.so[i][2])}</a></td></tr>`).join('')}</tbody></table></section>`:''}
 const pa1=proti(1,L.tymy[A].k),pa2=proti(2,L.tymy[B].k)
 $('nahled').innerHTML=`<div class="dva nah"><section><h2>Srovnání týmů</h2>${zh}
  ${txt('Pořadí',pa.por+'.',pb.por+'.',lep(-pa.por,-pb.por))}${txt('Výhry a'+N+'prohry',`${pa.v}–${pa.p}`,`${pb.v}–${pb.p}`,lep(f(pa),f(pb)))}${txt(`${esc(L.tymy[A].k)} doma, ${esc(L.tymy[B].k)} venku`,`${pa.dv}–${pa.dp}`,`${pb.vv}–${pb.vp}`,lep(po(pa.dv,pa.dp),po(pb.vv,pb.vp)))}
  ${rad('PTS','ptsZ')}${rad('Body soupeře','opp_ptsZ',1)}${rad('ORTG','ortg')}${rad('DRTG','drtg',1)}${rad('NET','net',0,0,zn1)}${rad('Pace','pace',0,1)}
  <h3>V${N}útoku</h3>${rad('eFG%','efg')}${rad('Ztráty','tovR',1)}${rad('Útočný doskok','orebR')}${rad('Trestné hody','ftR')}
  <h3>V${N}obraně, co dovolí soupeři</h3>${rad('eFG%','opp_efg',1)}${rad('Ztráty','opp_tovR')}${rad('Útočný doskok','opp_orebR',1)}${rad('Trestné hody','opp_ftR',1)}
  <p class="napoveda">Číslo za hodnotou je pořadí v${N}lize, tučně je lepší z${N}obou týmů.</p></section>
  <div class="sloup">${mil()}${hraci(A,L.tymy[A].k)}${hraci(B,L.tymy[B].k)}</div><div class="sloup">${forma(pa,L.tymy[A].k)}${forma(pb,L.tymy[B].k)}
  <section class="vzz"><h2>Vzájemné zápasy</h2>${vzajemne()}</section></div>${pa1||pa2?`<div class="proti2">${pa1}${pa2}<p class="napoveda">Současní hráči a${N}jejich zápasy proti soupeři od sezóny 2017\u201118, i${N}za jiné týmy, včetně play-off. Průměry od ${MINP}${N}zápasů, bilance od ${MINV}${N}zápasů.</p></div>`:''}</div>`}
nacti(`${U.data}tymy/${Z.s}.js`);nacti(`${U.data}hraci-seznam-${Z.s}.js`);nacti(`${U.data}milniky/${Z.i}.js`,()=>milniky([]))}
