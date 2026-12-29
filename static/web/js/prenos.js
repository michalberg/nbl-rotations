// Přenos se statistikami: vrstva přes přehrávač TVCOM. Přehrávač svou pozici cizí stránce nesdělí, proto se vrstva
// řídí hodinami zápasu, které divák opíše z obrazu. Skóre, čas a fauly týmů ukazuje už grafika přenosu, tady se neopakují.
{const Q=new URLSearchParams(location.search),ID=/^\d+$/.test(Q.get('z'))?Q.get('z'):'',TV=/^[0-9a-f-]{36}$/.test(Q.get('tv'))?Q.get('tv'):'',N='\u00a0'
const ZDROJ=(['127.0.0.1','localhost'].includes(location.hostname)?'/':'https://michalberg.savana-hosting.cz/')+'nbl-zive.php?z='+ID
const ODHAD=40,KARTA=7000,uloz=(k,v)=>{try{localStorage[k]=v}catch{}},cti=k=>{try{return localStorage[k]}catch{}}
let D=null,hod=[],rozdil=0,zpozdeni=+(cti('zpozdeni')||ODHAD),ladeno=!!cti('zpozdeni'),poz=null,bezi=false,cas0=0,index=0,minule=null,fronta=[],karta=null,panel={hriste:true,tymy:false},podpis=''
const delka=p=>p>4?300:600,uplynulo=(p,s)=>(p<=4?(p-1)*600:2400+(p-5)*300)+delka(p)-s,ctv=p=>p>4?`${p-4}.${N}prodl.`:`${p}.${N}čtvrtina`
const hh=s=>`${Math.floor(s/60)}:${String(Math.floor(s%60)).padStart(2,'0')}`

// stav zápasu po prvních n akcích
function stav(n){const T=D.tymy.map(t=>Object.fromEntries(Object.entries(t.h).map(([k,[jm,c,z]])=>[k,{jm,c,on:!!z,pts:0,fgm:0,fga:0,fg3m:0,fg3a:0,ftm:0,fta:0,reb:0,oreb:0,ast:0,stl:0,blk:0,tov:0,pf:0}]))),C=[0,1].map(()=>({fgm:0,fga:0,fg3m:0,fg3a:0,ftm:0,fta:0,reb:0,oreb:0,ast:0,tov:0}))
 for(const[,,t,h,a,d,u]of D.akce.slice(0,n)){if(!t)continue;const p=T[t-1][h]||{},pr=(k,v=1)=>{p[k]=(p[k]||0)+v;if(k in C[t-1])C[t-1][k]+=v}
  if(a==='2pt'||a==='3pt'){pr('fga');if(a==='3pt')pr('fg3a');if(u){pr('fgm');if(a==='3pt')pr('fg3m');pr('pts',+a[0])}}
  else if(a==='freethrow'){pr('fta');if(u){pr('ftm');pr('pts')}}
  else if(a==='rebound'){pr('reb');if(d==='offensive')pr('oreb')}
  else if(a==='foul')pr('pf');else if(a==='substitution')p.on=d==='in'
  else{const k={assist:'ast',steal:'stl',block:'blk',turnover:'tov'}[a];if(k)pr(k)}}
 return{T,C}}
const kolik=(p,s)=>{let n=0;for(const a of D.akce){if(a[0]>p||a[0]===p&&a[1]<s)break;n++}return n}

// co ukazovaly hodiny v daném okamžiku; mezi dvěma záznamy se dopočítá rovnoměrně
function hodinyV(t){let a=null;for(const h of hod){if(h[0]>t){if(!a)return null;return a[1]===h[1]?[a[1],a[2]+(h[2]-a[2])*(t-a[0])/(h[0]-a[0])]:[a[1],a[2]]}a=h}return a&&[a[1],a[2]]}
const ted=()=>Date.now()/1000+rozdil

// karta s poslední akcí
function novinky(od,po){const S=stav(po);for(let i=od;i<po;i++){const[p,s,t,h,a,d,u]=D.akce[i],x=S.T[t-1]?.[h];if(!x)continue;let co='',cis=''
  if((a==='2pt'||a==='3pt')&&u){const as=D.akce.slice(i+1,i+4).find(e=>e[4]==='assist'&&e[2]===t&&e[1]===s);co=(a==='3pt'?'trojka':/dunk/.test(d)?'smeč':'koš')+(as?`, asistence ${S.T[t-1][as[3]]?.jm||''}`:'');cis=`<b>${x.pts}</b> b. · ${a==='3pt'?`${x.fg3m}/${x.fg3a} za tři`:`${x.fgm}/${x.fga} z${N}pole`}`}
  else if(a==='freethrow'&&/^(\d)of\1$/.test(d)){co='trestné hody';cis=`<b>${x.pts}</b> b. · ${x.ftm}/${x.fta} TH`}
  else if(a==='block'){co='blok';cis=`<b>${x.blk}</b> ${x.blk>1?'bloky':'blok'} v${N}zápase`.replace(/(<b>[5-9]<\/b>) bloky/,'$1 bloků')}
  else if(a==='foul'&&x.pf>=3){co=`${x.pf}.${N}osobní chyba`;cis=`<b>${x.pts}</b> b.`}
  if(co)fronta.push({t,x,co,cis,do:0})
  // šňůra bodů
  if((a==='2pt'||a==='3pt'||a==='freethrow')&&u){let b=0,j=i;for(;j>=0;j--){const e=D.akce[j];if(!['2pt','3pt','freethrow'].includes(e[4])||!e[6])continue;if(e[2]!==t)break;b+=e[4]==='freethrow'?1:+e[4][0]}
   if(b>=8&&!/^(\d)of(?!\1)/.test(d))fronta.push({t,x:{jm:D.tymy[t-1].n,c:''},co:`šňůra ${b}:0`,cis:'',do:0})}}
 fronta=fronta.slice(-3)}
function kresliKartu(){const n=Date.now();if(karta&&n>karta.do)karta=null;if(!karta&&fronta.length){karta=fronta.shift();karta.do=n+(fronta.length?KARTA/2:KARTA)}
 const k=$('karta'),p=karta?karta.co+karta.x.jm+karta.do:'';if(k.dataset.p===p)return;k.dataset.p=p;k.classList.toggle('je',!!karta);if(karta)k.innerHTML=`<span class="c k${karta.t}">${esc(karta.x.c)}</span><span><strong>${esc(karta.x.jm)}</strong> ${esc(karta.co)}<br>${karta.cis}</span>`}

const pr=(m,a)=>a?Math.round(m/a*100)+N+'%':'–'
function kresli(S){
 const five=t=>`<div class="petka k${t}"><header>${esc(D.tymy[t-1].k)}<i>PTS</i><i>REB</i><i>AST</i><i>PF</i></header>${Object.values(S.T[t-1]).filter(p=>p.on).slice(0,5).map(p=>`<div><span class="c">${esc(p.c)}</span><span class="j">${esc(p.jm)}</span><b>${p.pts}</b><i>${p.reb}</i><i>${p.ast}</i><i class="${p.pf>3?'moc':''}">${p.pf}</i></div>`).join('')}</div>`
 $('hriste').innerHTML=five(1)+five(2)
 const[a,b]=S.C,r=(n,f)=>`<div><b>${f(a)}</b><span>${n}</span><b>${f(b)}</b></div>`
 $('tymy').innerHTML=`<header><span>${esc(D.tymy[0].k)}</span><span></span><span>${esc(D.tymy[1].k)}</span></header>`+r('Z'+N+'pole',c=>pr(c.fgm,c.fga))+r('Trojky',c=>`${c.fg3m}/${c.fg3a}`)+r('Trestné hody',c=>`${c.ftm}/${c.fta}`)+r('Doskoky',c=>c.reb)+r('Útočné doskoky',c=>c.oreb)+r('Asistence',c=>c.ast)+r('Ztráty',c=>c.tov)
 $('box').innerHTML=[1,2].map(t=>`<section class="t${t}"><h2><span class="klic"></span>${esc(D.tymy[t-1].n)}</h2><div class="posun"><table class="tab radky"><thead><tr><th class="vlevo">Hráč</th>${['PTS','REB','AST','STL','BLK','FG','3PT','FT','TO','PF'].map(x=>`<th>${x}</th>`).join('')}</tr></thead><tbody>${Object.values(S.T[t-1]).sort((p,q)=>q.on-p.on||q.pts-p.pts).map(p=>`<tr class="${p.on?'on':''}"><td class="vlevo">${esc(p.jm)}</td>${[p.pts,p.reb,p.ast,p.stl,p.blk,`${p.fgm}/${p.fga}`,`${p.fg3m}/${p.fg3a}`,`${p.ftm}/${p.fta}`,p.tov,p.pf].map(v=>`<td class="n">${v}</td>`).join('')}</tr>`).join('')}</tbody></table></div></section>`).join('')}

// zápas, který skončí během sledování, se dohraje v živém režimu
let zazn=false;const zaznam=()=>zazn
// při hvizdu hodiny v obraze stojí, v záznamu je pak divák pustí znovu
const PISKOT=new Set(['foul','timeout','jumpball','period'])
function tik(){if(!D)return
 let c;if(zaznam()){const n=Date.now();if(bezi&&poz){const nove=Math.max(0,poz[1]-(n-cas0)/1000),st=D.akce.slice(index).find(e=>e[0]===poz[0]&&e[1]<poz[1]&&PISKOT.has(e[4]));if(st&&nove<=st[1]){poz=[poz[0],st[1]];pust(false)}else poz=[poz[0],nove]}cas0=n;c=poz}
 else c=hodinyV(ted()-zpozdeni)||(hod[0]&&[hod[0][1],hod[0][2]])
 if(!c)return
 const n=kolik(c[0],Math.ceil(c[1]-.01)),u=uplynulo(...c);if(minule!=null&&n>index&&u>=minule&&u-minule<25)novinky(index,n);else if(minule!=null&&(u<minule-1||u-minule>=25)){fronta=[];karta=null}
 index=n;minule=u;$('cas').textContent=`${ctv(c[0])}, ${hh(c[1])}`
 const p=`${n}/${D.akce.length}`;if(p!==podpis){podpis=p;kresli(stav(n))}kresliKartu()}
function pust(b){bezi=b;cas0=Date.now();$('beh').textContent=b?'Zastavit hodiny':'Spustit hodiny';$('beh').setAttribute('aria-pressed',b)}

function nastav(e){e.preventDefault();const p=+$('ctv').value,m=/^\s*(\d{1,2})[:.,](\d{2})\s*$/.exec($('hodiny').value),s=m?+m[1]*60+ +m[2]:NaN,z=x=>$('zprava').textContent=x
 if(!(s<=delka(p)))return z(`Čas zapiš jako na${N}grafice v${N}obraze, například 7:34.`)
 if(zaznam()){poz=[p,s];minule=null;pust(true);return z(`Hodiny běží od ${hh(s)}. Při hvizdu se samy zastaví, až se v${N}obraze rozběhnou, spusť je znovu.`)}
 // okamžik, kdy data ukazovala stejný čas: co uplynulo od té doby, je zpoždění obrazu
 const c=uplynulo(p,s);let t=null;for(let i=0;i<hod.length&&t==null;i++){const h=hod[i],u=uplynulo(h[1],h[2]);if(u>=c){const g=hod[i-1];if(!g){if(u===c)t=h[0];break}const v=uplynulo(g[1],g[2]);t=u>v?g[0]+(h[0]-g[0])*(c-v)/(u-v):h[0]}}
 if(t==null)return z(hod.length&&uplynulo(...hod.at(-1).slice(1))<c?`Data zatím k${N}tomuto času nedošla, zkus to za chvíli.`:'Tak daleko zpátky data nesahají.')
 // sekunda rezervy: koš se nesmí ve vrstvě objevit dřív než v obraze
 zpoz(ted()-t+1);z(`Obraz je ${Math.round(zpozdeni)}${N}s za daty, vrstva se podle něj zpozdila.`)}
function zpoz(v){zpozdeni=Math.max(0,v);ladeno=true;uloz('zpozdeni',zpozdeni.toFixed(1));minule=null}

async function nacti(){let d;try{const r=await fetch(ZDROJ);d=await r.json();if(!r.ok)throw Error(d.chyba)}catch(e){$('stavd').textContent=D?'Spojení s\u00a0daty vypadlo, zkouším znovu.':e.message==='Zápas zatím nemá data'?'Statistiky se objeví, až zápas začne.':'Statistiky teď nejdou načíst.';return setTimeout(nacti,D?5000:20000)}
 const prvni=!D;D=d;rozdil=d.cas-Date.now()/1000;const zn=hod.at(-1)?.[0]||0;hod.push(...d.hodiny.filter(h=>h[0]>zn));podpis=''
 if(prvni){document.body.classList.add('data');$('t1').textContent=d.tymy[0].n;$('t2').textContent=d.tymy[1].n;document.title=`${d.tymy[0].n} – ${d.tymy[1].n}, přenos se statistikami`;document.body.classList.toggle('zaznam',d.konec)
  zazn=d.konec;if(zazn){poz=[1,600];pust(false)}const m=Math.max(4,...d.akce.map(a=>a[0]));$('ctv').innerHTML=Array.from({length:Math.max(m,d.konec?m:6)},(_,i)=>`<option value="${i+1}">${i<4?i+1+'.\u00a0čtvrtina':i-3+'.\u00a0prodloužení'}</option>`).join('')}
 $('stavd').textContent='';tik();if(!d.konec)setTimeout(nacti,5000)}

const scena=$('scena'),Z=ROZPIS.find(z=>z.i===ID);if(Z){$('t1').textContent=Z.a;$('t2').textContent=Z.b}
if(TV)$('video').innerHTML=`<iframe src="https://embed.tvcom.cz/${TV}/" title="Přenos na TVCOM" allow="autoplay; encrypted-media; picture-in-picture"></iframe>`
$('ladit').onsubmit=nastav;$('beh').onclick=()=>pust(!bezi)
document.querySelectorAll('[data-pos]').forEach(b=>b.onclick=()=>{const v=+b.dataset.pos;if(zaznam()){if(poz)poz=[poz[0],Math.min(delka(poz[0]),Math.max(0,poz[1]-v))];minule=null;tik()}else{zpoz(zpozdeni-v);$('zprava').textContent=`Zpoždění ${Math.round(zpozdeni)}${N}s.`}})
const prepni=k=>{panel[k]=!panel[k];ukaz()},ukaz=()=>{for(const k in panel){$(k).hidden=!panel[k];document.querySelectorAll(`[data-panel=${k}]`).forEach(b=>b.setAttribute('aria-pressed',panel[k]))}}
document.querySelectorAll('[data-panel]').forEach(b=>b.onclick=()=>prepni(b.dataset.panel));ukaz()
// vlastní celá obrazovka: tlačítko v přehrávači by zvětšilo jen video bez vrstvy; iPhone ji pro stránku neumí, tam se scéna roztáhne přes okno
$('cela').onclick=()=>{if(document.fullscreenElement)document.exitFullscreen();else if(scena.requestFullscreen)scena.requestFullscreen().catch(()=>scena.classList.toggle('pres'));else scena.classList.toggle('pres')}
if(ID)nacti();else $('stavd').textContent='Vyber zápas na úvodní stránce.';setInterval(tik,250)}
