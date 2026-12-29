// Přehrávač TVCOM se načte až po klepnutí, do té doby se s tvcom.cz nic nevyměňuje
function tvcom(el,guid,popis){if(!guid)return
 el.className='tv';el.innerHTML=`<button class="tvb"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 4.5v15l13-7.5z"/></svg>${popis}</button>`
 el.firstChild.onclick=()=>{el.classList.add('hraje');el.innerHTML=`<iframe src="https://embed.tvcom.cz/${guid}/" title="${popis}" allow="autoplay; fullscreen; encrypted-media; picture-in-picture" allowfullscreen></iframe><button class="tvz">Zavřít přehrávač</button>`
  el.lastChild.onclick=()=>{el.classList.remove('hraje');tvcom(el,guid,popis)}}}
