{const $=i=>document.getElementById(i),M=['leden','únor','březen','duben','květen','červen','červenec','srpen','září','říjen','listopad','prosinec']
let sez=SEZ[0],mes='',tym=''
const sezona=()=>ZAPASY[sez]
window.nactiZapasy=(s,Z)=>{ZAPASY[s]=Z;if(s===sez)kresli()}
function kresli(){
 if(!ZAPASY[sez]){const e=document.createElement('script');e.src=`${U.data}zapasy-${sez}.js`;document.body.append(e);return}
 const vs=sezona(),mesice=[...new Set(vs.map(z=>z.d.slice(0,7)))],tymy=[...new Set(vs.flatMap(z=>[z.a,z.b]))].sort((a,b)=>a.localeCompare(b,'cs'))
 if(!tymy.includes(tym))tym='';if(mes!=='all'&&!mesice.includes(mes))mes=tym?'all':mesice[0]
 document.querySelectorAll('.sezona button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.s===sez))
 $('nadpis').textContent=`Zápasy`
 const cip=(k,n)=>`<button data-o="${k}" aria-pressed="${k===mes}">${n}</button>`
 rozbalovaci([['filtry','Období',mes==='all'?'celá sezóna':M[mes.slice(5)-1]]]);$('filtry').innerHTML=`<div><span class="jen-pc">Období</span>${cip('all','Vše')}${[...mesice].reverse().map(m=>cip(m,M[m.slice(5)-1])).join('')}</div>`
 $('tym').innerHTML='<option value="">Všechny týmy</option>'+tymy.map(t=>`<option${t===tym?' selected':''}>${esc(t)}</option>`).join('')
 const z=vs.filter(z=>(!tym||z.a===tym||z.b===tym)&&(mes==='all'||z.d.startsWith(mes)))
 // datum jen u prvního zápasu dne, vítěz výrazněji
 const DN=['ne','po','út','st','čt','pá','so'],kdy=d=>{const[r,m,n]=d.split('-').map(Number);return`<span class="dn">${DN[new Date(r,m-1,n).getDay()]}</span> ${n}.\u00a0${m}.`}
 $('seznam').innerHTML=`<table class="tab radky zaps"><thead><tr><th>Datum</th><th>Domácí</th><th>Hosté</th><th>Skóre</th></tr></thead><tbody>${z.map((x,i)=>{const w=x.x>x.y,pr=!i||z[i-1].d!==x.d,po=x.bar?'baráž':x.o?(x.o>1?x.o+'×\u00a0':'')+'prodl.':''
  return`<tr class="zr${pr?' prv':''}"><td class="dt">${pr?kdy(x.d):''}</td><td class="${w?'v':''}">${esc(x.a)}</td><td class="${w?'':'v'}">${esc(x.b)}</td><td class="sk"><a href="${U.zapas(x.i)}" aria-label="${esc(x.a)} – ${esc(x.b)} ${x.x}:${x.y}"><b class="${w?'v':''}">${x.x}</b><i>:</i><b class="${w?'':'v'}">${x.y}</b></a>${po?`<small${x.bar?' title="nepočítá se do statistik ligy"':''}>${po}</small>`:''}</td></tr>`}).join('')}</tbody></table>`
}
document.querySelector('.sezona').onclick=e=>{if(e.target.dataset.s){sez=e.target.dataset.s;mes='';kresli()}}
$('filtry').onclick=e=>{if(e.target.dataset.o){mes=e.target.dataset.o;kresli()}}
// s vybraným týmem se ukáže celá sezóna, bez týmu poslední měsíc
$('tym').onchange=e=>{tym=e.target.value;mes=tym?'all':'';kresli()}
// nejbližší kolo; začaté zápasy zůstanou, dokud nepřibude výsledek, nejdéle tři hodiny
{const ted=Date.now(),zac=z=>+new Date(`${z.d}T${z.h}`),hotove=new Set(ZAPASY[SEZ[0]].map(z=>z.i)),R=ROZPIS.filter(z=>!hotove.has(z.i)&&zac(z)>ted-108e5),DN=['ne','po','út','st','čt','pá','so']
 // zápasy jednoho kola se hrají během několika dnů: seznam končí před pauzou delší než den a půl
 let n=1;while(n<R.length&&zac(R[n])-zac(R[n-1])<13e7)n++
 if(R.length){$('pristi').hidden=false;$('pristi').innerHTML=`<h2>Nejbližší zápasy</h2><div class="pris">${R.slice(0,n).map(z=>{const e=NAHLEDY.includes(z.i)?['a',` href="${U.zapas(z.i)}"`]:['div',''];return`<${e.join('')}><span class="kd">${zac(z)<ted?'hraje se':`${DN[new Date(z.d+'T12:00').getDay()]} ${+z.d.slice(8)}.\u00a0${+z.d.slice(5,7)}. ${z.h}`}</span><b>${esc(z.a)}</b><b>${esc(z.b)}</b></${e[0]}>`}).join('')}</div>`
 // hrané zápasy: skóre a čas z hostingu, zdroj je obnovuje po půl minutě; dokud data nejsou, zůstane „hraje se“
 const N='\u00a0',karty=[...document.querySelectorAll('.pris>*')],hot={},MISTNI=['127.0.0.1','localhost'].includes(location.hostname)
 const stav=({ted:[q,s],konec})=>{if(konec)return'konec';if(!q)return'hraje se';if(!s&&q<=4)return q===2?'poločas':`konec ${q}.${N}čtvrtiny`;return`${q>4?`${q-4}.${N}prodloužení`:`${q}.${N}čtvrtina`}, ${s/60|0}:${String(s%60).padStart(2,'0')}`}
 const skore=async(z,k)=>{try{const r=await fetch(`${MISTNI?'/':'https://michalberg.savana-hosting.cz/'}nbl-zive.php?z=${z.i}&skore=1`,{signal:AbortSignal.timeout(12e3)});if(!r.ok)return;const d=await r.json();hot[z.i]=d.konec
  k.classList.add('zive');k.querySelector('.kd').textContent=stav(d);k.querySelectorAll('b').forEach((b,i)=>{let x=b.nextElementSibling;if(x?.tagName!=='I'){x=document.createElement('i');b.after(x)}x.textContent=d.s[i]})}catch{}}
 const obnov=()=>{if(!document.hidden)R.slice(0,n).forEach((z,i)=>{if(zac(z)<Date.now()&&!hot[z.i])skore(z,karty[i])})}
 obnov();setInterval(obnov,3e4);document.addEventListener('visibilitychange',obnov)}}
kresli()// klepnutí kamkoli do řádku otevře zápas, s Cmd/Ctrl v nové kartě
$('seznam').addEventListener('click',e=>{const a=e.target.closest('.zr')?.querySelector('a');if(!a||e.target.closest('a')||String(getSelection()))return;if(e.metaKey||e.ctrlKey)window.open(a.href);else location.href=a.href})
}
