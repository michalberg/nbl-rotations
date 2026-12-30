// Přenos se statistikami: vrstva přes přehrávač TVCOM. Přehrávač svou pozici cizí stránce nesdělí, proto se vrstva
// řídí hodinami zápasu: na počítači si je přečte z obrazu (obraz.js), jinak je divák opíše nebo klepne, když padne koš. Skóre, čas a fauly týmů ukazuje už grafika přenosu, tady se neopakují.
{const PRED=typeof ZAPAS==='undefined'?null:ZAPAS,Q=new URLSearchParams(location.search),ID=PRED?PRED.i:/^\d+$/.test(Q.get('z'))?Q.get('z'):'',TV=PRED?PRED.tv||'':/^[0-9a-f-]{36}$/.test(Q.get('tv'))?Q.get('tv'):'',N='\u00a0'
// zápas, který teprve přijde nebo se hraje, má přenos na své stránce
if(!PRED&&NAHLEDY.includes(ID))location.replace(U.zapas(ID)+'#prenos')
let video=false // bez puštěného přenosu není co slaďovat, statistiky jedou bez zpoždění
const ZDROJ=(['127.0.0.1','localhost'].includes(location.hostname)?'/':'https://michalberg.savana-hosting.cz/')+'nbl-zive.php?z='+ID
const ODHAD=40,KARTA=7000,SNIMEK=12000,uloz=(k,v)=>{try{localStorage[k]=v}catch{}},cti=k=>{try{return localStorage[k]}catch{}}
let D=null,hod=[],rozdil=0,zpozdeni=+(cti('zpozdeni')||ODHAD),ladeno=!!cti('zpozdeni'),poz=null,bezi=false,cas0=0,index=0,minule=null,fronta=[],karta=null,panel={hriste:false,tymy:false},podpis='',autom=cti('vrstva')!=='rucne',S=null,ku=null,uz=new Set(),pauzaOd=0,kartaKonec=0
const{delka,uplynulo,hh,body,bodu}=DEJE,ctv=p=>p>4?`${p-4}.${N}prodl.`:`${p}.${N}čtvrtina`
const kolik=(p,s)=>{let n=0;for(const a of D.akce){if(a[0]>p||a[0]===p&&a[1]<s)break;n++}return n}

// co ukazovaly hodiny v daném okamžiku; mezi dvěma záznamy se dopočítá rovnoměrně
function hodinyV(t){let a=null;for(const h of hod){if(h[0]>t){if(!a)return null;return a[1]===h[1]?[a[1],a[2]+(h[2]-a[2])*(t-a[0])/(h[0]-a[0])]:[a[1],a[2]]}a=h}return a&&[a[1],a[2]]}
const ted=()=>Date.now()/1000+rozdil

// milníky: součty hráčů před zápasem připravil web, jména párujeme bez diakritiky, při různém zápisu podle příjmení
let KAR=[];const norm=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[^a-z ]/g,'').trim()
const kariera=(p,t)=>{if(p.kr===undefined){const V=KAR.filter(k=>k.t===t),n=norm(p.cele||''),pr=n.split(' ').at(-1),Q=V.filter(k=>norm(k.jm).split(' ').at(-1)===pr);p.kr=V.find(k=>norm(k.jm)===n)||(Q.length===1?Q[0]:null)}return p.kr}
const milT=S=>S.T.flatMap((T,t)=>Object.values(T).filter(p=>p.hral).flatMap(p=>milnikyHrace(kariera(p,t+1),p).map(m=>({t:t+1,p,m,k:t+p.jm+m.k}))))
// co sledovat: problémy s fauly, double-double, milníky a rekordy, u hráčů na hřišti nejdřív
function hlidane(S){const V=S.T.flatMap((T,t)=>Object.values(T).filter(p=>DEJE.problem(p,minuleC[0])).map(p=>({t:t+1,p,co:p.pf>=5?'vyloučení pro 5'+N+'osobních chyb':`${p.pf}${N}osobní chyby`,stav:p.pf>=5?'':p.pf===4?'hrozí vyloučení':'už v'+N+'1.'+N+'poločase',r:p.pf>=5?3:0})))
 for(const{t,p,m}of milT(S))V.push({t,p,m,co:m.co,stav:m.stav,hot:!m.zbyva,r:m.zbyva?1+Math.min(.9,m.vaha||0):2})
 return V.sort((a,b)=>b.p.on-a.p.on||a.r-b.r)}
const jeDD=v=>/double$/.test(v.m?.k||'')
// milníky jsou pod videem, fauly a double-double vpravo u šňůr
function kresliMil(S){const V=hlidane(S).filter(v=>v.m&&!jeDD(v));$('miln').hidden=!V.length
 $('miln').lastElementChild.innerHTML=`<table class="tab radky miln"><tbody>${V.map(({t,p,co,stav,hot})=>`<tr class="t${t} ${hot?'hotovo':''}"><td class="vlevo"><span class="klic"></span>${esc(p.kr?.jm||p.jm)}</td><td class="vlevo">${co}</td><td class="vlevo">${stav}</td></tr>`).join('')}</tbody></table>`}
// v přestávce se trvající šňůry, fauly a double-double připomenou kartami vlevo dole, jednou za přestávku a bez toho, co karta ukázala v poslední minutě
let prehledV='';const videl=new Map()
function prehled(n,u,klic){if(prehledV===klic)return;prehledV=klic;const R=[],tym=(t,co,cis='')=>R.push({t,jm:krat(t-1),c:'',co,cis}),s=DEJE.snura(D.akce,n,u);if(s)tym(s.t,`šňůra ${s.a}:${s.b}`,`za${N}${hh(s.trva)}`)
 for(const t of[1,2]){const x=DEJE.sucho(D.akce,n,u,t);if(x.bod>=120)tym(t,`${hh(x.bod)} bez bodu`);else if(x.kos>=180)tym(t,`${hh(x.kos)} bez koše ze${N}hry`)}
 for(const{t,p,co,stav}of hlidane(S))R.push({t,jm:p.jm,c:p.c,co,cis:stav})
 const nyni=Date.now(),ceka=new Set(fronta.map(k=>k.t+k.jm));fronta.push(...R.filter(k=>!ceka.has(k.t+k.jm)&&!(nyni-videl.get(k.t+k.jm)<6e4)).slice(0,5).map(k=>({...k,v:2,k:'prehled',cas:nyni})))}
// trestné hody: úspěšnost v sezóně před tímto zápasem
const sezTH=(p,t)=>{const s=p&&kariera(p,t)?.th;return s?.[1]?`${Math.round(s[0]/s[1]*100)}${N}% (${s[0]}/${s[1]})`:''}
// hodiny při trestných hodech stojí, data už ale znají výsledek. Dokud se nerozběhnou nebo hody neproběhnou, ukáže se jen, kdo jde střílet
let stani=['',0]
function pockejNaTH(n,c){const z=Math.ceil(c[1]-.01);let i=n;while(i>0&&D.akce[i-1][0]===c[0]&&D.akce[i-1][1]===z)i--
 const H=[];for(let j=i;j<n;j++)if(D.akce[j][4]==='freethrow')H.push(j);const klic=`${c[0]}-${z}`,novy=klic!==stani[0];if(novy)stani=[klic,Date.now()]
 if(!video||!H.length||Date.now()-stani[1]>1e4+12e3*H.length)return n
 if(autom&&stani[2]!==klic){stani[2]=klic;const kdo=new Set();for(const j of H){const[,,t,h,,d]=D.akce[j],x=D.tymy[t-1]?.h[h],p=S?.T[t-1]?.[h];if(!x||!p||kdo.has(t+'-'+h))continue;kdo.add(t+'-'+h)
  const poc=+(/of(\d)/.exec(d)?.[1]||1),s=sezTH(p,t);fronta.unshift({t,jm:x[0],c:x[1],co:poc>1?`jde na ${poc===2?'dva':'tři'} trestné hody`:'jde na trestný hod',cis:[s&&`v${N}sezóně <b>${s}</b>`,p.fta&&`v${N}zápase ${p.ftm}/${p.fta}`].filter(Boolean).join(' · '),v:0,k:'th',cas:Date.now()})}}
 return H[0]}
// karty v obraze: každý koš, trestné hody, blok a faul od třetího, k tomu šňůry, období bez bodu a milníky. Důležitější jdou dřív, ostatní po chvíli propadnou
function novinky(od,po,u0,u,c){if(!autom)return;const V=DEJE.karty(D,od,po,u0,u,c,krat),drive=new Map(milT(DEJE.stav(D,od,u0)).map(v=>[v.k,v.m]))
 for(const{t,p,m,k}of milT(S)){const d=drive.get(k),dd=/double$/.test(m.k);if(!m.zbyva&&d?.zbyva!==0)V.push({t,jm:p.jm,c:p.c,co:m.co,cis:m.stav==='dosaženo'?'milník':m.stav,v:m.k==='double-double'?2:1,k})
  else if(m.zbyva&&m.zbyva<=2&&!(d&&d.zbyva<=2))V.push({t,jm:p.jm,c:p.c,co:`${dd?'blízko: ':''}${m.co}`,cis:m.stav,v:m.k==='triple-double'?2:3,k:k+'blizko'})}
 for(const k of V)if(k.co==='trestné hody'){const s=sezTH(S.T[k.t-1][k.h],k.t);if(s)k.cis+=` · v${N}sezóně ${s}`}
 // bloky a zisky: součet v sezóně i s tímto zápasem
 for(const k of V){const i=['blok','zisk'].indexOf(k.co),p=i>=0&&S.T[k.t-1][k.h],s=p&&kariera(p,k.t)?.bz;if(s)k.cis+=` · v${N}sezóně celkem ${s[i]+p[i?'stl':'blk']}`}
 const n=Date.now();for(const k of V){const id=`${k.t}${k.jm}${k.co}${k.k.startsWith('kos')?k.cis:''}`;if(uz.has(id))continue;uz.add(id);fronta.push({...k,cas:n})}
 fronta.sort((a,b)=>a.v-b.v||a.cas-b.cas)}
function kresliKartu(){const n=Date.now();if(karta&&n>karta.do){karta=null;kartaKonec=n}
 fronta=fronta.filter(k=>n-k.cas<(k.v<3?45000:20000))
 if(!karta&&fronta.length&&n-kartaKonec>300){karta=fronta.shift();karta.do=n+KARTA;videl.set(karta.t+karta.jm,n)}
 const k=$('karta'),p=karta?karta.co+karta.jm+karta.do:'';if(k.dataset.p===p)return;k.dataset.p=p;k.classList.toggle('je',!!karta);if(karta)k.innerHTML=`<span class="c k${karta.t}">${esc(karta.c)}</span><span><strong>${esc(karta.jm)}</strong> ${karta.co}${karta.cis?`<br>${karta.cis}`:''}</span>`}

// souhrn obou týmů za zvolené období; body podle situace, lavičky a průběhu stejně jako na stránce odehraného zápasu
const SIT={z:'ztr',d:'druhe',r:'proti',v:'vym'}
function souhrn(E){const C=[0,1].map(()=>({pts:0,fgm:0,fga:0,fg2m:0,fg2a:0,fg3m:0,fg3a:0,ftm:0,fta:0,reb:0,oreb:0,ast:0,stl:0,blk:0,tov:0,pf:0,ztr:0,druhe:0,proti:0,vym:0,lav:0,run:0}));let kdo=-1,b=0
 for(const e of E){const[,,t,h,a,d,u]=e;if(!t||!D.tymy[t-1].h[h])continue;const c=C[t-1],v=body(e)
  if(a==='2pt'||a==='3pt'){const k=a==='3pt'?'fg3':'fg2';c.fga++;c[k+'a']++;if(u){c.fgm++;c[k+'m']++}}else if(a==='freethrow'){c.fta++;c.ftm+=u?1:0}
  else if(a==='rebound'){c.reb++;if(d==='offensive')c.oreb++}else{const k={assist:'ast',steal:'stl',block:'blk',turnover:'tov',foul:'pf'}[a];if(k)c[k]++}
  if(v){c.pts+=v;for(const s of e[9]||'')c[SIT[s]]+=v;if(!D.tymy[t-1].h[h]?.[2])c.lav+=v;b=kdo===t?b+v:v;kdo=t;c.run=Math.max(c.run,b)}}
 return C}
let obd='vse',sek=-1
const krat=t=>{const n=D.tymy[t].n;return TYMY[Z?.s||Object.keys(TYMY).sort().at(-1)]?.find(x=>x[1]===n)?.[2]||n}
const posl5=(A,u)=>{if(u<=300)return'';const s=[0,0];for(const e of A)if(uplynulo(e[0],e[1])>u-300)s[e[2]-1]+=body(e);return`Posledních 5${N}minut ${s[0]}:${s[1]}`}
function deje(n,u){const V=[],s=DEJE.snura(D.akce,n,u);if(s)V.push(`<span><i class="klic t${s.t}"></i>${esc(krat(s.t-1))}, šňůra za${N}${hh(s.trva)}</span><b>${s.a}:${s.b}</b>`)
 for(const t of[1,2]){const x=DEJE.sucho(D.akce,n,u,t);if(x.bod>=120)V.push(`<span><i class="klic t${t}"></i>${esc(krat(t-1))} bez bodu</span><b>${hh(x.bod)}</b>`);else if(x.kos>=180)V.push(`<span><i class="klic t${t}"></i>${esc(krat(t-1))} bez koše ze${N}hry</span><b>${hh(x.kos)}</b>`)}
 return V}
// průběh zápasu po čtvrtinách, nejnovější nahoře
let pctv=0,jenKose=false
let cely=false
function kresliPrubeh(n,c){const P=Math.max(1,c[0]),q=pctv&&pctv<=P?pctv:P,VSE=DEJE.prubeh(D,n,esc)
 $('pvol').innerHTML=Array.from({length:P},(_,i)=>`<button data-q="${i+1}" aria-pressed="${i+1===q}">${i>3?'P'+(i-3):'Q'+(i+1)}</button>`).join('')+`<button data-kose aria-pressed="${jenKose}">Jen body</button>`
 $('akce').innerHTML=radky(cely?VSE.filter(r=>r.p===q&&(!jenKose||r.kos||r.predel)):VSE.filter(r=>r.a!=='substitution').slice(0,5))||'<li class="predel">Zatím žádná akce.</li>'}
const radky=R=>R.map(r=>r.predel?`<li class="predel">${r.co}</li>`:`<li class="t${r.t} ${r.kos?'kos':''}"><time>${hh(r.s)}</time><span class="klic"></span><span>${r.kdo?`<b>${r.kdo}</b> `:r.a==='substitution'?'':`<b>${esc(krat(r.t-1))}</b> `}<span class="${r.zle?'zle':''}">${r.co}</span>${r.kos?` <small>${bodu(r.b)}</small>`:''}${r.dal?`<small class="dop">${r.dal}</small>`:''}</span><span class="n">${r.kos?r.sk:''}</span></li>`).join('')
function kresliTymy(n,c){const u=uplynulo(...c),A=D.akce.slice(0,n),P=Math.max(1,c[0]),L=p=>p>4?`P${p-4}`:`Q${p}`
 if(obd[0]==='q'&&+obd.slice(1)>P)obd='vse'
 const sk=[0,0],Q=Array.from({length:Math.max(4,P)},()=>[0,0]);let ved=[0,0],mx=[0,0],zm=0,vede=0,t0=0
 for(const e of A){const t=uplynulo(e[0],e[1]),r=sk[0]-sk[1];if(r)ved[r>0?0:1]+=t-t0;t0=t;const v=body(e);if(!v)continue;sk[e[2]-1]+=v;Q[e[0]-1][e[2]-1]+=v;const q=sk[0]-sk[1];mx[0]=Math.max(mx[0],q);mx[1]=Math.max(mx[1],-q);if(q&&vede&&Math.sign(q)!==vede)zm++;if(q)vede=Math.sign(q)}
 {const r=sk[0]-sk[1];if(r)ved[r>0?0:1]+=Math.max(0,u-t0)}
 $('skore').innerHTML=`${sk[0]}:${sk[1]}<small>${ctv(P)}, ${hh(c[1])}</small>`;$('skore').classList.remove('proti')
 $('ctvrtiny').innerHTML=`<table class="tab"><thead><tr><th></th>${Q.map((_,i)=>`<th>${L(i+1)}</th>`).join('')}<th>Celkem</th></tr></thead><tbody>${[0,1].map(t=>`<tr class="t${t+1}"><td class="vlevo"><span class="klic"></span>${esc(krat(t))}</td>${Q.map((q,i)=>`<td class="n ${i+1<=P&&q[t]>q[1-t]?'v':''}">${i+1<=P?q[t]:''}</td>`).join('')}<td class="n v">${sk[t]}</td></tr>`).join('')}</tbody></table>`
 $('deje').innerHTML=deje(n,u).concat(hlidane(S).filter(v=>!v.m||jeDD(v)).map(({t,p,co,stav,m})=>`<span><i class="klic t${t}"></i>${esc(p.jm)}, ${co}</span>${m&&!m.zbyva?`<small>${stav}</small>`:`<b class="${m?'':'zle'}">${stav}</b>`}`)).map(x=>`<div>${x}</div>`).join('')
 $('posl5').textContent=posl5(A,u)
 $('obdobi').innerHTML=[['vse','Zápas'],['5','Posledních 5'+N+'min'],...Array.from({length:P},(_,i)=>['q'+(i+1),L(i+1)])].map(([k,x])=>`<button data-o="${k}" aria-pressed="${k===obd}">${x}</button>`).join('')
 const E=obd==='vse'?A:obd==='5'?A.filter(e=>uplynulo(e[0],e[1])>=u-300):A.filter(e=>'q'+e[0]===obd),[a,b]=souhrn(E)
 const par=(x,p,q,h,mene)=>`<div class="par"><span class="n ${(mene?p<q:p>q)?'v':''}">${h(a,0)}</span><span>${x}</span><span class="n ${(mene?q<p:q>p)?'v':''}">${h(b,1)}</span></div>${p+q?`<div class="delic"><i class="t1" style="flex:${p}"></i><i class="t2" style="flex:${q}"></i></div>`:'<div class="delic"></div>'}`
 const po=(m,z)=>z?m/z*100:0,st=(x,k)=>par(x,po(a[k+'m'],a[k+'a']),po(b[k+'m'],b[k+'a']),c=>`${c[k+'a']?Math.round(po(c[k+'m'],c[k+'a']))+N+'%':'–'} <small>${c[k+'m']}/${c[k+'a']}</small>`),ci=(x,k,mene,h)=>par(x,a[k],b[k],h||(c=>c[k]),mene),sk3=x=>`<h3>${x}</h3>`
 $('tymstat').innerHTML=(obd==='vse'?'':ci('Body','pts'))+sk3('Střelba')+st('Z'+N+'pole','fg')+st('Dvojky','fg2')+st('Trojky','fg3')+st('Trestné hody','ft')
  +sk3('Míč')+ci('Doskoky','reb',0,c=>`${c.reb} <small>${c.oreb}+${c.reb-c.oreb}</small>`)+ci('Asistence','ast')+ci('Zisky','stl')+ci('Bloky','blk')+ci('Ztráty','tov',1)+ci('Osobní chyby','pf',1)
  +sk3('Odkud jsou body')+ci('Vymezené území','vym')+ci('Ze ztrát soupeře','ztr')+ci('Druhé šance','druhe')+ci('Protiútoky','proti')+ci('Lavička','lav')
  +sk3('Průběh')+(obd==='vse'?par('Největší vedení',mx[0],mx[1],(c,t)=>mx[t])+par('Čas ve vedení',ved[0],ved[1],(c,t)=>hh(ved[t])):'')+ci('Nejdelší šňůra bodů','run')+(obd==='vse'?`<p class="napoveda">Vedení se změnilo ${zm}×.</p>`:'')
}
// vývoj skóre: nad osou vedou domácí, pod osou hosté
function kresliVyvoj(n,c){const box=$('vgraf'),W=box.clientWidth,H=170,Lv=28,B=22,O=8;if(!W)return
 let a=0,b=0;const T=[[0,0]],u=uplynulo(...c),konec=Math.max(2400,uplynulo(Math.max(4,c[0]),0));for(const e of D.akce.slice(0,n)){const v=body(e);if(!v)continue;if(e[2]===1)a+=v;else b+=v;T.push([uplynulo(e[0],e[1]),a-b])}
 const mx=Math.max(6,...T.map(t=>Math.abs(t[1]))),kr=mx>24?10:mx>10?5:3,x=t=>Lv+t/konec*(W-Lv-2),y=d=>O+(H-O-B)/2*(1-d/mx)
 const pl=f=>{let p=`M${x(0)} ${y(0)}`;for(const[t,d]of T)p+=`H${x(t)}V${y(f(d))}`;return p+`H${x(u)}V${y(0)}Z`}
 let o='';for(let v=-Math.floor(mx/kr)*kr;v<=mx;v+=kr)if(v)o+=`<path d="M${Lv} ${y(v)}H${W-2}" stroke="#ece5db"/><text x="${Lv-6}" y="${y(v)+4}" text-anchor="end">${Math.abs(v)}</text>`
 for(let p=1,z=0;z<konec;p++){const d=delka(p);if(z)o+=`<path d="M${x(z)} ${O}V${H-B}" stroke="#a99e91"/>`;o+=`<text x="${x(z+d/2)}" y="${H-5}" text-anchor="middle">${p>4?'P'+(p-4):'Q'+p}</text>`;z+=d}
 box.innerHTML=`<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Vývoj rozdílu skóre, ${esc(krat(0))} ${a}, ${esc(krat(1))} ${b}">${o}<path d="${pl(d=>Math.max(0,d))}" class="t1" fill="var(--c100)"/><path d="${pl(d=>Math.min(0,d))}" class="t2" fill="var(--c100)"/><path d="M${Lv} ${y(0)}H${W-2}" stroke="#17130f"/><path d="M${x(u)} ${O}V${H-B}" stroke="#17130f" stroke-width="1.5"/></svg>`}

const pr=(m,a)=>a?Math.round(m/a*100)+N+'%':'–'
function kresli(S){
 kresliMil(S)
 const five=t=>`<div class="petka k${t}"><header>${esc(D.tymy[t-1].k)}<i>MIN</i><i>PTS</i><i>REB</i><i>AST</i><i>PF</i></header>${Object.entries(S.T[t-1]).filter(([,p])=>p.on).slice(0,5).map(([k,p])=>`<div><span class="c">${esc(p.c)}</span><span class="j">${esc(p.jm)}</span><i data-m="${t}-${k}"></i><b>${p.pts}</b><i>${p.reb}</i><i>${p.ast}</i><i class="${DEJE.problem(p,minuleC[0])?'moc':''}">${p.pf}</i></div>`).join('')}</div>`
 $('hriste').innerHTML=five(1)+five(2)
 const[a,b]=S.C,r=(n,f)=>`<div><b>${f(a)}</b><span>${n}</span><b>${f(b)}</b></div>`
 $('tymy').innerHTML=`<header><span>${esc(D.tymy[0].k)}</span><span></span><span>${esc(D.tymy[1].k)}</span></header>`+r('Z'+N+'pole',c=>pr(c.fgm,c.fga))+r('Trojky',c=>`${c.fg3m}/${c.fg3a}`)+r('Trestné hody',c=>`${c.ftm}/${c.fta}`)+r('Doskoky',c=>c.reb)+r('Útočné doskoky',c=>c.oreb)+r('Asistence',c=>c.ast)+r('Ztráty',c=>c.tov)
 kresliHrace(true)}
// hráči: box score, nebo rotace po minutách ve stejné podobě jako na stránce odehraného zápasu
let pohled=cti('hraci')==='rot'?'rot':'box',hrHtml=''
const SL=['MIN','PTS','REB','AST','STL','BLK','FG','3PT','FT','TO','PF','+/−'],pmz=p=>p.pm>0?'+'+p.pm:p.pm<0?'−'+-p.pm:0
function kresliHrace(vse){if(!vse&&pohled==='box')return
 const u=uplynulo(...minuleC),rot=pohled==='rot',P=Math.max(4,minuleC[0]),CT=Array.from({length:P},(_,i)=>i+1),zac=i=>uplynulo(i,delka(i))/60,L=i=>i>4?`P${i-4}`:`Q${i}`,prob=p=>DEJE.problem(p,minuleC[0])?'zle':''
 const jm=p=>`<td class="vlevo"><i class="tecka" ${p.on?`role="img" aria-label="na${N}hřišti" title="na${N}hřišti"`:''}></i>${esc(p.jm)}</td>`
 const min=(p,k,t)=>`<td class="n min" ${p.hral?`data-m="${t}-${k}">${hh(p.sek)}`:'>–'}</td>`
 const graf=p=>{const M=DEJE.minuty(p,u);return`<td class="g"><div class="rot">${CT.map(q=>`<span style="flex:${delka(q)/60}">${Array.from({length:delka(q)/60},(_,i)=>{const[d,b]=M[zac(q)+i]||[0,0];return d>0||b?`<i class="o${d>.99?100:d>.75?85:d>.5?50:d>.25?35:20}">${b||''}</i>`:'<i></i>'}).join('')}</span>`).join('')}</div></td>`}
 const telo=(p,k,t)=>rot?graf(p)+min(p,k,t)
  :min(p,k,t)+(p.hral?[p.pts,p.reb,p.ast,p.stl,p.blk,`${p.fgm}/${p.fga}`,`${p.fg3m}/${p.fg3a}`,`${p.ftm}/${p.fta}`,p.tov,p.pf,pmz(p)]:Array(11).fill('')).map((v,i)=>`<td class="n ${i?i===9?prob(p):'':'pts'}">${v}</td>`).join('')
 const hl=rot?`<th class="g"><span class="osa">${CT.map(q=>`<span style="flex:${delka(q)/60}">${L(q)}</span>`).join('')}</span></th><th>MIN</th>`:SL.map(x=>`<th>${x}</th>`).join('')
 const html=[1,2].map(t=>{const x=D.tymy[t-1],H=DEJE.poradi(S.T[t-1]),cast=(z,n)=>{const R=H.filter(([,p])=>p.zakl===z);return R.length?`<tbody>${n?`<tr class="skup"><th class="vlevo" colspan="${rot?3:13}">${n}</th></tr>`:''}${R.map(([k,p])=>`<tr class="${p.on?'on':''}">${jm(p)}${telo(p,k,t)}</tr>`).join('')}</tbody>`:''}
  return`<section class="t${t}"><h2><span class="klic"></span>${esc(x.n)}</h2><div class="posun"><table class="tab radky ${rot?'rtab':''}"><thead><tr><th class="vlevo">Hráč</th>${hl}</tr></thead>${cast(true,'')}${cast(false,'Lavička')}</table></div>${x.tr?`<p class="trener"><span>Trenér</span> <b>${esc(x.tr)}</b>${x.as?.length?` <span>${x.as.length>1?'asistenti':'asistent'}</span> ${x.as.map(esc).join(', ')}`:''}</p>`:''}</section>`}).join('')+(rot?`<p class="napoveda">Jedno políčko je minuta, číslo v${N}něm body hráče. Čím světlejší políčko, tím kratší část minuty byl na${N}hřišti.</p>`:'')
 // rotace se mění jen občas, posunutá tabulka na mobilu zůstane, kde byla
 const bez=html.replace(/(data-m="[^"]*">)[^<]*/g,'$1');if(bez===hrHtml)return;hrHtml=bez;const X=[...$('box').querySelectorAll('.posun')].map(p=>p.scrollLeft);$('box').innerHTML=html;$('box').querySelectorAll('.posun').forEach((p,i)=>p.scrollLeft=X[i]||0)}
// čas na hřišti běží po sekundách, přepisuje se jen text, ať tabulka neposkočí
function kresliCasy(){document.querySelectorAll('[data-m]').forEach(e=>{const[t,k]=e.dataset.m.split('-'),p=S.T[t-1][k];if(p)e.textContent=hh(p.sek)})}
let misto={}
function kresliOzap(){const R=[['Hala',misto.hala],['Diváci',D.divaci?D.divaci.toLocaleString('cs-CZ'):''],['Rozhodčí',(D.rozhodci||[]).join(', ')],['Komisař',D.komisar]].filter(r=>r[1]);$('ozap').hidden=!R.length;$('ozap').lastElementChild.innerHTML=R.map(([a,b])=>`<div><dt>${a}</dt><dd>${esc(b)}</dd></div>`).join('')}

// co je právě v obraze: ručně zapnuté panely zůstávají, automatika je přidává, jen když hra stojí
function kresliPanely(n,c,u){const V={...panel},p=autom&&DEJE.pauza(D.akce,n,c),uzky=innerWidth<=700
 if(!p)fronta=fronta.filter(k=>k.k!=='prehled')
 // na mobilu se karta a srovnání týmů do obrazu vedle sebe nevejdou, proto se střídají
 if(!p||uzky&&(karta||fronta.length))pauzaOd=0;else{pauzaOd||=Date.now();const trva=Date.now()-pauzaOd
  if((p==='timeout'||p==='ctvrtina')&&(!uzky||trva>SNIMEK))prehled(n,u,`${c[0]}-${Math.ceil(c[1]-.01)}`)
  const R=(p==='zacatek'?['hriste']:p==='konec'||uzky?['tymy']:['tymy','hriste']).filter(k=>!panel[k]);if(R.length&&!panel.tymy)V[R[Math.floor(trva/SNIMEK)%R.length]]=true}
 for(const k in V)if($(k).hidden===V[k])$(k).hidden=!V[k]}

// zápas, který skončí během sledování, se dohraje v živém režimu
let zazn=false;const zaznam=()=>zazn
// při hvizdu hodiny v obraze stojí, v záznamu je pak divák pustí znovu
let sledovani=null,minuleC=[1,600]
const PISKOT=new Set(['foul','timeout','jumpball','period'])
// v datech bývá akce zapsaná až o dvě vteřiny dřív, než je vidět v záznamu, proto se vše ukáže později. Měří se skutečný čas, hodiny totiž při hvizdu stojí.
// Po skoku na jiné místo se nečeká. Živě drží odstup zpoždění obrazu
const POZDEJI=2500;let stopa=[]
function pozdrz(c){if(!zaznam()||!video)return c;const n=Date.now(),l=stopa.at(-1);if(minule==null||!l||Math.abs(uplynulo(...c)-uplynulo(...l[1]))>5)stopa=[]
 stopa.push([n,c]);while(stopa.length>1&&stopa[1][0]<=n-POZDEJI)stopa.shift();return stopa[0][1]}
function tik(){if(!D)return
 let c;if(zaznam()){const n=Date.now();if(bezi&&poz&&sledovani)poz=[poz[0],Math.max(0,poz[1]-(n-cas0)/1000)];else if(bezi&&poz){const nove=Math.max(0,poz[1]-(n-cas0)/1000),st=D.akce.slice(index).find(e=>e[0]===poz[0]&&e[1]<poz[1]&&PISKOT.has(e[4]));if(st&&nove<=st[1]){poz=[poz[0],st[1]];pust(false)}else poz=[poz[0],nove]}cas0=n;c=poz}
 else c=hodinyV(ted()-(video?zpozdeni:0))||(hod[0]&&[hod[0][1],hod[0][2]])
 if(!c)return
 const cv=c;c=pozdrz(c)
 const n=pockejNaTH(kolik(c[0],Math.ceil(c[1]-.01)),c),u=uplynulo(...c);const f=Math.floor(u);minuleC=c;if(n!==index||f!==sek||!S)S=DEJE.stav(D,n,u)
 // po skoku v záznamu nebo po sladění na jiné místo se karty zahodí, drobné posuny je nechají být
 if(!ku||u<ku[1]-5||u-ku[1]>=25){fronta=[];karta=null;uz.clear();videl.clear();prehledV='';ku=[n,u]}else if(n>ku[0]||f>Math.floor(ku[1])){novinky(ku[0],Math.max(n,ku[0]),ku[1],Math.max(u,ku[1]),c);ku=[Math.max(n,ku[0]),Math.max(u,ku[1])]}
 index=n;minule=u;$('cas').textContent=`${ctv(cv[0])}, ${hh(cv[1])}`
 const p=`${n}/${D.akce.length}`;if(p!==podpis){podpis=p;S=DEJE.stav(D,n,u);kresli(S);kresliPrubeh(n,c);sek=-1}
 if(f!==sek){sek=f;kresliTymy(n,c);kresliVyvoj(n,c);kresliHrace();kresliCasy()}$('skore').lastElementChild.textContent=$('cas').textContent;kresliPanely(n,c,u);kresliKartu()}
function pust(b){bezi=b;cas0=Date.now();$('beh').textContent=b?'Zastavit hodiny':'Spustit hodiny';$('beh').setAttribute('aria-pressed',b)}

function nastav(e){e.preventDefault();const p=+$('ctv').value,m=/^\s*(\d{1,2})[:.,](\d{2})\s*$/.exec($('hodiny').value),s=m?+m[1]*60+ +m[2]:NaN,z=x=>$('zprava').textContent=x
 if(!(s<=delka(p)))return z(`Čas zapiš jako na${N}grafice v${N}obraze, například 7:34.`)
 if(zaznam()){poz=[p,s];minule=null;pust(true);return z(`Hodiny běží od ${hh(s)}. Při hvizdu se samy zastaví, až se v${N}obraze rozběhnou, spusť je znovu.`)}
 const v=slad(p,s);z(v===true?`Obraz je ${Math.round(zpozdeni)}${N}s za daty, vrstva se podle něj zpozdila.`:v)}
// okamžik, kdy data ukazovala stejný čas: co uplynulo od té doby, je zpoždění obrazu
function okamzik(p,s){const c=uplynulo(p,s);let t=null;for(let i=0;i<hod.length&&t==null;i++){const h=hod[i],u=uplynulo(h[1],h[2]);if(u>=c){const g=hod[i-1];if(!g){if(u===c)t=h[0];break}const v=uplynulo(g[1],g[2]);t=u>v?g[0]+(h[0]-g[0])*(c-v)/(u-v):h[0]}}
 return t}
function slad(p,s,kdy=ted()){const t=okamzik(p,s);if(t==null)return(hod.length&&uplynulo(...hod.at(-1).slice(1))<uplynulo(p,s)?`Data zatím k${N}tomuto času nedošla, zkus to za chvíli.`:'Tak daleko zpátky data nesahají.')
 // sekunda rezervy: koš se nesmí ve vrstvě objevit dřív než v obraze
 zpoz(kdy-t+1);return true}

// koš podle klepnutí: vezme nejbližší koš v datech, šipkami se přejde na sousední, okamžik klepnutí zůstává
let kos=null
function ukazKos(){const{K,k,kdy}=kos,n=K[k],e=D.akce[n];stani=[`${e[0]}-${e[1]}`,0,`${e[0]}-${e[1]}`];let a=0,b=0;for(const x of D.akce.slice(0,n+1)){if(x[2]===1)a+=body(x);else b+=body(x)}
 if(zaznam()){poz=[e[0],Math.max(0,e[1]-(Date.now()/1000-kdy))];minule=null;pust(true)}else{const v=slad(e[0],e[1],kdy+rozdil);if(v!==true){$('zprava').textContent=v;return}}
 const h=D.tymy[e[2]-1].h[e[3]];$('kos').hidden=false;$('kosco').innerHTML=`Sladěno na stav <b>${a}:${b}</b>, ${esc(h?.[0]||krat(e[2]-1))}, ${e[4]==='3pt'?'trojka':e[4]==='freethrow'?'trestný hod':'dvojka'}`;$('zprava').textContent='Když v\u00a0obraze svítí jiné skóre, přejdi šipkou na správný koš.';tik()}
function padlKos(){if(!D)return;const kdy=Date.now()/1000,K=D.akce.map((e,i)=>body(e)?i:-1).filter(i=>i>=0);if(!K.length)return
 const c=zaznam()?poz:hodinyV(ted()-zpozdeni),u=c?uplynulo(...c):0;let k=0;K.forEach((i,j)=>{if(Math.abs(uplynulo(D.akce[i][0],D.akce[i][1])-u)<Math.abs(uplynulo(D.akce[K[k]][0],D.akce[K[k]][1])-u))k=j});kos={K,k,kdy};ukazKos()}

// čtení hodin z obrazu: prohlížeč nasnímá tuto kartu, výřez s přehrávačem se čte jen v počítači diváka
const UMI='CropTarget'in window&&!!navigator.mediaDevices?.getDisplayMedia
const stavCteni=x=>$('zprava').textContent=x
async function sleduj(){if(sledovani)return konecCteni()
 let S;try{S=await navigator.mediaDevices.getDisplayMedia({video:{displaySurface:'browser',width:{ideal:3840},height:{ideal:2160},frameRate:{ideal:10},cursor:'never'},audio:false,preferCurrentTab:true})}catch{return stavCteni('Bez sdílení karty hodiny přečíst nejde. Čas můžeš opsat nebo klepnout, když padne koš.')}
 const st=S.getVideoTracks()[0];try{await st.cropTo(await CropTarget.fromElement($('video').firstElementChild))}catch{st.stop();return stavCteni('Ke čtení je potřeba sdílet tuto kartu, ne okno ani celou obrazovku.')}
 const w=document.createElement('video');w.muted=true;w.srcObject=S;await w.play();sledovani={S,w,min:null,zmena:0,videt:0,odhady:[]};st.onended=konecCteni
 $('cist').textContent='Přestat číst';$('cist').setAttribute('aria-pressed',true);$('ladit').classList.add('cte');stavCteni('Hledám hodiny v\u00a0obraze.');sledovani.casovac=setInterval(precti,250)}
function konecCteni(){if(!sledovani)return;clearInterval(sledovani.casovac);sledovani.S.getTracks().forEach(t=>t.stop());sledovani=null;$('cist').textContent='Číst čas z\u00a0obrazu';$('cist').setAttribute('aria-pressed',false);$('ladit').classList.remove('cte');stavCteni('Čtení skončilo, statistiky jedou dál podle posledního času.')}
// čtvrtinu grafika v prodloužení neukazuje číslem, pak ji určí skóre; přečtené skóre musí sedět s daty kolem toho času
function sediSkore(p,s,a,b){let x=0,y=0;const c=uplynulo(p,s);let ok=!a&&!b&&c<60;for(const e of D.akce){const u=uplynulo(e[0],e[1]);if(u>c+20)break;if(e[2]===1)x+=body(e);else if(e[2]===2)y+=body(e);if(x===a&&y===b)ok=true;else if(u<c-20)ok=false}return ok}
function precti(){const s=sledovani,w=s.w,W=w.videoWidth,H=w.videoHeight,n=Date.now();if(!D||!W)return
 // přehrávač nemusí mít poměr 16:9, obraz je pak uprostřed
 const sw=Math.min(W,H*16/9),sh=sw*9/16,c=s.c??=document.createElement('canvas');c.width=sw;c.height=sh;c.getContext('2d',{willReadFrequently:true}).drawImage(w,(W-sw)/2,(H-sh)/2,sw,sh,0,0,sw,sh)
 const r=OBRAZ.precti(c,sw,sh,s.druh);if(!r){if(n-s.videt>3000){s.druh=null;s.min=null;if(zaznam()&&bezi)pust(false);stavCteni(s.videt?'Grafika teď v\u00a0obraze není, čekám na ni.':sw<840?'Hodiny zatím nevidím. Zvětši okno, obraz je na čtení malý.':'Hledám hodiny v\u00a0obraze.')}return}
 const maS=r.s1!=null&&r.s2!=null,P=r.ctv?[r.ctv]:[...new Set(D.akce.map(e=>e[0]))].reverse(),p=maS?P.find(p=>r.z<=delka(p)&&sediSkore(p,r.z,r.s1,r.s2)):s.p===r.ctv||!r.ctv?s.p:null
 // skóre v datech ještě není nebo se právě přepisuje: stačí čtvrtina z předchozího čtení, nová až po šesti shodných
 s.bez=p!=null||s.pct!==r.ctv?0:(s.bez||0)+1;s.pct=r.ctv;const q=p??(r.ctv&&(r.ctv===s.p||s.bez>=5)&&r.z<=600?r.ctv:null);if(q==null)return
 s.druh=r.druh;const m=s.min;s.min=[q,r.z,n];s.videt=n
 // jedno čtení nestačí, druhé musí navazovat
 if(!m||m[0]!==q||m[1]<r.z||m[1]-r.z>(n-m[2])/1000+1.5)return
 s.p=q;if(m[1]!==r.z)s.zmena=n
 stavCteni('Čas se čte z\u00a0obrazu, statistiky se slaďují samy.')
 if(zaznam()){const jede=n-s.zmena<1600;if(!poz||poz[0]!==q||!jede||Math.abs(poz[1]-r.z)>1.2||m[1]!==r.z){poz=[q,r.z];cas0=n}if(bezi!==jede)pust(jede);return}
 // živě drží vrstvu zpoždění, aby jela i bez grafiky; mění se až podle víc čtení
 if(m[1]===r.z)return;const t=okamzik(q,r.z);if(t==null)return;s.odhady.push(ted()-t+1);if(s.odhady.length>7)s.odhady.shift();const o=[...s.odhady].sort((a,b)=>a-b)[s.odhady.length>>1];if(s.odhady.length>2&&Math.abs(o-zpozdeni)>1.2)zpoz(o)}
function zpoz(v){zpozdeni=Math.max(0,v);ladeno=true;uloz('zpozdeni',zpozdeni.toFixed(1));minule=null}

let zacal=false,volil=false
async function nacti(){let d
 // dokud je do zápasu daleko, nemá smysl se ptát
 if(PRED&&!D){const za=new Date(`${PRED.d}T${PRED.h}`)-Date.now()-20*6e4;if(za>0){$('stavd').textContent=video?'Statistiky se objeví, až zápas začne.':'';return setTimeout(nacti,Math.min(za,6e5))}}
 try{const r=await fetch(ZDROJ);d=await r.json();if(!r.ok)throw Error(d.chyba)}catch(e){$('stavd').textContent=D?'Spojení s\u00a0daty vypadlo, zkouším znovu.':e.message==='Zápas zatím nemá data'?'Statistiky se objeví, až zápas začne.':'Statistiky teď nejdou načíst.';return setTimeout(nacti,D?5000:20000)}
 const prvni=!D;D=d;rozdil=d.cas-Date.now()/1000;const zn=hod.at(-1)?.[0]||0;hod.push(...d.hodiny.filter(h=>h[0]>zn));podpis='';kresliOzap()
 if(prvni){document.body.classList.add('data');$('stranou').hidden=$('vyvoj').hidden=false;if(!PRED){$('t1').textContent=d.tymy[0].n;$('t2').textContent=d.tymy[1].n}if(!PRED)document.title=`${d.tymy[0].n} – ${d.tymy[1].n}, přenos se statistikami`;document.body.classList.toggle('zaznam',d.konec)
  zazn=d.konec;if(zazn){const p=Math.max(...d.akce.map(a=>a[0]));poz=video?[1,600]:[p,0];pust(false)}const m=Math.max(4,...d.akce.map(a=>a[0]));$('ctv').innerHTML=Array.from({length:Math.max(m,d.konec?m:6)},(_,i)=>`<option value="${i+1}">${i<4?i+1+'.\u00a0čtvrtina':i-3+'.\u00a0prodloužení'}</option>`).join('')}
 if(d.akce.length&&!zacal){zacal=true;if(!volil&&scrollY<innerHeight/2)cast('tymy')}
 $('stavd').textContent='';tik();if(!d.konec)setTimeout(nacti,5000)}

$('obdobi').onclick=e=>{if(e.target.dataset.o){obd=e.target.dataset.o;sek=-1;tik()}}
$('pvol').onclick=e=>{const b=e.target.dataset;if(b.q)pctv=+b.q===minuleC[0]?0:+b.q;else if('kose'in b)jenKose=!jenKose;else return;$('akce').scrollTop=0;podpis='';tik()}
$('vic').onclick=()=>{cely=!cely;$('vic').textContent=cely?'Sbalit':'Zobrazit celý';$('vic').setAttribute('aria-expanded',cely);$('pvol').hidden=!cely;$('akce').classList.toggle('cely',cely);$('akce').scrollTop=0;podpis='';tik()}
// záložky pod videem; na širší obrazovce jsou statistiky týmů vedle, proto tam záložka Týmy není a vybraná je tabulka hráčů
const siroko=matchMedia('(min-width:701px)'),main=document.querySelector('main')
const ukazZal=()=>$('casti').querySelectorAll('button').forEach(b=>{const k=main.dataset.cast==='tymy'&&siroko.matches?'hraci':main.dataset.cast;b.setAttribute('aria-selected',b.dataset.cast===k&&(!b.dataset.po||b.dataset.po===pohled))})
const cast=k=>{main.dataset.cast=k;ukazZal();sek=-1;tik()}
siroko.onchange=ukazZal;ukazZal()
$('casti').onclick=e=>{const b=e.target.closest('button');if(!b)return;volil=true;if(b.dataset.po){pohled=b.dataset.po;uloz('hraci',pohled);if(S)kresliHrace(true)}cast(b.dataset.cast)}
addEventListener('resize',()=>sek=-1)
const scena=$('scena'),Z=ROZPIS.find(z=>z.i===ID);if(Z&&!PRED){$('t1').textContent=Z.a;$('t2').textContent=Z.b}
// na stránce zápasu se přehrávač načte až po klepnutí, do té doby se s tvcom.cz nic nevyměňuje
function pustVideo(){video=true;document.body.classList.add('video');if(TV)$('video').innerHTML=`<iframe src="https://embed.tvcom.cz/${TV}/" title="Přenos na TVCOM" allow="autoplay; encrypted-media; picture-in-picture"></iframe>`
 if(D){if(zaznam())poz=[1,600];sek=-1;podpis='';tik()}}
if(!PRED||TV&&location.hash==='#prenos')pustVideo();else if(TV){$('tv').innerHTML='<button class="tvb"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 4.5v15l13-7.5z"/></svg>Přenos na TVCOM</button>';$('tv').firstChild.onclick=pustVideo}
$('ladit').onsubmit=nastav;$('beh').onclick=()=>pust(!bezi);$('padl').onclick=padlKos;{const jde=UMI&&!!TV,NAP='Aby statistiky seděly s\u00a0obrazem, klepni ve chvíli, kdy padne koš, nebo opiš čas z\u00a0grafiky.';$('cist').hidden=$('rucne').hidden=!jde;$('cist').onclick=sleduj;$('ladit').classList.toggle('autom',jde)
 $('zprava').textContent=jde?'Prohlížeč se zeptá na sdílení této karty a\u00a0statistiky se pak slaďují samy podle hodin v\u00a0obraze. Obraz zůstává v\u00a0tvém počítači.':NAP
 $('rucne').onclick=()=>{const r=$('ladit').classList.toggle('autom');$('rucne').setAttribute('aria-expanded',!r);if(!r)stavCteni(NAP)}}document.querySelectorAll('[data-kos]').forEach(b=>b.onclick=()=>{const k=kos.k+ +b.dataset.kos;if(k>=0&&k<kos.K.length){kos.k=k;ukazKos()}})
document.querySelectorAll('[data-pos]').forEach(b=>b.onclick=()=>{const v=+b.dataset.pos;if(zaznam()){if(poz)poz=[poz[0],Math.min(delka(poz[0]),Math.max(0,poz[1]-v))];minule=null;tik()}else{zpoz(zpozdeni-v);$('zprava').textContent=`Zpoždění ${Math.round(zpozdeni)}${N}s.`}})
// Automaticky a ruční panely
const ukaz=()=>{document.querySelectorAll('[data-panel]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.panel==='autom'?autom:panel[b.dataset.panel]));if(D)tik()}
document.querySelectorAll('[data-panel]').forEach(b=>b.onclick=()=>{const k=b.dataset.panel;if(k==='autom'){autom=!autom;uloz('vrstva',autom?'auto':'rucne');if(autom)for(const x in panel)panel[x]=false;else{fronta=[];karta=null}}
 else{panel[k]=!panel[k];}
 ukaz()});ukaz();for(const k in panel)$(k).hidden=true
// vlastní celá obrazovka: tlačítko v přehrávači by zvětšilo jen video bez vrstvy; iPhone ji pro stránku neumí, tam se scéna roztáhne přes okno
$('zpet').onclick=$('cela').onclick=()=>{if(document.fullscreenElement)document.exitFullscreen();else if(scena.requestFullscreen)scena.requestFullscreen().catch(()=>scena.classList.toggle('pres'));else scena.classList.toggle('pres')}
const milNahled=window.milniky;window.milniky=(d,m)=>{milNahled?.(d);KAR=d;misto=m||{};podpis='';if(D)kresliOzap()};if(ID){if(!PRED){const m=document.createElement('script');m.src=`${U.data}milniky/${ID}.js`;document.head.append(m)}nacti()}else $('stavd').textContent='Vyber zápas na úvodní stránce.';setInterval(tik,250)}
