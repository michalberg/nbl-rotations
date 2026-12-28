// Posuvník grafu minut na telefonu. pos: posuvné rámy, které jedou spolu
function posuvnik(pos,periods,T,ot,navic){
 const dr=$('draha'),ok=$('okno'),hl=pos[0],m=document.querySelector('main')
 dr.querySelectorAll('button').forEach(b=>b.remove())
 dr.insertAdjacentHTML('afterbegin',periods.map(p=>`<button class="${p.period>5?'kratsi':''}" data-k="${p.period-4}" aria-label="${p.label}" style="flex:${p.duration}" data-od="${p.startMinute}">${p.label}</button>`).join(''))
 dr.classList.toggle('ot',!!ot)
 const mira=()=>{const th=hl.querySelector('thead .g');return{celek:th.offsetWidth,vidim:hl.clientWidth-(hl.scrollWidth-th.offsetWidth)}}
 const stav=()=>{navic?.();if(m.dataset.zal!=='rotace')return;const{celek,vidim}=mira(),x=hl.scrollLeft;ok.style.left=x/celek*100+'%';ok.style.width=Math.min(100,vidim/celek*100)+'%'
  $('vlevo').disabled=x<2;$('vpravo').disabled=x>hl.scrollWidth-hl.clientWidth-2
  dr.querySelectorAll('button').forEach((b,i)=>{const p=periods[i],st=(p.startMinute+p.endMinute)/2/T*celek;b.classList.toggle('videt',st>x&&st<x+vidim+2)})}
 let cas,drzi=false
 pos.forEach(p=>p.onscroll=()=>{clearTimeout(cas);cas=setTimeout(dojed,140);if(p.cil!=null&&Math.abs(p.cil-p.scrollLeft)<1.5){p.cil=null;stav();return} // jen dorovnání podle druhého týmu
  const mx=e=>e.scrollWidth-e.clientWidth
  pos.forEach(o=>{if(o===p||mx(p)<1)return;const c=Math.round(p.scrollLeft/mx(p)*mx(o));if(Math.abs(o.scrollLeft-c)>.5){o.cil=c;o.scrollLeft=c}});stav()})
 const jdi=(x,plynule=true)=>hl.scrollTo({left:x,behavior:plynule&&!matchMedia('(prefers-reduced-motion:reduce)').matches?'smooth':'auto'})
 // začátky čtvrtin a dojezd na nejbližší z nich, jakmile se posun zastaví
 const zac=()=>{const o=[...hl.querySelectorAll('thead .osa span')],mx=hl.scrollWidth-hl.clientWidth;return o.map(e=>Math.min(mx,e.offsetLeft-o[0].offsetLeft))}
 const nej=()=>{const x=hl.scrollLeft;return zac().reduce((b,v,i,a)=>Math.abs(v-x)<Math.abs(a[b]-x)?i:b,0)}
 const dojed=()=>{if(drzi||hl.scrollWidth-hl.clientWidth<2||m.dataset.zal!=='rotace')return;const c=zac()[nej()];if(Math.abs(c-hl.scrollLeft)>1.5)jdi(c)}
 pos.forEach(p=>{p.addEventListener('touchstart',()=>drzi=true,{passive:true});for(const k of['touchend','touchcancel'])p.addEventListener(k,()=>{drzi=false;clearTimeout(cas);cas=setTimeout(dojed,140)})})
 $('vlevo').onclick=()=>jdi(zac()[Math.max(0,nej()-1)]);$('vpravo').onclick=()=>jdi(zac()[Math.min(periods.length-1,nej()+1)])
 let tah=null
 dr.onclick=e=>{if(e.detail&&tah?.byl)return;const b=e.target.closest('[data-od]');if(b)jdi(zac()[[...dr.querySelectorAll('button')].indexOf(b)])}
 dr.onpointerdown=e=>{tah={x:e.clientX,s:hl.scrollLeft,byl:false}}
 dr.onpointermove=e=>{if(!tah||!e.buttons)return;const d=e.clientX-tah.x;if(!tah.byl&&Math.abs(d)<6)return;if(!tah.byl){tah.byl=true;drzi=true;dr.setPointerCapture(e.pointerId)}jdi(tah.s+d/dr.clientWidth*mira().celek,false)}
 dr.onpointerup=dr.onpointercancel=()=>{if(drzi){drzi=false;dojed()}}
 const so=new ResizeObserver(stav);so.observe(hl);addEventListener('zalozka',stav)
}
