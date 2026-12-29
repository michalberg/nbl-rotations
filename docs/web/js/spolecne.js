// adresy stránek a dat; KOREN je cesta ke kořeni webu
const U={zapas:i=>`${KOREN}game/${i}.html`,hrac:i=>`${KOREN}player/${i}.html`,tym:i=>`${KOREN}team/${i}.html`,data:`${KOREN}data/web/`}
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>`&#${c.charCodeAt()};`)
const tymJm=s=>s.replace(/\s+/g,' ').trim()
// odkaz na tým podle celého nebo zkráceného názvu; tým bez vlastní stránky zůstane textem, přestup „A → B“ má odkazy dva
const odkTym=(s,n)=>String(n??'').split(' → ').map(x=>{const t=TYMY[s]?.find(t=>t[1]===tymJm(x)||t[2]===x);return t?`<a href="${U.tym(`${s}/${t[0]}`)}">${esc(x)}</a>`:esc(x)}).join(' → ')
// výběr týmu: přejde na jeho stránku a nechá otevřenou stejnou záložku
function vyberTymu(s,akt=''){const v=$('vtym');v.innerHTML=`<option value="">${akt?'Jiný tým':'Přejít na tým'}</option>`+TYMY[s].filter(t=>t[0]!==akt).map(t=>`<option value="${t[0]}">${esc(t[1])}</option>`).join('')
 v.onchange=()=>{if(v.value)location.href=U.tym(`${s}/${v.value}`)+(akt?location.hash:'')};window.onpageshow=()=>v.value=''}
// do sezóny 2018-19 FIBA nezapisovala situaci střely (protiútok, druhá šance, vymezené území, ze ztrát) ani bloky ke střelám
const BEZ_SITUACI=s=>s<'2019',SITUACE=/^(uze|sc|fto|bl)[A-Z]/
const skryjSituace=(s,el)=>{if(!BEZ_SITUACI(s))return
 el.querySelectorAll('section').forEach(x=>{if(/V.jaké situaci|Body podle situace/.test(x.querySelector('h2')?.textContent))x.remove()})
 el.querySelectorAll('tr').forEach(x=>{if(/^(Podíl bodů|Zblokované střely|podíl ze všech střel|Vymezené území|z.(protiútoku|vymezeného území|druhých šancí))$/.test(x.cells[0]?.textContent.trim()))x.remove()})}
// nadpis nad daty říká, které sezóny se týkají
const roky=s=>s.replace('-','/'),nadData=(el,t)=>{let h=el.previousElementSibling;if(!h?.classList.contains('nadd')){h=document.createElement('h2');h.className='nadd';el.before(h)}h.textContent=t;h.hidden=!t}
const datum=d=>{const[r,m,n]=d.split('-');return`${+n}.\u00a0${+m}.\u00a0${r}`}

const $=i=>document.getElementById(i),mmss=s=>`${Math.floor(Math.round(s)/60)}:${String(Math.round(s)%60).padStart(2,'0')}`,
 zn=v=>v>0?`+${v}`:v<0?`−${-v}`:'0',tr=v=>v>0?'plus':v<0?'minus':''
const CLT='Posledních 5\u00a0minut 4.\u00a0čtvrtiny a\u00a0celé prodloužení, dokud je rozdíl skóre do 5\u00a0bodů. Počítají se zápasy, kde to trvalo aspoň 30\u00a0sekund.'
const SL=[['min','MIN'],['pts','PTS'],['reb','REB'],['ast','AST'],['stl','STL'],['blk','BLK'],['fg','FG'],['fg3','3PT'],['ft','FT'],['tov','TO'],['pf','PF'],['pm','+/−']]
const bunka=(k,s,sec,pm)=>k==='min'?mmss(sec):k==='fg'?`${s.fgm||0}/${s.fga||0}`:k==='fg3'?`${s.fg3m||0}/${s.fg3a||0}`:k==='ft'?`${s.ftm||0}/${s.fta||0}`:k==='pm'?zn(pm):s[k]||0
// bublina s podrobnostmi minuty pod kurzorem
function bublina(e,nadpis,sec,pm,s){const tip=$('tip'),l=[];if(s.pts)l.push(`PTS ${s.pts}`);if(s.fga)l.push(`FG ${s.fgm||0}/${s.fga}`);if(s.fg3a)l.push(`3PT ${s.fg3m||0}/${s.fg3a}`);if(s.fta)l.push(`FT ${s.ftm||0}/${s.fta}`)
 for(const[k,n]of[['reb','REB'],['ast','AST'],['stl','STL'],['blk','BLK'],['tov','TO'],['pf','PF']])if(s[k])l.push(`${n} ${s[k]}`)
 tip.innerHTML=`<b>${nadpis}</b>Na hřišti ${sec>=60?'celou minutu':Math.round(sec)+'\u00a0s'}, +/− ${zn(pm)}${l.length?'<br>'+l.join(', '):''}`
 tip.hidden=false;const w=tip.offsetWidth,h=tip.offsetHeight;tip.style.left=Math.min(innerWidth-w-8,e.clientX+14)+'px';tip.style.top=(e.clientY+h+24>innerHeight?e.clientY-h-12:e.clientY+16)+'px'}

// telefon: každý filtr je stejné tlačítko s popisem a hodnotou, možnosti se rozbalí pod ním
// P: [[id panelu, popis, zvolená hodnota]]
function rozbalovaci(P){const f=document.querySelector('.filtry'),stav=k=>{f.dataset.otevr=k;f.querySelectorAll('.rozb button').forEach(b=>b.setAttribute('aria-expanded',b.dataset.roz===k))}
 let d=f.querySelector('.rozb');if(!d){d=document.createElement('div');d.className='rozb';f.prepend(d)}
 d.innerHTML=P.map(([k,n,h])=>`<button data-roz="${k}" aria-controls="${k}"><span>${n}</span><b>${h}</b></button>`).join('');stav(f.dataset.otevr||'')
 if(f.hotovo)return;f.hotovo=true
 f.addEventListener('click',e=>{const C=e.composedPath(),b=C.find(x=>x.dataset?.roz);if(b)stav(f.dataset.otevr===b.dataset.roz?'':b.dataset.roz);else if(e.target.tagName==='BUTTON'&&C.some(x=>x.id==='filtry'||x.id==='srovnat'))stav('')})
 f.addEventListener('change',()=>stav(''))}
const obdNazev=(o,MES)=>{const n=o.replace(/\D/g,'');return o==='all'?'celá sezóna':o[0]==='m'?MES[o.slice(-2)-1]:o.startsWith('last')?'posledních '+n:'prvních '+n}
// srovnání na telefonu: tři rovnocenné volby
const srovTel=(srv,s,d)=>`<div class="tel">${[['','bez srovnání'],['celek',`s\u00a0celou ${s}`],['datum',`s\u00a0${s} do\u00a0${d}`]].map(([k,n])=>`<button data-c="${k}" aria-pressed="${srv===k}">${n}</button>`).join('')}</div>`
const srovNazev=(srv,s,d)=>!srv?'bez srovnání':srv==='celek'?`s\u00a0${s}`:`do\u00a0${d}`

// zvýraznění pro klávesnici se po klepnutí nebo kliknutí neukazuje
document.addEventListener('pointerdown',()=>document.documentElement.dataset.mys='',true);document.addEventListener('keydown',e=>{if(e.key==='Tab')delete document.documentElement.dataset.mys},true)

// výběr sezóny v horní liště: ovládá tlačítka nebo odkazy .sezona na stránce, volba platí i na dalších stránkách
document.addEventListener('DOMContentLoaded',()=>{const z=document.querySelector('.sezona'),L=document.querySelector('.vsez');if(!z||!L)return;const S=L.querySelector('select'),H=document.querySelector('.titul h1,.nadp h2')||document.querySelector('.osoba>div'),V=()=>[...z.querySelectorAll('button,a')]
 const akt=b=>b.getAttribute('aria-pressed')==='true'||b.hasAttribute('aria-current'),stav=()=>{const O=V();L.hidden=!O.length;S.innerHTML=O.map(b=>`<option${akt(b)?' selected':''}>${esc(b.textContent.trim())}</option>`).join('');S.disabled=O.length<2}
 if(H){H.after(L);L.classList.add('unad')}
 S.onchange=()=>{try{sessionStorage.sezona=S.value}catch{}V().find(b=>b.textContent.trim()===S.value)?.click()}
 new MutationObserver(stav).observe(z,{childList:true,subtree:true,attributes:true,attributeFilter:['aria-pressed','aria-current']});stav()
 let u=new URLSearchParams(location.search).get('s')||'';if(!u)try{u=sessionStorage.sezona}catch{}if(u){const b=V().find(b=>b.tagName==='BUTTON'&&b.textContent.trim()===u);if(b&&!akt(b))b.click()}})
