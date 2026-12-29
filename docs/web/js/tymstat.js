// Výpočty týmových statistik ze zápasů, stejné vzorce jako na webu
const rozbal=(K,G)=>G.map(g=>Object.fromEntries(K.map((k,i)=>[k,g[i]])))
const ZAKL=['pts','reb','oreb','dreb','ast','stl','blk','tov','pf','pfd','fgm','fga','fg2m','fg2a','fg3m','fg3a','ftm','fta']
function spocti(G){const gp=G.length;if(!gp)return null;const S=k=>G.reduce((a,g)=>a+(g[k]||0),0),r={gp}
 for(const k of ZAKL)for(const p of['','opp_']){r[p+k]=S(p+k);r[p+k+'Z']=r[p+k]/gp}
 for(const p of['','opp_']){for(const k of['fg','fg2','fg3','ft'])r[p+k+'P']=pc(r[p+k+'m'],r[p+k+'a']);r[p+'efg']=pc(r[p+'fgm']+.5*r[p+'fg3m'],r[p+'fga']);r[p+'ts']=pc(r[p+'pts'],2*(r[p+'fga']+.44*r[p+'fta']))}
 let a=0,b=0;const po=(g,p,q)=>{const o=g[p+'oreb']||0,j=o+(g[q+'dreb']||0),f=g[p+'fga']||0;return f+.44*(g[p+'fta']||0)-(j?1.07*o/j*f:0)+(g[p+'tov']||0)};for(const g of G){a+=po(g,'','opp_');b+=po(g,'opp_','')}
 r.pace=(a+b)/2/gp;r.ortg=a?r.pts/a*100:0;r.drtg=b?r.opp_pts/b*100:0;r.net=+r.ortg.toFixed(1)-+r.drtg.toFixed(1)
 for(const k of['dd','td','pts20','pts30'])r[k]=S(k)
 for(const k of['fromturnover_pts','paint_pts','secondchance_pts','fastbreak_pts','bench_pts']){r[k+'Z']=S(k)/gp;r[k+'P']=pc(S(k),r.pts)}
 for(const k of['biggest_lead','biggest_run'])r[k]=G.reduce((m,g)=>(g[k]||0)>(m?.[k]||0)?g:m,null)
 const z=(n,k)=>{r[n+'M']=k.reduce((s,x)=>s+S(x+'_made'),0);r[n+'A']=k.reduce((s,x)=>s+S(x+'_att'),0);r[n+'F']=pc(r[n+'M'],r[n+'A'])}
 z('kos',['layup','dunk']);z('dvo',['layup']);z('sme',['dunk']);z('str',['midrange']);z('tro',['fg3']);z('uze',['paint']);z('sc',['secondchance_fg']);z('fto',['fromturnover_fg']);r.fb=S('fastbreak_fg_made')
 // clutch time: G zápasy, které do něj došly
 const cg=G.filter(g=>g.c_sek);r.c_z=cg.length;r.c_v=cg.filter(g=>g.won).length;for(const k of['sek','pts','opp','fgm','fga','fg3m','fg3a','ftm','fta','tov'])r['c_'+k]=S('c_'+k);for(const k of['fg','fg3','ft'])r['c_'+k+'P']=pc(r['c_'+k+'m'],r['c_'+k+'a']);r.c_pm=r.c_pts-r.c_opp;r.c_vP=pc(r.c_v,r.c_z)
 r.stA=r.kosA+r.strA+r.troA;for(const n of['kos','dvo','sme','str','tro','uze','sc','fto'])r[n+'R']=pc(r[n+'A'],r.stA)
 r.blA=S('blocked_att');r.bl2=S('blocked2_att');r.bl3=S('blocked3_att');r.blR=pc(r.blA,r.stA);r.smeZ=r.smeM/gp;return r}
// tabulka ligy: výhry, vzájemné zápasy, celkové skóre
function poradi(L){const T={};for(const[i,d,a,b,x,y]of[...L.zap].sort((p,q)=>p[1].localeCompare(q[1])))for(const[t,o,m,s,h]of[[a,b,x,y,1],[b,a,y,x,0]]){const r=T[t]??={sl:t,z:0,v:0,p:0,d:0,i:0,dv:0,dp:0,vv:0,vp:0,H:[]};r.z++;const w=m>s;r[w?'v':'p']++;r.d+=m;r.i+=s;r[(h?'d':'v')+(w?'v':'p')]++;r.H.push({i,d,o,m,s,h,w})}
 const R=Object.values(T),vz=(t,S)=>{const H=t.H.filter(h=>S.has(h.o));return[H.filter(h=>h.w).length,H.reduce((a,h)=>a+h.m-h.s,0)]};R.forEach(t=>{const S=new Set(R.filter(x=>x!==t&&x.v*t.z===t.v*x.z).map(x=>x.sl));t.vz=S.size?vz(t,S):[0,0]})
 const f=t=>t.v/t.z;return R.sort((a,b)=>f(b)-f(a)||b.vz[0]-a.vz[0]||b.vz[1]-a.vz[1]||(b.d-b.i)-(a.d-a.i)).map((t,i)=>({...t,por:i+1}))}
const SPOL={Low:'nízká',Medium:'střední',High:'vysoká','Very High':'velmi vysoká'},VEL=[['2','Dvojice'],['3','Trojice'],['4','Čtveřice'],['5','Pětky']],barva=(v,l)=>v==null?'–':`<span class="${tr(l?-v:v)}">${zn1(v)}</span>`
const krd=d=>{const[,m,n]=d.split('-');return`${+n}.\u00a0${+m}.`},sest=P=>P.map(x=>esc(x).replace(' ','\u00a0')).join(', ')
