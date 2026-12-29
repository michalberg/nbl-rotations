// Řaditelná tabulka. sl: [{n nadpis, t vysvětlení, f hodnota, h zobrazení, v zarovnat vlevo, l méně je lépe, mob schovat na telefonu}]; o.mimo: řádky vždy dole a bez pořadí
const c1=v=>v==null?'–':v.toFixed(1).replace('.',','),zn1=v=>v==null?'–':(v>0?'+':v<0?'−':'')+Math.abs(v).toFixed(1).replace('.',','),pc=(m,a)=>a?m/a*100:null
function tabulka(el,sl,ra,o={}){
 let r=o.raz??1,d=o.dolu??true,X=0
 const kr=()=>{const s=sl[r],hod=x=>s.f(x),mi=x=>o.mimo?.(x)?1:0,P=[...ra].sort((a,b)=>{if(mi(a)!==mi(b))return mi(a)-mi(b);const p=hod(a),q=hod(b);if(p==null)return 1;if(q==null)return-1;return(typeof p==='string'?q.localeCompare(p,'cs'):q-p)*(d?1:-1)})
  const c=(k,n)=>[k.v?'vlevo':'',k.mob?'mob':'',n===r?'raz':'',k.cl||''].join(' ')
  const rd=(x,i)=>`<tr>${o.cis?`<td class="cis">${mi(x)?'':i+1}</td>`:''}${sl.map((k,n)=>`<td class="${k.v?'':'n'} ${c(k,n)}">${k.h?k.h(x,i):c1(k.f(x))}</td>`).join('')}</tr>`
  const p0=el.querySelector('.posun');if(p0)X=p0.scrollLeft
  el.innerHTML=`<div class="ram"><div class="ovl"><div class="pruh" aria-hidden="true"><i></i></div><button class="dal">Další statistiky</button></div><div class="posun"><table class="tab radky ${o.cl||''}"><thead><tr>${o.cis?'<th class="cis"></th>':''}${sl.map((k,n)=>`<th class="${c(k,n)}" title="${k.t||''}" aria-sort="${n===r?d?'descending':'ascending':'none'}"><button data-k="${n}">${k.n}</button></th>`).join('')}</tr></thead><tbody>${P.slice(0,o.max).map(rd).join('')}</tbody></table></div></div>`
  const q=el.querySelector('.posun');q.scrollLeft=X;posuvna(el.querySelector('.ram'))}
 el.onclick=e=>{const b=e.target.closest('th [data-k]');if(!b)return;const k=+b.dataset.k;d=k===r?!d:!(sl[k].l||sl[k].v);r=k;o.po?.(r,d);kr();el.querySelector(`[data-k="${k}"]`).focus({preventScroll:true})}
 kr()}
// posuvník a tlačítko nad širokou tabulkou, jen když se nevejde
const posuvneRamy=new ResizeObserver(z=>z.forEach(x=>x.target.parentNode.stav?.()))
function posuvna(R){const p=R.querySelector('.posun'),b=R.querySelector('.pruh'),d=R.querySelector('.dal')
 const stav=R.stav=()=>{const mx=p.scrollWidth-p.clientWidth,v=mx-p.scrollLeft>2;R.classList.toggle('pretece',mx>2);R.classList.toggle('vic',mx>2&&v);d.textContent=v?R.dataset.dal||'Další statistiky':'Zpět na začátek';const i=b.firstElementChild;i.style.width=p.clientWidth/p.scrollWidth*100+'%';i.style.left=p.scrollLeft/p.scrollWidth*100+'%'}
 p.onscroll=stav;d.onclick=()=>p.scrollTo({left:R.classList.contains('vic')?p.scrollLeft+p.clientWidth*.55:0,behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth'})
 let z=null;b.onpointerdown=e=>{z={x:e.clientX,s:p.scrollLeft};b.setPointerCapture(e.pointerId)};b.onpointermove=e=>{if(z)p.scrollLeft=z.s+(e.clientX-z.x)/b.clientWidth*p.scrollWidth};b.onpointerup=b.onpointercancel=()=>z=null
 posuvneRamy.observe(p);stav()}
// záložky s adresou #zal-…
function zalozky(po){const m=document.querySelector('main'),z=$('zal'),K=[...z.children].map(b=>b.dataset.z),jdi=k=>{m.dataset.zal=k;z.querySelectorAll('button').forEach(b=>{const a=b.dataset.z===k;b.setAttribute('aria-selected',a);if(a&&z.scrollWidth>z.clientWidth)z.scrollLeft=b.offsetLeft-(z.clientWidth-b.offsetWidth)/2});po?.(k)}
 z.onclick=e=>{const k=e.target.dataset.z;if(k){jdi(k);history.replaceState(null,'','#zal-'+k)}};const h=location.hash.replace('#zal-','');if(K.includes(h))jdi(h)}
const nacti=(src,chyba)=>{const s=document.createElement('script');s.src=src;s.onerror=chyba;document.body.append(s)}
const cipy=(el,Q,akt,fn)=>{el.innerHTML=Q.map(([k,n])=>`<button data-k="${k}" aria-pressed="${k===akt}">${n}</button>`).join('');el.onclick=e=>{const k=e.target.dataset.k;if(k!=null)fn(k)}}
