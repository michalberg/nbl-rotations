// Kariéra hráče: sezóny pod sebou, vývoj zvolené statistiky a kariérní maxima; bilance a průměry podle soupeřů
function kariera(P,el){
 if(!P.kar.R.length){el.innerHTML='<p>V\u00a0datech od sezóny 2017/18 hráč v\u00a0lize nenastoupil.</p>';return}
 const{K,R,M}=P.kar,N='\u00a0',I=Object.fromEntries(K.map((k,i)=>[k,i+2])),MIN_Z=10
 const des=v=>v.toFixed(1).replace('.',','),roz=v=>(v>0?'+':v<0?'−':'')+des(Math.abs(v)),pc=(m,a)=>a?m/a*100:null
 const soucet=T=>T.reduce((a,t)=>a.map((v,i)=>i<2?v:v+t[i]),['','',...K.map(()=>0)])
 // sloupec: [klíč, nadpis, vysvětlení, hodnota z řádku a režimu, zápis, méně je lépe]
 const na=k=>(t,r)=>r==='celkem'?t[I[k]]:r==='na36'?t[I[k]]/t[I.sec]*2160:t[I[k]]/t[I.z]
 const cis=(v,r)=>r==='celkem'?String(v):des(v)
 const SL=[['pts','PTS','body'],['reb','REB','doskoky'],['ast','AST','asistence'],['stl','STL','zisky'],['blk','BLK','bloky'],['tov','TO','ztráty',1]].map(([k,n,t,l])=>[k,n,t,na(k),cis,l])
 const US=[['fg','FG%','úspěšnost střelby z'+N+'pole'],['fg3','3P%','úspěšnost trojek'],['ft','FT%','úspěšnost trestných hodů']].map(([k,n,t])=>[k,n,t,x=>pc(x[I[k+'m']],x[I[k+'a']]),des])
 const TS=['ts','TS%','úspěšnost střelby včetně trojek a'+N+'trestných hodů',x=>pc(x[I.pts]/2,x[I.fga]+.44*x[I.fta]),des]
 const PM=['pm','+/−','rozdíl skóre s'+N+'hráčem na hřišti',na('pm'),(v,r)=>r==='celkem'?zn(v):roz(v)]
 const MI=['sec','MIN','minuty',(t,r)=>r==='celkem'?t[I.sec]:t[I.sec]/t[I.z],(v,r)=>r==='celkem'?String(Math.round(v/60)):mmss(Math.floor(v))]
 const C=[MI,...SL,...US,TS,PM],G=[...SL.slice(0,5),MI,...US,TS]
 const S=R.map(([s,id,T])=>({s,id,T,u:soucet(T)})),celk=soucet(S.map(x=>x.u)),kluby=[...new Set(S.flatMap(x=>x.T.map(t=>t[1])))]
 let rezim='zapas',stat='pts'
 const stranka=x=>x.id===P.id?`<b>${x.s}</b>`:`<a href="${U.hrac(x.id)}#zal-kar">${x.s}</a>`
 function tabulka(){
  const nej=C.map(([,,,f,,l])=>{const V=S.filter(x=>x.u[I.z]>=MIN_Z).map(x=>f(x.u,rezim)).filter(v=>v!=null);return V.length>1?Math[l?'min':'max'](...V):null})
  const bu=(t,b)=>`<td class="n">${t[I.z]}</td>`+C.map(([,,,f,z],i)=>{const v=f(t,rezim);return`<td class="n${b&&v!=null&&v===nej[i]&&t[I.z]>=MIN_Z?' nejs':''}">${v==null||Number.isNaN(v)?'–':z(v,rezim)}</td>`}).join('')
  el.querySelector('.kart').innerHTML=`<table class="tab radky kar"><thead><tr><th class="vlevo">Sezóna</th><th class="vlevo">Tým</th><th title="odehrané zápasy">Z</th>${C.map(([,n,t])=>`<th title="${t}">${n}</th>`).join('')}</tr></thead><tbody>${S.map(x=>`<tr class="${x.id===P.id?'ted':''}"><td class="vlevo">${stranka(x)}</td><td class="vlevo">${x.T.length>1?`${x.T.length}${N}týmy`:odkTym(x.s,x.T[0][1])}</td>${bu(x.u,1)}</tr>`+(x.T.length>1?x.T.map(t=>`<tr class="cast"><td></td><td class="vlevo">${odkTym(x.s,t[1])}</td>${bu(t)}</tr>`).join(''):'')).join('')}</tbody>${S.length>1?`<tfoot><tr><td class="vlevo">Kariéra</td><td class="vlevo">${S.length}${N}${S.length<5?'sezóny':'sezón'}</td>${bu(celk)}</tr></tfoot>`:''}</table>`}
 function graf(){
  const c=G.find(g=>g[0]===stat),r=['pts','reb','ast','stl','blk'].includes(stat)||stat==='sec'?rezim==='na36'&&stat==='sec'?'zapas':rezim:'zapas'
  // roky, kdy v lize nehrál, zůstanou v ose jako mezera
  const od=+S[0].s.slice(0,4),po=+S.at(-1).s.slice(0,4),V=Array.from({length:po-od+1},(_,i)=>{const x=S.find(x=>+x.s.slice(0,4)===od+i);return{rok:`${od+i}-${String(od+i+1).slice(2)}`,x,v:x?c[3](x.u,r):null}}),mx=Math.max(...V.map(q=>q.v||0))||1
  cipy(el.querySelector('.kvol'),G.map(g=>[g[0],g[1]]),stat,k=>{stat=k;graf()})
  el.querySelector('.kgraf').innerHTML=V.map(q=>`<div class="ksl${q.x?.id===P.id?' ted':''}" tabindex="${q.v==null?-1:0}" ${q.x?`data-t="${esc(`${q.rok}, ${q.x.T.map(t=>t[1]).join(' → ')}`)}" data-z="${q.x.u[I.z]}"`:''}><b>${q.v==null?'':c[4](q.v,r)}</b><i style="height:${q.v?Math.max(1,q.v/mx*100):0}%"></i><span>${q.rok.slice(2)}</span></div>`).join('')
  el.querySelector('.kpopis').textContent=`${c[2][0].toUpperCase()+c[2].slice(1)}${['pts','reb','ast','stl','blk','sec'].includes(stat)?{zapas:' na zápas',na36:' na 36 minut',celkem:' celkem'}[r]:', v procentech'}`}
 const NM={pts:'Body',reb:'Doskoky',ast:'Asistence',stl:'Zisky',blk:'Bloky',fg3m:'Trojky',sec:'Minuty',pm:'+/−'}
 el.innerHTML=`<div class="filtry krez"><div>${[['zapas','Na zápas'],['na36','Na 36'+N+'minut'],['celkem','Celkem']].map(([k,n])=>`<button data-r="${k}">${n}</button>`).join('')}</div></div><div class="posun kart"></div>
 <p class="napoveda">${S.length>1?`Tučně je hráčova nejlepší sezóna, počítají se ty s${N}aspoň ${MIN_Z}${N}zápasy. `:'V'+N+'datech má hráč zatím jednu sezónu. '}Včetně play-off, bez baráže. Data začínají sezónou 2017-18${S[0].s==='2017-18'?', dřívější zápasy hráče v'+N+'nich nejsou':''}.</p>
 <div class="dva kdva">${S.length>1?'<section><h2>Vývoj</h2><div class="volba kvol" role="group" aria-label="Statistika v grafu"></div><p class="obd kpopis"></p><div class="kgraf"></div></section>':''}<section><h2>Kariérní maxima</h2><table class="tab"><thead><tr><th></th><th>Max</th><th class="vlevo">Zápas</th><th>Datum</th></tr></thead><tbody>${Object.keys(NM).filter(k=>M[k]).map(k=>{const[v,i,d,s,doma]=M[k];return`<tr><td>${NM[k]}</td><td class="n">${k==='sec'?mmss(v):k==='pm'?zn(v):v}</td><td class="vlevo"><a href="${U.zapas(i)}">${doma?'':'@'+N}${esc(s)}</a></td><td class="n kd">${datum(d)}</td></tr>`}).join('')}</tbody></table></section></div>`
 const vse=()=>{el.querySelectorAll('[data-r]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.r===rezim));tabulka();if(S.length>1)graf()}
 el.querySelector('.krez').onclick=e=>{if(e.target.dataset.r){rezim=e.target.dataset.r;vse()}}
 const g=el.querySelector('.kgraf'),t=$('tip');if(g){const uk=e=>{const s=e.target.closest('[data-t]');if(!s){t.hidden=true;return}t.innerHTML=`<b>${esc(s.dataset.t)}</b>${s.querySelector('b').textContent} (${s.dataset.z}${N}zápasů)`;t.hidden=false;const r=s.getBoundingClientRect();t.style.left=Math.max(8,Math.min(innerWidth-t.offsetWidth-8,r.left+r.width/2-t.offsetWidth/2))+'px';t.style.top=Math.max(8,r.top-t.offsetHeight-6)+'px'};g.onpointermove=uk;g.onfocusin=uk;g.onpointerleave=g.onfocusout=()=>t.hidden=true}
 vse()}
function souperi(P,el){
 const{K,S:V}=P.sou,N='\u00a0',I=Object.fromEntries(K.map((k,i)=>[k,i+2])),q=(x,k)=>x[I[k]],na=k=>x=>q(x,k)/q(x,'z')
 if(!V.length){el.innerHTML='<p>V\u00a0datech od sezóny 2017/18 hráč v\u00a0lize nenastoupil.</p>';return}
 const us=(k,n,t)=>({n,t,f:x=>pc(q(x,k+'m'),q(x,k+'a'))})
 const SL=[{n:'Soupeř',t:'řadit podle abecedy',v:1,f:x=>x[0],h:x=>odkTym(x[1],x[0])},{n:'Z',t:'odehrané zápasy',f:x=>q(x,'z'),h:x=>q(x,'z')},{n:'Bilance',t:'výhry a'+N+'prohry v'+N+'zápasech, kde hráč nastoupil, řadí se podle podílu výher',f:x=>q(x,'v')/q(x,'z'),h:x=>`${q(x,'v')}–${q(x,'p')}`},
  {n:'MIN',t:'minuty na zápas',f:na('sec'),h:x=>mmss(Math.floor(na('sec')(x)))},...[['pts','PTS','body'],['reb','REB','doskoky'],['ast','AST','asistence'],['stl','STL','zisky'],['blk','BLK','bloky'],['tov','TO','ztráty',1]].map(([k,n,t,l])=>({n,t:t+' na zápas',f:na(k),l})),
  us('fg','FG%','úspěšnost střelby z'+N+'pole'),us('fg3','3P%','úspěšnost trojek'),us('ft','FT%','úspěšnost trestných hodů'),{n:'TS%',t:'úspěšnost střelby včetně trojek a'+N+'trestných hodů',f:x=>pc(q(x,'pts')/2,q(x,'fga')+.44*q(x,'fta'))},{n:'+/−',t:'rozdíl skóre s'+N+'hráčem na hřišti na zápas',f:na('pm'),h:x=>zn1(+na('pm')(x).toFixed(1))}]
 // řádky [soupeř, sezóna, součty]; za kariéru se sečtou, odkaz vede na poslední společnou sezónu
 const kar=Object.values(V.reduce((a,x)=>{const y=a[x[0]];a[x[0]]=y?x.map((v,i)=>i<2?v:v+y[i]):x;return a},{})),sez=V.filter(x=>x[1]===P.s)
 let vid='kar',raz=4,dolu=true
 el.innerHTML='<div class="filtry krez"><div></div></div><div class="souk"></div><p class="napoveda">Průměry na zápas, jen zápasy, do kterých hráč nastoupil. Včetně play-off, bez baráže. Data začínají sezónou 2017\u201118.</p>'
 const kresli=()=>{cipy(el.querySelector('.krez>div'),[['kar','Celá kariéra'],['sez',`Sezóna ${P.s}`]],vid,k=>{vid=k;kresli()})
  const R=vid==='kar'?kar:sez,t=el.querySelector('.souk');if(!R.length){t.innerHTML='<p>V\u00a0této sezóně hráč nenastoupil.</p>';return}
  tabulka(t,SL,R,{raz,dolu,cl:'kar',po:(r,d)=>{raz=r;dolu=d}})}
 kresli()}
