{// detail zabírá tolik sloupců, kolik je jich v dané záložce a šířce vidět
const sirka=()=>document.querySelectorAll('.det>td').forEach(d=>d.colSpan=[...d.parentNode.previousElementSibling.cells].filter(c=>getComputedStyle(c).display!=='none').length)
addEventListener('resize',sirka)
window.vykresli=g=>{
 const T=g.totalMinutes,S={1:g.team1,2:g.team2},jm={1:tymJm(g.team1.name),2:tymJm(g.team2.name)},sk=t=>S[t].recordedScore??S[t].score
 document.title=`${jm[1]} ${S[1].score}:${S[2].score} ${jm[2]}`
 $('t1').innerHTML=odkTym(SEZONA,jm[1]);$('t2').innerHTML=odkTym(SEZONA,jm[2])
 tvcom($('tv'),TVCOM,'Záznam na TVCOM',LETOS?STRANKA:'')
 $('skore').innerHTML=`${S[1].score}:${S[2].score}<small>${datum(g.date)}${g.numOT?`<span class="po">${g.numOT>1?`po ${g.numOT}\u00a0prodlouženích`:'po prodloužení'}</span>`:''}</small>`
 if(g.incomplete){$('pozn').hidden=false;$('pozn').textContent=!g.players[1].length?'FIBA LiveStats k\u00a0tomuto zápasu data nemá, známe jen výsledek.':`Data FIBA LiveStats k\u00a0tomuto zápasu končí předčasně: ${g.incomplete.period}.\u00a0čtvrtina, ${g.incomplete.clock}\u00a0do konce, stav ${sk(1)}:${sk(2)}. Rotace a\u00a0statistiky zahrnují jen zaznamenanou část.`}

 if(!g.players[1].length){document.querySelectorAll('#zal,#s-hraci,.dve,main>details').forEach(e=>e.remove());return}
 // hráči: jedna tabulka pro rotace i box score
 // odstín políčka podle času na hřišti: celá minuta, přes 45 s, do 45 s, do 30 s, do 15 s
 const od=m=>m.fullMinute?100:m.onCourtSeconds>45?85:m.onCourtSeconds>30?50:m.onCourtSeconds>15?35:20
 const pol=(p,q)=>p.minutes.slice(q.startMinute,q.endMinute).map(m=>m.onCourt||m.pts?`<i data-m="${m.minute}" class="o${od(m)}">${m.pts||''}</i>`:'<i></i>').join('')
 $('hraci').innerHTML=['1','2'].map(t=>`<div class="sekce t${t}"><h2><span class="klic"></span>${esc(jm[t])}</h2><div class="ram"><div class="ovl"><div class="pruh" aria-hidden="true"><i></i></div><button class="dal">Další statistiky</button></div><div class="posun"><table class="hr" style="--minut:${T};--casti:${g.periods.length}"><thead><tr><th>Hráč</th><th class="g"><span class="osa">${g.periods.map(p=>`<span style="flex:${p.duration}">${p.label}</span>`).join('')}</span></th>${SL.map(([k,l])=>`<th class="${k==='pts'?'pts':k==='min'?'min':'box'}">${l}</th>`).join('')}</tr></thead><tbody>${g.players[t].map((p,i,a)=>{
  const dnp=p.isDNP||!p.totalSeconds,s=p.gameStats||{}
  return`<tr data-t="${t}" data-i="${i}" class="${dnp?'':'hrac'} ${p.isStarter?'zakl':''} ${!p.isStarter&&a[i-1]?.isStarter?'lavice':''}"><td class="jm">${dnp?esc(p.name):`<button class="roz" aria-expanded="false">${esc(p.name)}</button>`}</td><td class="g">${dnp?'':`<div class="rot" data-t="${t}" data-i="${i}">${g.periods.map(q=>`<span style="flex:${q.duration}">${pol(p,q)}</span>`).join('')}</div>`}</td>${SL.map(([k])=>`<td class="n ${k==='pts'?'pts':k==='min'?'min':'box'} ${k==='pm'?tr(p.totalPlusMinus):''}">${dnp?(k==='min'?'DNP':k==='pts'?'<span class="dnp">DNP</span>':''):bunka(k,s,p.totalSeconds,p.totalPlusMinus)}</td>`).join('')}</tr>`}).join('')}</tbody></table></div><div class="pruh" aria-hidden="true"><i></i></div></div></div>`).join('')

 const pos=[...document.querySelectorAll('#hraci .posun')]
 // box score: posuvník a šipka, jen když tabulka pokračuje vpravo
 const ramy=()=>pos.forEach(p=>{const R=p.parentNode,mx=p.scrollWidth-p.clientWidth;R.classList.toggle('pretece',mx>2);const v=mx-p.scrollLeft>2;R.classList.toggle('vic',v);R.querySelector('.dal').textContent=v?'Další statistiky':'Zpět na začátek'
  R.querySelectorAll('.pruh i').forEach(i=>{i.style.width=p.clientWidth/p.scrollWidth*100+'%';i.style.left=p.scrollLeft/p.scrollWidth*100+'%'})})
 pos.forEach(p=>{const R=p.parentNode;R.querySelector('.dal').onclick=()=>p.scrollTo({left:R.classList.contains('vic')?p.scrollLeft+p.clientWidth*.55:0,behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth'})
  R.querySelectorAll('.pruh').forEach(b=>{let z=null;b.onpointerdown=e=>{z={x:e.clientX,s:p.scrollLeft};b.setPointerCapture(e.pointerId)};b.onpointermove=e=>{if(z)p.scrollLeft=z.s+(e.clientX-z.x)/b.clientWidth*p.scrollWidth};b.onpointerup=b.onpointercancel=()=>z=null})})
 posuvnik(pos,g.periods,T,g.numOT,ramy)

 // detail po čtvrtinách
 const DS=SL.filter(([k])=>['min','pts','reb','ast','fg','fg3','pm'].includes(k))
 $('hraci').onclick=e=>{const r=e.target.closest('.hrac');if(!r||e.target.closest('a'))return
  const b=r.querySelector('.roz'),o=b.getAttribute('aria-expanded')==='true';b.setAttribute('aria-expanded',!o);tip.hidden=true
  if(o){r.nextElementSibling.remove();return}
  const p=g.players[r.dataset.t][r.dataset.i],n=document.createElement('tr');n.className='det'
  n.innerHTML=`<td><div class="celkem"><b>${esc(p.name)}, celý zápas</b>${SL.map(([k,l])=>`<span><small>${l}</small><span class="n ${k==='pm'?tr(p.totalPlusMinus):''}">${bunka(k,p.gameStats||{},p.totalSeconds,p.totalPlusMinus)}</span></span>`).join('')}</div><table><thead><tr><th>Úsek</th>${DS.map(d=>`<th>${d[1]}</th>`).join('')}</tr></thead><tbody>${g.periods.map(q=>{const ms=p.minutes.filter(m=>m.minute>=q.startMinute&&m.minute<q.endMinute),s={};let sec=0,pm=0
   ms.forEach(m=>{sec+=m.onCourtSeconds||0;if(m.onCourt)pm+=m.plusMinus||0;for(const k in m.stats||{})s[k]=(s[k]||0)+m.stats[k]})
   return`<tr><td>${q.label}</td>${DS.map(([k])=>`<td class="n ${k==='pm'?tr(pm):''}">${bunka(k,s,sec,pm)}</td>`).join('')}</tr>`}).join('')}</tbody></table>${p.slug?`<a class="profil" href="${U.hrac(p.slug)}">Profil hráče</a>`:''}</td>`
  r.after(n);sirka()}

 // minuta pod kurzorem (jen myš, na dotyk slouží detail)
 const tip=$('tip')
 $('hraci').onpointermove=e=>{const b=e.target.closest('.rot'),c=e.target.closest('[data-m]');if(!b||!c||e.pointerType!=='mouse'){tip.hidden=true;return}
  const mi=+c.dataset.m,p=g.players[b.dataset.t][b.dataset.i],m=p.minutes.find(x=>x.minute===mi)
  if(!m){tip.hidden=true;return}
  bublina(e,`${esc(p.name)} #${esc(p.shirtNumber)}, ${mi+1}.\u00a0minuta`,m.onCourtSeconds,m.plusMinus,m.stats||{})}
 $('hraci').onpointerleave=()=>tip.hidden=true

 // vývoj skóre
 const tl=g.scoreTimeline||[],box=$('graf')
 const kresli=()=>{const W=box.clientWidth,H=280,L=34,B=26,O=22;if(!W||tl.length<2)return
  const ds=tl.map(d=>d.s1-d.s2),mx=Math.max(5,...ds.map(Math.abs)),x=t=>L+t/(T*60)*(W-L-2),y=d=>O+(H-O-B)/2*(1-d/mx),kr=mx>24?10:mx>10?5:2
  const plocha=f=>{let p=`M${x(0)} ${y(0)}`,v=0;for(const d of tl){p+=`H${x(d.t)}`;v=f(d.s1-d.s2);p+=`V${y(v)}`}const k=g.incomplete?tl[tl.length-1].t:T*60;return p+`H${x(k)}V${y(0)}Z`}
  let o=(g.clutch?.windows||[]).map(([a,b])=>`<rect x="${x(a)}" y="${O}" width="${Math.max(1,x(b)-x(a))}" height="${H-O-B}" fill="#f3dfb8"/>`).join('');for(let v=-Math.floor(mx/kr)*kr;v<=mx;v+=kr)o+=`<path d="M${L} ${y(v)}H${W-2}" stroke="${v?'#ece5db':'#17130f'}"/><text x="${L-8}" y="${y(v)+5}" text-anchor="end">${Math.abs(v)}</text>`
  g.periods.forEach((p,i)=>{if(i)o+=`<path d="M${x(p.startMinute*60)} ${O}V${H-B}" stroke="#a99e91"/>`;o+=`<text x="${x((p.startMinute+p.endMinute)*30)}" y="${H-6}" text-anchor="middle">${p.label}</text>`})
  box.innerHTML=`<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Vývoj rozdílu skóre">${o}<path d="${plocha(d=>Math.max(0,d))}" class="t1" fill="var(--c100)"/><path d="${plocha(d=>Math.min(0,d))}" class="t2" fill="var(--c100)"/><path d="M${L} ${y(0)}H${W-2}" stroke="#17130f"/><path id="ruka" stroke="#17130f" stroke-width="2"/></svg>`
  box.onpointermove=box.onpointerdown=e=>{const r=box.getBoundingClientRect(),t=Math.max(0,Math.min(T*60,(e.clientX-r.left-L)/(W-L-2)*T*60)),d=tl.filter(d=>d.t<=t).pop()||tl[0]
   $('ruka').setAttribute('d',`M${x(t)} ${O}V${H-B}`);$('stav').innerHTML=`${Math.min(T,Math.floor(t/60)+1)}.\u00a0minuta, stav <b class="n" style="font-size:20px">${d.s1}:${d.s2}</b>`}}
 $('stav').textContent='Nad osou vedou domácí, pod osou hosté. Dotykem nebo myší zjistíš stav.'
 $('lgd').innerHTML=`<span class="t1"><span class="klic"></span>${esc(jm[1])}</span><br><span class="t2"><span class="klic"></span>${esc(jm[2])}</span>`
 if(g.clutch){const c=g.clutch,V=[1,2].flatMap(t=>g.players[t]).filter(p=>p.clutch?.stats.pts),bo=t=>g.players[t].reduce((a,p)=>a+(p.clutch?.stats.pts||0),0),mx=Math.max(0,...V.map(p=>p.clutch.stats.pts)),N=V.filter(p=>p.clutch.stats.pts===mx).map(p=>esc(tymJm(`${p.firstName} ${p.familyName}`)))
  $('clutch').hidden=false;$('clutch').innerHTML=`<span class="klic cl"></span>Clutch time trval ${mmss(c.seconds)}\u00a0min a\u00a0začal za stavu ${c.start.score1}:${c.start.score2}. Body v\u00a0něm ${bo(1)}:${bo(2)}${N.length&&N.length<4?`, nejvíc ${N.join(' a\u00a0')} (${mx})`:''}.<small>Posledních 5\u00a0minut 4.\u00a0čtvrtiny a\u00a0prodloužení, dokud je rozdíl skóre do 5\u00a0bodů.</small>`}
 const ro=new ResizeObserver(kresli);ro.observe(box)

 // srovnání týmů
 const su=(t,k)=>g.players[t].reduce((a,p)=>a+(p.gameStats?.[k]||0),0),q=(t,k)=>g.teamShotStats?.[t]?.qualifiers?.[k]?.pts||0,x=(t,k)=>g.teamShotStats?.[t]?.[k]||0
 const R=[],pr=(n,m,a)=>{const v=t=>su(t,a)?Math.round(su(t,m)/su(t,a)*100):0;R.push([n,v(1),v(2),1,t=>`${v(t)}\u00a0% <small>${su(t,m)}/${su(t,a)}</small>`])},c=(n,k,l=1,f)=>R.push([n,su(1,k),su(2,k),l,f||(t=>su(t,k))])
 R.push(['Body',sk(1),sk(2),1,t=>sk(t)]);pr('Střelba z\u00a0pole','fgm','fga');pr('Dvojky','fg2m','fg2a');pr('Trojky','fg3m','fg3a');pr('Trestné hody','ftm','fta')
 c('Doskoky','reb',1,t=>`${su(t,'reb')} <small>${su(t,'oreb')}+${su(t,'dreb')}</small>`);c('Asistence','ast');c('Zisky','stl');c('Bloky','blk');c('Ztráty','tov',0);c('Osobní chyby','pf',0)
 if(!BEZ_SITUACI(SEZONA))for(const[n,k]of[['Body ze ztrát soupeře','fromturnover'],['Body z\u00a0vymezeného území','paint'],['Body z\u00a0druhých šancí','secondchance'],['Body z\u00a0protiútoků','fastbreak']])R.push([n,q(1,k),q(2,k),1,t=>q(t,k)])
 R.push(['Body z\u00a0lavičky',x(1,'benchPts'),x(2,'benchPts'),1,t=>`${x(t,'benchPts')} <small>${sk(t)?Math.round(x(t,'benchPts')/sk(t)*100):0}\u00a0%</small>`],['Největší vedení',x(1,'biggestLead'),x(2,'biggestLead'),1,t=>x(t,'biggestLead')],['Nejdelší šňůra bodů',x(1,'biggestRun'),x(2,'biggestRun'),1,t=>x(t,'biggestRun')])
 $('srovtab').innerHTML=`<div class="par"><b>${esc(jm[1])}</b><span></span><b>${esc(jm[2])}</b></div>`+R.map(([n,a,b,l,f])=>`<div class="par"><span class="n ${(l?a>b:a<b)?'v':''}">${f(1)}</span><span>${n}</span><span class="n ${(l?b>a:b<a)?'v':''}">${f(2)}</span></div>${a+b?`<div class="delic"><i class="t1" style="flex:${a}"></i><i class="t2" style="flex:${b}"></i></div>`:''}`).join('')
}
const m=document.querySelector('main'),z=$('zal'),prepni=k=>{m.dataset.zal=k;sirka();document.querySelectorAll('#hraci .posun').forEach(p=>p.scrollLeft=0);dispatchEvent(new Event('zalozka'));z.querySelectorAll('button').forEach(b=>b.setAttribute('aria-selected',b.dataset.z===k))}
z.onclick=e=>e.target.dataset.z&&prepni(e.target.dataset.z)
if(['box','vyvoj','srov'].includes(location.hash.slice(1)))prepni(location.hash.slice(1))
const id=STRANKA,s=document.createElement('script')
s.src=`${U.data}zapasy/${id}.js`;s.onerror=()=>{$('skore').textContent='';$('t1').textContent='Zápas nenalezen'};document.body.append(s)}
