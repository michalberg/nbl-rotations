// Milníky hráčů. P: hráč se součty před zápasem (c), letošním průměrem (p) a maximy (m); s: jeho statistiky v zápase, před zápasem nic
const MILN=[['pts',500,'bodů','Body'],['reb',250,'doskoků','Doskoky'],['ast',250,'asistencí','Asistence'],['fg3m',100,'trojek','Trojky'],['stl',100,'zisků','Zisky'],['blk',50,'bloků','Bloky']]
// další milník a kolik hráč reálně zvládne v jednom zápase
const dalsi=(ma,krok)=>(Math.floor(ma/krok)+1)*krok,dosahne=pru=>Math.max(1,Math.round(pru*1.5))
const sklon=(n,a,b,c)=>`${n}\u00a0${n===1?a:n>1&&n<5?b:c}`,SLOVA={pts:['bod','body','bodů'],reb:['doskok','doskoky','doskoků'],ast:['asistence','asistence','asistencí'],fg3m:['trojka','trojky','trojek'],stl:['zisk','zisky','zisků'],blk:['blok','bloky','bloků']}
const chybi=(n,k)=>`chybí ${sklon(n,...SLOVA[k])}`,tis=n=>n>=1e4?String(n).replace(/(\d{3})$/,'\u00a0$1'):String(n)
// u hráče bez stažené starší kariéry sahají součty jen k sezóně 2017-18
const odKdy=P=>P.nbl?'v\u00a0NBL':'od sezóny 2017\u201118'
// vrací [{k: klíč, co, zbyva: 0 = dosaženo, stav, vaha: menší je blíž}]
function milnikyHrace(P,s){const V=[],hraje=!!s
 if(P)MILN.forEach(([k,krok,slovo],i)=>{const ma=P.c[i],cil=dalsi(ma,krok),zb=cil-ma-(s?.[k]||0),dosah=dosahne(P.p[i])
  if(zb<=0)V.push({k:k+cil,co:`${tis(cil)}\u00a0${slovo} ${odKdy(P)}`,zbyva:0,stav:'dosaženo'})
  else if(cil-ma<=dosah||hraje&&zb<=Math.max(1,P.p[i]*.5))V.push({k:k+cil,co:`${tis(cil)}\u00a0${slovo} ${odKdy(P)}`,zbyva:zb,stav:chybi(zb,k),vaha:zb/(P.p[i]||.5)})})
 // jubilejní zápas: před zápasem i během něj, jakmile hráč nastoupí
 if(P){const n=P.z+1;if(n%50===0&&(!hraje||s.hral))V.push({k:'z'+n,co:`${n}.\u00a0zápas ${odKdy(P)}`,zbyva:hraje?0:1,stav:hraje?'dosaženo':'když nastoupí',vaha:.1})}
 if(!hraje)return V
 // double-double a triple-double z bodů, doskoků, asistencí, zisků a bloků
 const D=['pts','reb','ast','stl','blk'].map(k=>[k,s[k]]).sort((a,b)=>b[1]-a[1]),n=D.filter(d=>d[1]>=10).length,vypis=D.slice(0,Math.max(2,n)).map(d=>sklon(d[1],...SLOVA[d[0]])).join(', ')
 for(const[m,nazev]of[[2,'double-double'],[3,'triple-double']]){const z=D[m-1],zb=10-z[1];if(n>=m)V.push({k:nazev,co:nazev,zbyva:0,stav:vypis});else if(n===m-1&&zb<=3)V.push({k:nazev,co:nazev,zbyva:zb,stav:chybi(zb,z[0]),vaha:zb/4})}
 if(n>=3)V.splice(V.findIndex(v=>v.k==='double-double'),1)
 // maximum má smysl hlídat až po dvaceti zápasech a od rozumné výše
 if(P&&P.z>=20)['pts','reb','ast','fg3m'].forEach((k,i)=>{const mx=P.m[i],zb=mx+1-s[k];if(mx<[15,8,6,4][i])return
  if(zb<=0)V.push({k:'max'+k,co:`osobní rekord ${odKdy(P)}, ${SLOVA[k][1]}`,zbyva:0,stav:`${s[k]}, dosud ${mx}`});else if(zb<=[4,2,2,1][i])V.push({k:'max'+k,co:`osobní rekord ${odKdy(P)}, ${SLOVA[k][1]}`,zbyva:zb,stav:`${chybi(zb,k)}, rekord ${mx}`,vaha:zb/4})})
 return V}
// trenéři a rozhodčí. o: součty před zápasem, trenér má tým t, zkratku k a výhry v od sezóny 2017-18, rozhodčí zápasy od roku 1998
const PO_ZAPASECH=50,PO_VYHRACH=25
// hraje: zápas už začal; vyhra: null dokud není rozhodnuto
function milnikyOsoby(o,hraje=false,vyhra=null){const V=[],od=o.t?'od sezóny 2017\u201118':'v\u00a0NBL',z=o.z+1,v=o.v+1
 if(z%PO_ZAPASECH===0)V.push({k:'z'+z,co:`${tis(z)}.\u00a0zápas ${od}`,zbyva:hraje?0:1,stav:hraje?'dosaženo':'v\u00a0tomto zápase'})
 if(o.t&&v%PO_VYHRACH===0&&vyhra!==false)V.push({k:'v'+v,co:`${tis(v)}.\u00a0výhra ${od}`,zbyva:vyhra?0:1,stav:vyhra?'dosaženo':'když tým vyhraje'})
 return V}
const roleOsoby=o=>o.t?`trenér, ${o.k}`:'rozhodčí',odkOsoby=o=>`${KOREN}liga/${o.t?'treneri':'rozhodci'}.html#${o.n.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'')}`
