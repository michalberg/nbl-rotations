// Co se v zápase právě děje: stav po n akcích, šňůry, období bez bodů, fauly, karty do obrazu a slovní průběh.
// Vše se počítá jen z akcí, které už obraz ukázal. D: {tymy: [{n, k, h: {číslo: [jméno, dres, základ, celé jméno]}}], akce: [...]}
const DEJE=(()=>{
const N='\u00a0',delka=p=>p>4?300:600,uplynulo=(p,s)=>(p<=4?(p-1)*600:2400+(p-5)*300)+delka(p)-s,cas=e=>uplynulo(e[0],e[1])
const hh=s=>`${Math.floor(s/60)}:${String(Math.floor(s%60)).padStart(2,'0')}`
const body=e=>!e[6]?0:e[4]==='freethrow'?1:e[4]==='2pt'?2:e[4]==='3pt'?3:0,strela=e=>e[4]==='2pt'||e[4]==='3pt'
const slovo=(n,a,b,c)=>`${n}${N}${n===1?a:n>1&&n<5?b:c}`,bodu=n=>slovo(n,'bod','body','bodů')
const NIC=()=>({fgm:0,fga:0,fg3m:0,fg3a:0,ftm:0,fta:0,reb:0,oreb:0,ast:0,stl:0,blk:0,tov:0,pf:0})

// hráči a týmy po prvních n akcích, u: odehrané sekundy
function stav(D,n,u=0){
 const T=D.tymy.map(t=>Object.fromEntries(Object.entries(t.h).map(([k,[jm,c,z,cele]])=>[k,{jm,c,cele,on:false,hral:!!z,pts:0,sek:0,pm:0,od:z?0:null,vstup:z?0:null,zakl:!!z,useky:[],mb:{},...NIC()}]))),C=[NIC(),NIC()]
 const nah=T.map(t=>new Set(Object.keys(t).filter(k=>t[k].od!=null))),hriste=nah.map(s=>new Set(s))
 for(const e of D.akce.slice(0,n)){const[,,t,h,a,d,uspech]=e;if(!t)continue
  const zname=T[t-1][h],p=zname||{},pr=(k,v=1)=>{p[k]=(p[k]||0)+v;if(zname&&k in C[t-1])C[t-1][k]+=v},b=body(e)
  if(b&&zname){const m=Math.min(Math.floor(cas(e)/60),uplynulo(e[0],0)/60-1);p.mb[m]=(p.mb[m]||0)+b}
  if(b)for(const i of[0,1])for(const k of nah[i])if(T[i][k])T[i][k].pm+=i===t-1?b:-b
  if(strela(e)){pr('fga');if(a==='3pt')pr('fg3a');if(uspech){pr('fgm');if(a==='3pt')pr('fg3m');pr('pts',+a[0])}}
  else if(a==='freethrow'){pr('fta');if(uspech){pr('ftm');pr('pts')}}
  else if(a==='rebound'){pr('reb');if(d==='offensive')pr('oreb')}
  else if(a==='foul')pr('pf')
  else if(a==='substitution'){if(!zname)continue
   if(d==='in'){p.hral=true;p.od??=cas(e);p.vstup??=cas(e);nah[t-1].add(String(h))}else{if(p.od!=null){p.sek+=Math.max(0,cas(e)-p.od);p.useky.push([p.od,cas(e)])}p.od=null;nah[t-1].delete(String(h))}
   // střídání se zapisuje po jednom, sestava platí, až je zase pět hráčů
   if(nah[t-1].size===5)hriste[t-1]=new Set(nah[t-1])}
  else{const k={assist:'ast',steal:'stl',block:'blk',turnover:'tov'}[a];if(k)pr(k)}}
 T.forEach((t,i)=>{for(const k in t){const p=t[k];if(p.od!=null){p.sek+=Math.max(0,u-p.od);p.useky.push([p.od,u])}p.on=hriste[i].has(k)}})
 return{T,C}}

// základní pětka podle dresu, za ní lavička v pořadí, v jakém hráči nastoupili, a nakonec ti, kdo ještě nehráli
const poradi=t=>Object.entries(t).sort(([,p],[,q])=>q.zakl-p.zakl||(p.vstup??1e9)-(q.vstup??1e9)||p.c-q.c)
// minuty hráče: [podíl minuty na hřišti, body], rozehraná minuta se měří proti tomu, co z ní uplynulo
const minuty=(p,u)=>Array.from({length:Math.ceil(u/60)},(_,m)=>{const a=m*60,b=Math.min(u,a+60);return[p.useky.reduce((s,[x,y])=>s+Math.max(0,Math.min(y,b)-Math.max(x,a)),0)/(b-a),p.mb[m]||0]})

// šňůra, která právě trvá: soupeř mezitím dal nejvýš čtvrtinu toho, co tým nad osm bodů, tedy 8:0, 12:1, 16:2
function snura(A,n,u){let naj=null;const s=[0,0];let posl=null
 for(let i=n-1;i>=0;i--){const e=A[i],v=body(e);if(!v)continue;const t=e[2];posl??=cas(e);s[t-1]+=v
  const a=s[t-1],b=s[2-t],sila=a-4*b;if(sila>=8&&(!naj||sila>=naj.sila))naj={t,a,b,sila,od:cas(e),trva:Math.max(1,u-cas(e))}
  if(s[0]>4&&s[1]>4)break}
 return naj&&u-posl<240?naj:null}
// body v řadě bez jediného bodu soupeře
function vRade(A,n){let t=0,b=0;for(let i=n-1;i>=0;i--){const v=body(A[i]);if(!v)continue;t||=A[i][2];if(A[i][2]!==t)break;b+=v}return{t,b}}
// jak dlouho tým nedal bod a jak dlouho koš ze hry
function sucho(A,n,u,t){let bod=null,kos=null,th=0;for(let i=n-1;i>=0&&kos==null;i--){const e=A[i],v=body(e);if(!v||e[2]!==t)continue;bod??=cas(e);if(strela(e))kos=cas(e);else th++}
 return{bod:u-(bod??0),kos:u-(kos??0),th}}
// kolik time-outů týmu zbývá po n akcích: dva v prvním poločase, tři ve druhém, z nich nejvýš dva v posledních dvou minutách, jeden v každém prodloužení
const obdobi=p=>p<3?1:p<5?2:p
function timeouty(A,n,t){const[p,s]=A[n-1],T=A.slice(0,n).filter(e=>e[4]==='timeout'&&e[5]!=='officials'&&e[2]===t&&obdobi(e[0])===obdobi(p)),z=(p<3?2:p<5?3:1)-T.length
 return Math.max(0,p===4&&s<=120?Math.min(z,2-T.filter(e=>e[0]===4&&e[1]<=120).length):z)}
const problem=(p,c)=>p.pf>=4||p.pf===3&&c<=2

// karty pro okamžik mezi akcemi od a po; stačí porovnat stav před a po, nic se nepamatuje. v: důležitost, 1 je nejvyšší
const stupen=s=>s?Math.floor((s.a-4)/4):0
function karty(D,od,po,u0,u,c,kratce){const A=D.akce,V=[],S=stav(D,po,u),tym=t=>({t,jm:kratce(t-1),c:'',tym:1})
 const s0=snura(A,od,u0),s1=snura(A,po,u);if(s1&&stupen(s1)>(s0&&s0.t===s1.t?stupen(s0):0))V.push({...tym(s1.t),co:`šňůra ${s1.a}:${s1.b}`,cis:`za posledních ${hh(s1.trva)}`,v:2,k:'snura'})
 for(const t of[1,2]){const a=sucho(A,od,u0,t),b=sucho(A,po,u,t)
  for(const m of[180,300,420]){if(a.bod<m&&b.bod>=m)V.push({...tym(t),co:`${hh(m)} bez bodu`,cis:'',v:2,k:'sucho'+t});else if(m>180&&a.kos<m&&b.kos>=m)V.push({...tym(t),co:`${hh(m)} bez koše ze${N}hry`,cis:b.th?`jen ${bodu(b.th)} z${N}trestných hodů`:'',v:3,k:'sucho'+t})}
  if(b.bod<a.bod){const e=A.slice(od,po).find(e=>e[2]===t&&body(e)),d=e?cas(e)-(u0-a.bod):0;if(d>=180)V.push({...tym(t),co:`první body po ${hh(d)}`,cis:'',v:3,k:'sucho'+t})}}
 // smazaná ztráta: vyrovnání poté, co tým prohrával aspoň o deset
 {let r=0,dno=[0,0];for(let i=0;i<po;i++){const v=body(A[i]);if(!v)continue;r+=A[i][2]===1?v:-v;for(const t of[0,1]){const m=t?-r:r;if(m>=0){if(i>=od&&dno[t]>=10)V.push({...tym(t+1),co:m?'jde do vedení':'vyrovnává',cis:`v${N}zápase prohrával tým už o${N}${dno[t]}`,v:1,k:'obrat'});dno[t]=0}else dno[t]=Math.max(dno[t],-m)}}}
 for(let i=od;i<po;i++)if(A[i][4]==='timeout'&&A[i][5]!=='officials'&&A[i][2]){const z=timeouty(A,i+1,A[i][2]);V.push({...tym(A[i][2]),co:'time-out',cis:`v${N}${A[i][0]>4?'prodloužení':'poločase'} ${z?`${z>1?'zbývají':'zbývá'} ještě ${z}`:'už žádný nezbývá'}`,v:2,k:'timeout'})}
 for(let i=od;i<po;i++){const e=A[i],[p,,t,h,a,d]=e,x=t&&S.T[t-1][h];if(!x)continue;const pr=(co,cis,v,k,dal)=>V.push({t,h,jm:x.jm,c:x.c,co,cis,v,k:k+x.jm,...dal})
  if(a==='foul'&&x.pf>=3){if(x.pf>=5)pr('vyloučení pro 5'+N+'chyb',bodu(x.pts),1,'faul');else pr(`${x.pf}.${N}osobní chyba`,x.pf===4?'hrozí vyloučení':p<=2?'ještě v'+N+'1.'+N+'poločase':bodu(x.pts),problem(x,p)?2:3,'faul')}
  // karta ke každému koši a trestným hodům, zajímavost nahradí běžný druhý řádek
  const b=body(e),th=a==='freethrow'&&/^(\d)of\1$/.test(d);if(b||th){
   let q=0,rada=0,sam=0,jeSam=true;for(let j=i;j>=0;j--){const f=A[j];if(f[2]!==t)continue;const w=body(f);if(f[3]===h){if(f[0]===p)q+=w;if(strela(f)&&rada>=0){if(f[6])rada++;else rada=-rada-1}}if(w&&jeSam){if(f[3]===h)sam+=w;else jeSam=false}}
   rada=rada<0?-rada-1:rada
   const zaj=b&&(q>=10&&q-b<10?`${bodu(q)} ve${N}${p>4?'prodloužení':p+`.${N}čtvrtině`}`.replace(/ve(\u00a0[14])/,'v$1'):sam>=8&&sam-b<8?`posledních ${sam}${N}bodů týmu`:strela(e)&&rada>=4?`${rada}.${N}proměněná střela v${N}řadě`:'')
   if(strela(e)||th){const as=strela(e)&&A.slice(i+1,i+4).find(f=>f[4]==='assist'&&f[2]===t&&f[1]===e[1])
    pr((th?'trestné hody':a==='3pt'?'trojka':/dunk/.test(d)?'smeč':'koš')+(as?`, asistence ${S.T[t-1][as[3]]?.jm||''}`:''),`<b>${x.pts}</b> b. · ${zaj||(th?`${x.ftm}/${x.fta} TH`:a==='3pt'?`${x.fg3m}/${x.fg3a} za tři`:`${x.fgm}/${x.fga} z${N}pole`)}`,zaj?2:3,'kos',{strela:th?'th':a,zaj:!!zaj})}}
  else if(a==='block')pr('blok',`<b>${x.blk}</b> ${x.blk===1?'blok':x.blk<5?'bloky':'bloků'} v${N}zápase`,3,'kos')
  else if(a==='steal')pr('zisk',`<b>${x.stl}</b> ${x.stl===1?'zisk':x.stl<5?'zisky':'zisků'} v${N}zápase`,3,'kos')}
 return V}

// přestávka, během které hodiny stojí: time-out nebo konec čtvrtiny
function pauza(A,n,c){if(!n)return'';const u=uplynulo(...c);if(c[1]>=delka(c[0]))return c[0]>1?'ctvrtina':'zacatek'
 for(let i=n-1;i>=0&&cas(A[i])>=u-.99;i--){if(A[i][4]==='game'&&A[i][5]==='end')return'konec';if(A[i][4]==='period'&&A[i][5]==='end')return'ctvrtina';if(A[i][4]==='timeout'&&A[i][5]!=='officials')return'timeout'}
 return''}

const DRUH=d=>/dunk/.test(d)?'smeč':/tipin/.test(d)?'dorážka':/layup|eurostep/.test(d)?'dvojtakt':/hook/.test(d)?'hák':'střela za dva'
const ZTR={badpass:'špatná přihrávka',travel:'kroky',outofbounds:'míč v'+N+'zámezí','24sec':'24'+N+'sekund','8sec':'8'+N+'sekund','5sec':'5'+N+'sekund','3sec':'3'+N+'sekundy',backcourt:'zadní pole',doubledribble:'dvojitý dribling',offensive:'útočný faul'}
const CHY={offensive:'útočný faul',technical:'technická chyba',flagrant:'nesportovní chyba',unsportsmanlike:'nesportovní chyba',coachTechnical:'technická chyba trenéra',benchTechnical:'technická chyba lavičky'}
// slovní průběh od nejnovější akce; související záznamy (koš a asistence, ztráta a zisk, trestné hody, střídání) jsou v jednom řádku
function prubeh(D,n,esc){const R=[],A=D.akce,P={},sk=[0,0],jm=(t,h)=>esc(D.tymy[t-1].h[h]?.[0]||'');let r=null
 for(let i=0;i<n;i++){const e=A[i],[p,s,t,h,a,d,u]=e,kdo=t?jm(t,h):'',b=body(e);if(b)sk[t-1]+=b
  const novy=(co,x={})=>{r={p,s,t,h,a,kdo,co,...x};R.push(r)},k=t+'-'+h,moje=P[k]??={b:0,f:0};moje.b+=b
  // kolikátý doskok, asistence, zisk, ztráta nebo blok hráče to v zápase je
  const pocet=(co='')=>{if(!h)return'';moje[a]=(moje[a]||0)+1;return`${moje[a]}.${N}${co}v${N}zápase`},za=x=>x&&', '+x,vz=x=>x&&` (${x})`
  const blizko=(...druhy)=>{for(let j=R.length-1;j>=Math.max(0,R.length-4);j--){const q=R[j];if(q.p===p&&Math.abs(q.s-s)<=2&&druhy.includes(q.a))return q}return null}
  if(strela(e))novy(a==='3pt'?'trojka':DRUH(d),b?{kos:1,sk:sk.join(':'),b:moje.b}:{co:(a==='3pt'?'trojka':DRUH(d))+' vedle'})
  else if(a==='freethrow'){const q=blizko('freethrow');if(q&&q.t===t&&q.h===h){q.m+=u?1:0;q.z++;q.sk=sk.join(':');q.b=moje.b;q.kos=q.m>0}else novy('',{m:u?1:0,z:1,kos:!!u,sk:sk.join(':'),b:moje.b})}
  else if(a==='assist'){const c=pocet(),q=blizko('2pt','3pt','freethrow');if(q)q.dal=`asistence ${kdo}${vz(c)}`}
  else if(a==='block'){const c=pocet(),q=blizko('2pt','3pt');if(q)q.dal=`blok ${kdo}${vz(c)}`;else novy('blok'+za(c))}
  else if(a==='steal'){const c=pocet(),q=blizko('turnover');if(q)q.dal=`zisk ${kdo}${vz(c)}`;else novy('zisk'+za(c))}
  else if(a==='turnover'){const c=pocet();if(d==='offensive'&&blizko('foul'))continue;novy('ztráta'+(ZTR[d]?`, ${ZTR[d]}`:'')+za(c))}
  else if(a==='rebound'){if(h||t)novy(h?d==='offensive'?'útočný doskok'+za(pocet('doskok'+N)):'doskok'+za(pocet()):'týmový doskok')}
  else if(a==='foul'){const o=!/^(coach|bench)/.test(d);if(o&&h)moje.f++;novy((CHY[d]||'osobní chyba')+(o&&h?`, ${moje.f}.${N}v${N}zápase`:''),{zle:o&&(moje.f>=4||moje.f===3&&p<=2)})}
  else if(a==='substitution'){const q=R.findLast?.(q=>q.a==='substitution'&&q.t===t&&q.p===p&&q.s===s);const w=q||(novy('',{dovn:[],ven:[]}),r);(d==='in'?w.dovn:w.ven).push(kdo);w.kdo=''}
  else if(a==='timeout'){if(d!=='officials')novy('time-out')}
  else if(a==='headcoachchallenge')novy('trenér žádá o'+N+'kontrolu videa')
  else if(a==='period'&&d==='end')novy(`konec ${p>4?`${p-4}.${N}prodloužení`:`${p}.${N}čtvrtiny`}, ${sk.join(':')}`,{predel:1,t:0})}
 for(const q of R){if(q.a==='freethrow')q.co=`trestné hody ${q.m}/${q.z}`;if(q.a==='substitution')q.co=`střídání: ${[q.dovn.length?'na hřiště '+q.dovn.join(', '):'',q.ven.length?'z'+N+'hřiště '+q.ven.join(', '):''].filter(Boolean).join('; ')}`}
 return R.reverse()}
return{timeouty,vRade,poradi,minuty,delka,uplynulo,hh,body,stav,snura,sucho,problem,karty,pauza,prubeh,bodu}})()
if(typeof module!=='undefined')module.exports=DEJE
