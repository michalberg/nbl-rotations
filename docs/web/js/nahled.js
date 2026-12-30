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
 const f=p=>p.v/p.z,lep=(a,b)=>a>b?1:b>a?2:0,po=(v,p)=>v+p?v/(v+p):0
 // forma: ikony posledních pěti zápasů, podrobnosti s odkazem po najetí myší nebo klepnutí
 const forma=p=>`<span class="fnah">${p.H.slice(-5).map(h=>{const s=`${h.h?'':'@'+N}${esc(L.tymy[h.o]?.k||h.o)}`;return`<span class="fz"><button type="button" class="vp ${h.w?'vy':'pr'}" aria-label="${h.w?'Výhra':'Prohra'} ${h.m}:${h.s}, ${s}, ${krd(h.d)}">${h.w?'V':'P'}</button><span class="fb"><a href="${U.zapas(h.i)}">${s} <b>${h.m}:${h.s}</b></a><small>${krd(h.d)}</small></span></span>`}).join('')}</span>`
 const hraci=(k,n)=>{const I=Object.fromEntries(H.K.map((x,i)=>[x,i])),kr=L.tymy[k].k,min=Math.max(1,V[k].gp*.25),X=H.P.filter(p=>p[I.teams].at(-1)===kr&&p[I.gp]>=min).sort((a,b)=>b[I.ptsPerGame]-a[I.ptsPerGame]).slice(0,5)
  return`<section><h2>Nejlepší střelci, ${esc(n)}</h2><table class="tab radky strl"><thead><tr><th></th><th>MIN</th><th>PTS</th><th>REB</th><th>AST</th><th>FG%</th></tr></thead><tbody>${X.map(p=>`<tr><td class="vlevo"><a href="${U.hrac(`${Z.s}/${p[I.slug]}`)}">${esc(p[I.jm])}</a></td><td class="n">${p[I.minPerGame]}</td><td class="n">${c1(p[I.ptsPerGame])}</td><td class="n">${c1(p[I.rebPerGame])}</td><td class="n">${c1(p[I.astPerGame])}</td><td class="n">${c1(p[I.fgPct])}</td></tr>`).join('')}</tbody></table></section>`}
 const mil=()=>{const X=M.flatMap(p=>milnikyHrace(p).map(m=>({p,m}))).sort((a,b)=>a.m.vaha-b.m.vaha);const O=LIDE.flatMap(o=>milnikyOsoby(o).map(m=>({o,m})));const li=(od,n,kdo,m)=>`<li><span><a href="${od}">${esc(n)}</a><small>${esc(kdo)}</small></span><span>${m.co}<small>${m.stav}</small></span></li>`
  return X.length||O.length?`<div class="npre"><section><h2>Milníky</h2><ul class="mnah">${X.map(({p,m})=>li(U.hrac(p.id)+'#zal-kar',p.jm,L.tymy[p.t===1?A:B].k,m)).join('')}${O.map(({o,m})=>li(odkOsoby(o),o.n,roleOsoby(o),m)).join('')}</ul></section></div>`:''}
 // vzájemné zápasy: letošní jednotlivě, všechny od roku 1998 jako bilance b: [první sezóna, výhry domácích, výhry hostů, remízy]
 const vzajemne=()=>{const{l,b,j}=Z.vz
  return`<h3>Bilance výher</h3>${b?`<div class="par"><b>${esc(L.tymy[A].k)}</b><span></span><b>${esc(L.tymy[B].k)}</b></div><div class="par"><span class="n ${b[1]>b[2]?'v':''}">${b[1]}</span><span>${b[0]===Z.s?'sezóna':`od${N}sezóny`} ${b[0].replace('-','\u2011')}</span><span class="n ${b[2]>b[1]?'v':''}">${b[2]}</span></div>${b[3]||j.length?`<p class="napoveda">${b[3]?`Remízy ve dvojzápasech: ${b[3]}. `:''}${j.length?`Včetně zápasů pod názvem ${esc(j.join(', '))}.`:''}</p>`:''}`:'<p>V'+N+'lize spolu zatím nehrály.</p>'}
  <h3>Letos</h3>${l.length?`<table class="tab radky vzaj"><tbody>${l.map(([i,dt,a,b,x,y])=>`<tr><td class="vlevo">${datum(dt)}</td><td class="vlevo"><a href="${U.zapas(i)}"><span class="${x>y?'v':''}">${esc(a)}</span> – <span class="${y>x?'v':''}">${esc(b)}</span></a></td><td class="n"><span class="${x>y?'v':''}">${x}</span>:<span class="${y>x?'v':''}">${y}</span></td></tr>`).join('')}</tbody></table>`:'<p>Letos spolu ještě nehrály.</p>'}`}
 // kariéra hráčů proti soupeři; so: [zápasy, výhry, prohry, body, doskoky, asistence, nejlepší výkony v nich]
 const PADY={'Děčín':['Děčína','Děčínu'],'Plzeň':['Plzně','Plzni'],Slavia:['Slavie','Slavii'],Opava:['Opavy','Opavě'],Ostrava:['Ostravy','Ostravě'],Pardubice:['Pardubic','Pardubicím'],Brno:['Brna','Brnu'],'Písek':['Písku','Písku'],Olomouc:['Olomouce','Olomouci'],Hradec:['Hradce','Hradci'],['J.'+N+'Hradec']:['J.'+N+'Hradce','J.'+N+'Hradci'],Svitavy:['Svitav','Svitavám'],Nymburk:['Nymburka','Nymburku'],'Kolín':['Kolína','Kolínu'],'Zlín':['Zlína','Zlínu']},pad=(n,i)=>esc(PADY[n]?.[i]||n)
 const MINP=3,proti=(t,n,sp)=>{const X=M.filter(p=>p.t===t&&p.so?.[0]),od=(p,h='#zal-sou')=>`<a href="${U.hrac(p.id)}${h}">${esc(p.jm)}</a>`,pr=X.filter(p=>p.so[0]>=MINP).sort((a,b)=>b.so[3]/b.so[0]-a.so[3]/a.so[0]).slice(0,5),usp=p=>p.so[1]/p.so[0]
  const vy=X.filter(p=>p.so[0]>=MINP&&p.so[1]).sort((a,b)=>usp(b)-usp(a)||b.so[1]-a.so[1]).slice(0,5),mx=[['Body',6],['Doskoky',7],['Asistence',8]].map(([s,i])=>[s,X.reduce((a,p)=>p.so[i][0]>(a?a.so[i][0]:0)?p:a,null),i]).filter(x=>x[1])
  const tb=(cl,hl,R)=>`<table class="tab radky pro ${cl}">${hl?`<thead><tr>${hl.map((h,i)=>`<th${i?'':' class="vlevo"'}>${h}</th>`).join('')}</tr></thead>`:''}<tbody>${R.map(b=>`<tr>${b.map((x,i)=>`<td class="${i?'n':'vlevo'}">${x}</td>`).join('')}</tr>`).join('')}</tbody></table>`,h3=a=>`<h3>${a}</h3>`
  return X.length?`<section class="proti"><h2>Hráči ${pad(n,0)} proti ${pad(sp,1)}</h2>${pr.length?h3('Nejvíc bodů na'+N+'zápas')+tb('prum',['Hráč','Zápasy','Body','Doskoky','Asistence'],pr.map(p=>[od(p),p.so[0],...[3,4,5].map(i=>c1(p.so[i]/p.so[0]))])):''}${vy.length?h3('Nejčastěji vyhrávají')+tb('vyh',['Hráč','Výhry','Úspěšnost'],vy.map(p=>[od(p),`${p.so[1]} z${N}${p.so[0]}`,Math.round(usp(p)*100)+N+'%'])):''}
  ${h3('Nejvíc v'+N+'jednom zápase')}${tb('vyk',null,mx.map(([s,p,i])=>[s,`<b>${p.so[i][0]}</b>`,od(p),`<a href="${U.zapas(p.so[i][1])}">${datum(p.so[i][2])}</a>`]))}</section>`:''}
 const pa1=proti(1,L.tymy[A].k,L.tymy[B].k),pa2=proti(2,L.tymy[B].k,L.tymy[A].k)
 // tři části: přehled, týmy, hráči; na telefonu jsou z nich záložky
 const hl=`<div class="par hlav"><b>${esc(L.tymy[A].k)}</b><span></span><b>${esc(L.tymy[B].k)}</b></div>`,kA=L.tymy[A].k,kB=L.tymy[B].k
 $('nahled').innerHTML=`<div class="volba sk2 jen-mobil" id="ncast" role="group" aria-label="Část stránky"></div><div class="nah" data-cp="pre" data-hr="${pa1||pa2?'soup':'letos'}">
  ${mil()}
  <div class="ntym"><section><h2>Srovnání týmů</h2>${hl}
  ${txt('Pořadí',pa.por+'.',pb.por+'.',lep(-pa.por,-pb.por))}${txt('Výhry a'+N+'prohry',`${pa.v}–${pa.p}`,`${pb.v}–${pb.p}`,lep(f(pa),f(pb)))}${txt(`${esc(kA)} doma, ${esc(kB)} venku`,`${pa.dv}–${pa.dp}`,`${pb.vv}–${pb.vp}`,lep(po(pa.dv,pa.dp),po(pb.vv,pb.vp)))}
  ${txt('Forma',forma(pa),forma(pb),0).replace('"par"','"par forma5"')}
  ${rad('PTS','ptsZ')}${rad('Body soupeře','opp_ptsZ',1)}${rad('ORTG','ortg')}${rad('DRTG','drtg',1)}${rad('NET','net',0,0,zn1)}${rad('Pace','pace',0,1)}
  <h3>V${N}útoku</h3>${rad('eFG%','efg')}${rad('Ztráty','tovR',1)}${rad('Útočný doskok','orebR')}${rad('Trestné hody','ftR')}
  <h3>V${N}obraně, co dovolí soupeři</h3>${rad('eFG%','opp_efg',1)}${rad('Ztráty','opp_tovR')}${rad('Útočný doskok','opp_orebR',1)}${rad('Trestné hody','opp_ftR',1)}
  <p class="napoveda">Číslo za hodnotou je pořadí v${N}lize, tučně je lepší z${N}obou týmů.</p></section></div>
  <div class="nvz"><section class="vzz"><h2>Vzájemné zápasy</h2>${vzajemne()}</section></div>
  <div class="nhra"><div class="nhl"><h2>Hráči</h2><div class="krez"><div id="nhr" role="group" aria-label="Období"></div></div></div><div class="proti2 letos">${hraci(A,kA)}${hraci(B,kB)}</div>
  <div class="proti2 soup">${pa1||pa2?`<p class="napoveda">Jak se současným hráčům dařilo proti tomuto soupeři od sezóny 2017\u201118. Počítají se i${N}zápasy, které odehráli za jiné týmy. V${N}pořadí podle bodů a${N}výher jsou hráči s${N}aspoň ${MINP}${N}zápasy.</p>${pa1}${pa2}`:'<p>Současní hráči proti tomuto soupeři zatím nehráli.</p>'}</div></div></div>`
 const n=document.querySelector('.nah'),cast=()=>cipy($('ncast'),[['pre','Přehled'],['tym','Týmy'],['hra','Hráči']],n.dataset.cp,k=>{n.dataset.cp=k;cast()}),obd=()=>cipy($('nhr'),[['soup','Proti soupeři'],['letos','Letos']],n.dataset.hr,k=>{n.dataset.hr=k;obd()});cast();obd()
 document.addEventListener('click',e=>{const z=e.target.closest('.fz');document.querySelectorAll('.fz.ote').forEach(x=>x!==z&&x.classList.remove('ote'));if(z&&!e.target.closest('a'))z.classList.toggle('ote')})}
nacti(`${U.data}tymy/${Z.s}.js`);nacti(`${U.data}hraci-seznam-${Z.s}.js`);nacti(`${U.data}milniky/${Z.i}.js`,()=>milniky([]))}
