// Záložka Před zápasem: srovnání soupeřů podle letošní sezóny. Přenos a živé statistiky na téže stránce řídí prenos.js
{const Z=ZAPAS,N='\u00a0',DN=['ne','po','út','st','čt','pá','so'],slug=n=>TYMY[Z.s].find(t=>t[1]===n)?.[0],zac=new Date(`${Z.d}T${Z.h}`)
$('t1').innerHTML=odkTym(Z.s,Z.a);$('t2').innerHTML=odkTym(Z.s,Z.b)
$('skore').innerHTML=`<span class="cas">${Z.h}</span><small>${DN[zac.getDay()]} ${datum(Z.d)}</small>`
let L,H,M;const hotovo=()=>{if(L&&H&&M)kresli()}
window.milniky=d=>{M=d;hotovo()}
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
 const mil=()=>{const X=M.flatMap(p=>milnikyHrace(p).map(m=>({p,m}))).sort((a,b)=>a.m.vaha-b.m.vaha);return X.length?`<section><h2>Milníky</h2><table class="tab radky miln"><tbody>${X.map(({p,m})=>`<tr><td class="vlevo"><a href="${U.hrac(p.id)}#zal-kar">${esc(p.jm)}</a><small>${esc(L.tymy[p.t===1?A:B].k)}</small></td><td class="vlevo">${m.co}<small>${m.stav}</small></td></tr>`).join('')}</tbody></table></section>`:''}
 $('nahled').innerHTML=`<div class="dva nah"><section><h2>Srovnání týmů</h2>${zh}
  ${txt('Pořadí',pa.por+'.',pb.por+'.',lep(-pa.por,-pb.por))}${txt('Výhry a'+N+'prohry',`${pa.v}–${pa.p}`,`${pb.v}–${pb.p}`,lep(f(pa),f(pb)))}${txt(`${esc(L.tymy[A].k)} doma, ${esc(L.tymy[B].k)} venku`,`${pa.dv}–${pa.dp}`,`${pb.vv}–${pb.vp}`,lep(po(pa.dv,pa.dp),po(pb.vv,pb.vp)))}
  ${rad('PTS','ptsZ')}${rad('Body soupeře','opp_ptsZ',1)}${rad('ORTG','ortg')}${rad('DRTG','drtg',1)}${rad('NET','net',0,0,zn1)}${rad('Pace','pace',0,1)}
  <h3>V${N}útoku</h3>${rad('eFG%','efg')}${rad('Ztráty','tovR',1)}${rad('Útočný doskok','orebR')}${rad('Trestné hody','ftR')}
  <h3>V${N}obraně, co dovolí soupeři</h3>${rad('eFG%','opp_efg',1)}${rad('Ztráty','opp_tovR')}${rad('Útočný doskok','opp_orebR',1)}${rad('Trestné hody','opp_ftR',1)}
  <p class="napoveda">Číslo za hodnotou je pořadí v${N}lize, tučně je lepší z${N}obou týmů.</p></section>
  <div class="sloup">${mil()}${hraci(A,L.tymy[A].k)}${hraci(B,L.tymy[B].k)}</div><div class="sloup">${forma(pa,L.tymy[A].k)}${forma(pb,L.tymy[B].k)}
  <section><h2>Vzájemné zápasy</h2>${Z.vz.length?`<table class="tab radky vzaj"><tbody>${Z.vz.map(([i,d,a,b,x,y])=>`<tr><td class="vlevo"><a href="${U.zapas(i)}"><span class="${x>y?'v':''}">${esc(a)}</span><span class="${y>x?'v':''}">${esc(b)}</span></a></td><td class="n dvoj"><span class="${x>y?'v':''}">${x}</span><span class="${y>x?'v':''}">${y}</span></td><td class="n">${datum(d)}</td></tr>`).join('')}</tbody></table>`:'<p>V'+N+'datech zatím žádný není.</p>'}</section></div></div>`}
nacti(`${U.data}tymy/${Z.s}.js`);nacti(`${U.data}hraci-seznam-${Z.s}.js`);nacti(`${U.data}milniky/${Z.i}.js`,()=>milniky([]))}
