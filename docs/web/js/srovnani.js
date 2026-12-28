{let mod='celek',gp=8,sk='role'
const N='\u00a0',min=s=>s.totalMinutes/s.gp/60,na36=k=>s=>s[k]/s.totalMinutes*2160,f1=v=>c1(v),cas=v=>mmss(v*60),pr=v=>c1(v)+N+'%'
const obe=p=>p.prev&&p.cur.gp>=gp&&p.prev.gp>=gp,jednou=p=>obe(p)&&Math.max(min(p.cur),min(p.prev))>=10,dvakrat=p=>obe(p)&&Math.min(min(p.cur),min(p.prev))>=10,pok=(k,n)=>p=>jednou(p)&&p.cur[k]>=n&&p.prev[k]>=n
// skupina: [název, podmínka, statistiky [název, výpočet, zápis, kdo se počítá, doplněk]]
const J=()=>`Aspoň ${gp}${N}zápasů v${N}obou sezónách a${N}10${N}minut na zápas aspoň v${N}jedné.`
const SK={role:['Role v'+N+'týmu',J,[['Minuty na zápas',min,cas,jednou],['Body na zápas',s=>s.pts/s.gp,f1,jednou],['USG%',s=>s.usagePct,pr,jednou]]],
 na36:['Výkon na 36'+N+'minut',()=>`Přepočet na 36${N}odehraných minut. Aspoň ${gp}${N}zápasů a${N}10${N}minut na zápas v${N}obou sezónách.`,[['Body',na36('pts'),f1,dvakrat],['Doskoky',na36('reb'),f1,dvakrat],['Asistence',na36('ast'),f1,dvakrat],['PER',s=>s.per*s.gp/s.totalMinutes*2160,f1,dvakrat]]],
 stre:['Střelba',J,[['3P%',s=>s.fg3Pct,pr,pok('fg3a',30),`aspoň 30${N}trojek v${N}obou sezónách`],['FT%',s=>s.ftPct,pr,pok('fta',25),`aspoň 25${N}trestných hodů v${N}obou sezónách`],['TS%',s=>s.tsPct,pr,pok('fga',80),`aspoň 80${N}střel z${N}pole v${N}obou sezónách`]]]}
// změna se počítá ze zobrazených čísel, aby řádek seděl
const uk=(v,f)=>f===cas?Math.round(v*60)/60:+v.toFixed(1),roz=(a,b,f)=>+(uk(b,f)-uk(a,f)).toFixed(4),zm=(d,f,l)=>{const t=f(Math.abs(d)).replace(N+'%','');return/[1-9]/.test(t)?`<span class="${tr(l?-d:d)}">${d>0?'+':'−'}${t}</span>`:t}
const od=p=>p.id?`<a href="${U.hrac(p.id)}">${esc(p.name)}</a>`:esc(p.name),dv=(a,b)=>`<span class="lo">${a}</span>${N}→${N}${b}`
const hraci=()=>DATA.players.map(p=>({...p,prev:mod==='datum'?p.date:p.full}))
function volby(){const c=(k,v,n,a)=>`<button data-${k}="${v}" aria-pressed="${a}">${n}</button>`,z=document.querySelector('main').dataset.zal
 $('volby').innerHTML=`<div id="srovnat"><div><span>Proti sezóně ${DATA.season}</span>${c('m','celek','celé',mod==='celek')}${c('m','datum','do '+krd(DATA.cutoff),mod==='datum')}</div></div>${z==='tym'?'':`<div id="filtry"><div><span>Zápasů v${N}obou sezónách aspoň</span>${[5,8,10].map(n=>c('g',n,n,gp===n)).join('')}</div></div>`}`
 rozbalovaci([['srovnat','Proti '+DATA.season,mod==='celek'?'celá sezóna':'do '+krd(DATA.cutoff)],...(z==='tym'?[]:[['filtry','Zápasů v'+N+'obou',`aspoň ${gp}`]])])
 $('skup').hidden=z!=='hrac';cipy($('skup'),Object.entries(SK).map(([k,v])=>[k,v[0]]),sk,k=>{sk=k;kresli()})}
function kresli(){volby()
 const T=DATA.teams.map(t=>({...t,prev:mod==='datum'?t.date:t.full})).filter(t=>t.cur&&t.prev),vy=s=>Math.round(s.wins/s.gp*100),ro=(t,k)=>+(t.cur[k]-t.prev[k]).toFixed(1)
 const tymSl={n:'Tým',v:1,f:t=>t.name,h:t=>`<a href="${U.tym(t.id)}"><span class="dl">${esc(t.name)}</span><span class="kt">${esc(t.k)}</span></a>${t.name===t.prevName?'':`<small class="lonsk">loni ${esc(t.prevName)}</small>`}`}
 tabulka($('tymy'),[tymSl,
  {n:'Změna NET',t:'rozdíl NET proti minulé sezóně',f:t=>ro(t,'netRtg'),h:t=>barva(ro(t,'netRtg')),cl:'tuc'},{n:'Útok',t:'změna ORTG',f:t=>ro(t,'ortg'),h:t=>barva(ro(t,'ortg'))},{n:'Obrana',t:'změna DRTG, pokles je zlepšení',l:1,f:t=>ro(t,'drtg'),h:t=>barva(ro(t,'drtg'),1)},
  {n:'Výhry, %',t:'loni a letos, řadí podle změny',f:t=>vy(t.cur)-vy(t.prev),h:t=>dv(vy(t.prev),vy(t.cur))},{n:'NET',t:'loni a letos, řadí podle letošního',f:t=>t.cur.netRtg,h:t=>dv(zn1(t.prev.netRtg),zn1(t.cur.netRtg))},{n:'Minuty loňských hráčů',t:'podíl letošních minut, které odehráli loňští hráči klubu',f:t=>t.returning,h:t=>t.returning+N+'%'}],T,{raz:1})
 tabulka($('tymstrelba'),[tymSl,...[['FG%','fgPct'],['2P%','fg2Pct'],['3P%','fg3Pct'],['FT%','ftPct'],['TS%','tsPct']].flatMap(([n,k])=>[{n,t:'loni a letos, řadí podle letošní hodnoty',f:t=>t.cur[k],h:t=>dv(c1(t.prev[k]),c1(t.cur[k]))},{n:'Změna',t:`změna ${n} v${N}procentních bodech`,f:t=>ro(t,k),h:t=>barva(ro(t,k)),cl:'tuc'}])],T,{raz:2})
 const[,li,ST]=SK[sk],P=hraci();$('limit').textContent=li()
 $('hraci').innerHTML=ST.map(([n,g,f,ok,dop])=>{const R=P.filter(ok).map(p=>({p,a:g(p.prev),b:g(p.cur)})).sort((x,y)=>(y.b-y.a)-(x.b-x.a)),bl=(t,Q)=>`<tbody><tr class="mez"><th colspan="3">${t}</th></tr>${Q.length?Q.map(r=>`<tr><td>${od(r.p)}<small>${esc(r.p.teams.join(' → '))}</small></td><td class="n">${dv(f(r.a).replace(N+'%',''),f(r.b).replace(N+'%',''))}</td><td class="n">${zm(roz(r.a,r.b,f),f)}</td></tr>`).join(''):'<tr><td colspan="3">Limitu zatím nikdo neodpovídá.</td></tr>'}</tbody>`
  return`<section><h2>${n}</h2><p class="napoveda">${dop?dop+', ':''}hráčů: ${R.length}</p><table class="tab zmeny"><thead><tr><th>Hráč</th><th>Loni → letos</th><th>Změna${f===pr?', p.'+N+'b.':''}</th></tr></thead>${bl('Největší nárůst',R.filter(r=>r.b>r.a).slice(0,10))}${bl('Největší pokles',R.filter(r=>r.b<r.a).slice(-10).reverse())}</table></section>`}).join('')
 const K=P.filter(p=>p.moved&&jednou(p));$('klimit').textContent=`${J()} Hráčů:${N}${K.length}.`
 const sl=(n,g,f)=>[{n,t:'loni a letos, řadí podle letošní hodnoty',f:p=>g(p.cur),h:p=>dv(f(g(p.prev)),f(g(p.cur)))},{n:'Změna',f:p=>roz(g(p.prev),g(p.cur),f),h:p=>zm(roz(g(p.prev),g(p.cur),f),f),cl:'tuc'}]
 tabulka($('klub'),[{n:'Hráč',v:1,f:p=>p.name.split(' ').pop(),h:p=>`${od(p)}<small class="lonsk">${esc([p.from,...p.teams].join(' → '))}</small>`,cl:'jmena'},...sl('Minuty',min,cas),...sl('Body',s=>s.pts/s.gp,f1),...sl('PER',s=>s.per,f1)],K,{raz:2})}
$('volby').onclick=e=>{const d=e.target.dataset;if(d.m)mod=d.m;else if(d.g)gp=+d.g;else return;kresli()}
kresli();zalozky(volby)}
