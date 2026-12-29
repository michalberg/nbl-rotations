// kariérní žebříčky trenérů a rozhodčích
{const TR=document.querySelector('main').dataset.druh==='tren',N='\u00a0',SEZ=[...new Set(OSOBY.flatMap(o=>Object.keys(o.s)))].sort().reverse(),LET=SEZ[0]
let obd='',jen=false,vid='kar',sez=LET
const soucet=o=>{const K=Object.keys(o.s).filter(s=>!obd||s===obd).sort();if(!K.length||jen&&!o.s[LET])return null
 const v=[0,0,0,0];for(const s of K)for(let i=0;i<4;i++)v[i]+=o.s[s][i];return{...o,v,K,z:TR?v[0]+v[1]:v[0],tymy:TR?[...new Set(K.flatMap(s=>o.s[s][4]))]:0}}
const posl=n=>n.split(' ').pop()+' '+n
const SLT=[{n:'Zápasy',f:o=>o.z,h:o=>o.z},{n:'Výhry',f:o=>o.v[0],h:o=>o.v[0]},{n:'Prohry',l:1,f:o=>o.v[1],h:o=>o.v[1]},{n:'Úspěšnost',f:o=>o.v[0]/o.z*100,h:o=>Math.round(o.v[0]/o.z*100)+N+'%',cl:'tuc'},{n:'Play-off',t:'výhry a prohry v play-off, řadí podle výher',f:o=>o.v[2]+o.v[3]?o.v[2]:null,h:o=>o.v[2]+o.v[3]?`${o.v[2]}–${o.v[3]}`:'–'}]
const SLR=[{n:'Zápasy',f:o=>o.z,h:o=>o.z,cl:'tuc'},...[1,2,3].map(i=>({n:i+'.'+N+'rozhodčí',t:`zápasy na pozici ${i}. rozhodčího`,f:o=>o.v[i],h:o=>o.v[i]}))]
const obdobi=o=>{const a=o.K[0].slice(0,4),b=roky(o.K.at(-1));return o.K.length>1?`${a}–${o.K.at(-1)===LET?'dosud':+b.slice(0,4)+1}`:b}
function kresli(){obd=vid==='sez'?sez:'';jen=vid==='akt';const P=OSOBY.map(soucet).filter(Boolean).sort((a,b)=>b.z-a.z),letos=o=>{const x=o.s[LET];return x?TR?x[0]+x[1]:x[0]:0}
 nadData($('tab'),obd?`${TR?'Trenéři':'Rozhodčí'} v\u00a0sezóně ${roky(obd)}`:TR?`${jen?'Letos aktivní trenéři':'Trenéři'} od sezóny ${roky(SEZ.at(-1))}`:`Kariéra v\u00a0NBL od sezóny ${roky(SEZ.at(-1))} dosud`)
 tabulka($('tab'),[{n:TR?'Trenér':'Rozhodčí',v:1,cl:'jmena',f:o=>posl(o.n),h:o=>`<span id="${o.id}">${esc(o.n)}</span>`},...(TR?SLT:SLR),...(obd?[]:[{n:'Sezóny',f:o=>o.K.length,h:o=>o.K.length},{n:'Období',f:o=>+o.K[0].slice(0,4),h:obdobi},{n:'Letos',t:'zápasy v sezóně '+roky(LET),f:letos,h:o=>letos(o)||'–'}]),...(TR?[{n:'Týmy',v:1,f:o=>o.tymy[0],h:o=>esc(o.tymy.join(', ')),cl:'dlouhe'}]:[])],P,{raz:TR?2:1,cis:1,mimo:TR&&!obd?o=>o.z<20:null})
 cipy($('kdo'),[['kar',TR?'Od sezóny 2017/18':'Celá kariéra'],['akt',TR?'Letos aktivní':'Kariéra letos aktivních'],['sez','Po sezónách']],vid,k=>{vid=k;kresli()})
 $('sezony').innerHTML=vid==='sez'?SEZ.map(s=>`<button data-s="${s}" aria-pressed="${s===sez}">${s}</button>`).join(''):''
 $('pozn').textContent=TR?`Zápasy od sezóny 2017/18, dřívější údaje o${N}trenérech nejsou k${N}dispozici, u${N}déle působících proto chybí část kariéry.${obd?'':` Pořadí mají trenéři s${N}aspoň 20${N}zápasy, ostatní jsou pod nimi.`} Počítá se hlavní trenér uvedený v${N}zápise.`:`Nominace od sezóny 1998/99. Do sezóny 2004/05 pískali zápas dva rozhodčí.`}
$('sezony').onclick=e=>{if(e.target.dataset.s){sez=e.target.dataset.s;kresli()}}
kresli()
// odkaz ze zápasu vede na řádek konkrétního člověka
const cil=()=>{document.querySelector('.cil')?.classList.remove('cil');const e=location.hash&&document.getElementById(location.hash.slice(1));if(e){e.closest('tr').classList.add('cil');e.scrollIntoView({block:'center'})}};cil();addEventListener('hashchange',cil)}
