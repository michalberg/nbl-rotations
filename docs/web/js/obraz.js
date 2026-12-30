// Čtení grafiky přenosu: čtvrtina, čas a skóre. Souřadnice platí pro obraz 1920×1080, zdroj může mít jinou velikost.
const OBRAZ=(()=>{
 // dvě podoby grafiky, maxa je z přenosů TVCOM, ct z přenosů České televize: [x, y, šířka, výška] jednotlivých políček
 const GRAF={maxa:{cas:[1027,945,118,50],ctv:[958,945,62,50],s1:[626,945,76,50],s2:[723,945,76,50]},ct:{cas:[928,979,68,25],ctv:[862,979,30,25],s1:[886,930,72,40],s2:[964,930,66,40]}}
 const GW=10,GH=16
 let SAB=null
 // znaky v políčku: práh uprostřed mezi pozadím a písmem, souvislé sloupce, každý znak zmenšený na 10×16
 function znaky(src,W,H,[x,y,w,h]){const m=2,c=document.createElement('canvas');c.width=w*m;c.height=h*m;const g=c.getContext('2d',{willReadFrequently:true});g.drawImage(src,x*W/1920,y*H/1080,w*W/1920,h*H/1080,0,0,c.width,c.height)
  const d=g.getImageData(0,0,c.width,c.height).data,n=c.width*c.height,L=new Float32Array(n);for(let i=0;i<n;i++)L[i]=.3*d[i*4]+.59*d[i*4+1]+.11*d[i*4+2]
  const S=[...L].sort((a,b)=>a-b),bg=S[n>>1],lo=S[Math.floor(n*.02)],hi=S[Math.floor(n*.98)],sv=hi-bg>bg-lo,ex=sv?hi:lo,kon=Math.abs(ex-bg);if(kon<45)return{Z:[],kon}
  const F=new Float32Array(n);for(let i=0;i<n;i++)F[i]=Math.max(0,Math.min(1,(L[i]-bg)/(ex-bg)))
  const w2=c.width,h2=c.height,sl=Array(w2).fill(0);for(let j=0;j<h2;j++)for(let i=0;i<w2;i++)if(F[j*w2+i]>.5)sl[i]++
  const Z=[];let a=-1;for(let i=0;i<=w2;i++){if(i<w2&&sl[i]>0){if(a<0)a=i}else if(a>=0){let t=h2,b=0,p=0;for(let j=0;j<h2;j++)for(let k=a;k<i;k++)if(F[j*w2+k]>.5){t=Math.min(t,j);b=Math.max(b,j);p++}
   if(p>6)Z.push({x:a,w:i-a,t,h:b-t+1,F,w2});a=-1}}
  return{Z,kon,h2}}
 const mriz=({x,w,t,h,F,w2})=>{const G=new Float32Array(GW*GH);for(let r=0;r<GH;r++)for(let s=0;s<GW;s++){const x0=x+s*w/GW,x1=x+(s+1)*w/GW,y0=t+r*h/GH,y1=t+(r+1)*h/GH;let a=0,n=0;for(let j=Math.floor(y0);j<Math.max(y1,Math.floor(y0)+1);j++)for(let i=Math.floor(x0);i<Math.max(x1,Math.floor(x0)+1);i++){a+=F[j*w2+i]||0;n++}G[r*GW+s]=a/n}return G}
 // text políčka: dvojtečka a tečka podle výšky, číslice podle nejbližšího vzoru
 function cti(src,W,H,druh,pole){const{Z,h2}=znaky(src,W,H,GRAF[druh][pole]);if(!Z.length)return null;const vy=Math.max(...Z.map(z=>z.h));if(vy<h2*.3)return null;let o='',jis=1
  for(const z of Z){if(z.w<vy*.28&&z.h<vy*.35){o+='.';continue}
   if(z.w<vy*.28&&z.h<vy*.85){o+=':';continue}
   if(z.h<vy*.85){if(pole==='ctv')break;return null}
   if(z.w>vy*1.1)return null
   const G=mriz(z);let b=[9,''],b2=9;for(const[k,V]of SAB[druh+(pole==='ctv'?'q':'')]){let e=0;for(let i=0;i<G.length;i++)e+=(G[i]-V[i])**2;e/=G.length;const pw=Math.abs(z.w/z.h-V.p);e+=pw*pw;if(e<b[0]){b2=b[0];b=[e,k]}else if(e<b2)b2=e}
   if(b[0]>.09)return null;jis=Math.min(jis,1-b[0]/b2);o+=b[1];if(pole==='ctv')break}
  return[o,jis]}
 function precti(src,W,H,jen){for(const druh of jen?[jen]:Object.keys(GRAF)){const c=cti(src,W,H,druh,'cas');if(!c||c[1]<.15)continue;const m=c[0].match(/^(\d{1,2}):(\d\d)$/)||c[0].match(/^()(\d{1,2})\.\d$/);if(!m||+m[2]>59||+(m[1]||0)>10)continue
   const q=cti(src,W,H,druh,'ctv'),a=cti(src,W,H,druh,'s1'),b=cti(src,W,H,druh,'s2'),cis=v=>v&&/^\d{1,3}$/.test(v[0])?+v[0]:null
   return{druh,z:+(m[1]||0)*60+ +m[2],ctv:q&&/^[1-4]/.test(q[0])?+q[0][0]:null,s1:cis(a),s2:cis(b),text:c[0]}}return null}
 // vzory číslic ze skutečných záznamů: číslice, poměr stran, jas 10×16 bodů; q je čtvrtina
 const VZ={"maxa":["0 0.46 149cddc9415cefeeffc5affb66bffadfe6006efcdfe6006efddfe6006efddfe6006efddfe6006efddfe6006efddfe6006efddfe6006efddfe6006efdcfe6007efcaffc67cffa4cefeefec4148bccb841","1 0.33 011126acca34568cefebaddddefffc9bbaadeffc22213aeffc11102aeffc00002beffc00003befeb00014beedb00124beedb01123adddb11113adddb12112adedb12113aeeeb11124beffc11113addda","2 0.47 148bcdc9514bddeeffc59dda67cfe9bdc6228eebbdc5128eeb566313afe9001117dfd501124cfe810137ced720139dec721029eec521106dfd721111afe9211111bed9666664beedddeed9accccdeed9","3 0.46 15acddca515cffeefec5affb66beeacfe6117deb7983016deb1221128eea11258adfd61139eefd821126abefd60001139efb4431006efdcdb4006efdcfd5017efdafeb67cffb5cffeeffc6149cddca51","4 0.53 01113bdd8111126eff911113aeff911115deee91123addde81127dd9ee8113bea7ef9117ee67ef913bfa26ef927ee606ef92bfd648efb5dffeddeffccdddcdefec344338efa3111117ef91001116dd71","5 0.45 7ccccdddd88eeeeeeee8aeea666653aee8212221add6245421add99ded93bddddeffe9bdd956cffc8983117efd1110117efd3431117efdbca3117efdbdc5127efd9dda67cffb4bdddeffd6148bccca51","6 0.46 159cddc9415cffeeffc5affc66bffacfe7005debdfe6001333dfe6134310dfe9addd93dffeddefe9dffa33affcdfe6006efddfe6006efddfe6006efdcfe7006efcaffb66bffa5cffeeffc5149cddc941","7 0.47 acddddddcabeeeeeeffc466555aefb111102afe9111105cfd6111118eeb311112bee7211115dec5111129fe9310114ced6210016dda3110029dd7211126ceb4111139ee9211114cfe6211105cdb41100","8 0.47 148cddc9414befeeffc59efc65bffabfe8106efcbfe7105efdbfe8106efb6dec77bed849ddbbcea47dec98bee8bfe8217efccfe6005efdcfe6004dfdcfe7105efd9efc77bffb4befeeffc5138bccb941","9 0.46 148cddc9415cefeeffc5aefc66bffbcfe7117efddfe6006efddfe6006efddfe7006efdcfea449efd9effddeffd39deda9efd0134316efd3441006efdadc6117efd9efb67cffb4cffeeffc5149cddc951"],"maxaq":["1 0.41 0001369bb92358bdefec7bdeffffecbeeeeeffec9cb88dffec33213cffec00003cffec00003cffec00003cffec00003cffec00003bffec00003cffec00003cffec00003cffec00003cffec000029cdca","2 0.64 269bccb8415ceeeeeea46dcbacefe9485224bffb1200017ffc0000129eeb011126ced801236beea40137cefc61026bdeb63116bcb843224bcb6212329dda544554ceedcccdcadffffffeebbccccccbb9","3 0.6 37abbba6206ceeefed826bbaadffd7343226dfea000003bfea001126dfe703679ced9305deefe93005cdeeec7202456aefd80000029ffd0000007ffe531113affdbc989befe9ceeeefeea38bddddb730","4 0.72 000007bb6000001bfe7000005efe700002afff700017edff70003ce9ef70019eb6ef7016dd65ef704ce815ef71bfd637ef93efecbdffdbefeeeffffd88888affc8111115ef81000004ee70000004cc70"],"ct":["0 0.7 03ceeeeb302aeffffe91aea6666be9de800019ecde800019ecde800019ecde800019ecde800019ecde800019ecde800019ecde800019ecde800019ecde800019ecaea5566be92afffffe9204ceeeeb30","1 0.67 015bed600016ceee60006deeee60008eb9ee60007836ee60002205ee60000005ee60000005ee60000005ee60000005ee60000005ee60000005ee60000005ee60005669ee9665dffeeefffeceeeeeeeed","2 0.68 03beeeeb3029effffe92aec7667de9deb1002becbda1002bec3320002bec0000017deb000005ced500015dec400004ced610004ced610003bee710003bed810000aeec866665deeffffffdceeeeeeeec","3 0.68 02aeeeea2018effffe818ec7666cd8beb2001bebaca2002bec2320001bec0001445ce90004deeeb30004ceeec60001445aec23200018edbc710017edde910018eebeb6556aeb3aefeffeb304ceeeec40","4 0.79 000019ee6000003dee6000019eee600004deee60001aeade60005dd5ce6001be82ce6005ed42ce602be702ce606ec202ce60cea657de95deeeeeeeeddeeeeeeeec444446de84000002ce60000002ce60","5 0.69 beeeeeeed8ceefffffe9cec9999996cea3111111cea2000000ceb5333310ceeeeeec50cfeffffea34444446beb0000002aed2210002aed9a71002aeddea2002aedaec7667cea3aeeeeeeb305ceeeec50","6 0.64 04ceeeec402bffffffb2ce844448ecee500006eeee500004bbee50000122eecbbbb920eeffeffe81eea7777aeaee500005eeee500005eeee500005eeee600005eece844448ec2beeeeffb304ceeeec40","7 0.68 ceeeeeeeecdfffffffed899999aeec1111116ee9000001aec4000005de9100001aed4000003dea2000019ed5000004ceb2000018ee6000003ceb3000018ee6100002ced2000007ee8000002aec400000","8 0.72 019eeeea1017effffe716ed6556de69ec1001ce99ec1001cea9ec1001cea7ed5555de72beeeeeeb24deeeeeed4aea4444aeade800008edde800008edde800008edaea6555aea2aeffffea203ceeeec30","9 0.68 03ceeeec302aefffffa2bfb6666bebde900009edde900009eddf900009fddf900009fdbfc6666cfd2afeefeffd03beeedefd0012222afd77500009eddfa00009edbfb6666beb2bffffffa203ceeeec40"],"ctq":["1 0.65 015bdd600026ceed50007ceded60009daaee60008837ee60002116ee60000016ee60000016ee60000016ee60000016ee60000016ee60000016ee60000006ee50006779ee9776eeeeeeeffddeeeeeeeec","2 0.66 03ceeed92039fffffe62aeb8778cc7de71002aebcd61002aeb3320003aeb0000017dea000014ceb500007ceb200014ceb500005bec410014ceb500004aec510000beec767775efeeeefffcdeeeeeeeeb","3 0.66 13ceeeda2049effffe72adb8778cc7dd72002aebbc62002aeb3320002aeb0001556bd90004dddeb40004deeec50001555aea33100017eccd400017edde400007ecbe97777aea5bfffffea315deeeec31","4 0.79 000007ee6000002cff6000007eee600003ddef600007ebce60003cd5be60019e81be6003cd41be601ae801be504ed301be50aeb445ce84cfeeeeeeecbeeeeeeeec455556ce94000001be60000001be60"]}
 SAB=Object.fromEntries(Object.entries(VZ).map(([k,V])=>[k,V.map(r=>{const[c,p,t]=r.split(' '),A=Float32Array.from(t,x=>parseInt(x,16)/15);A.p=+p;return[c,A]})]))
 // prohlížeč snímá jen tu část přehrávače, která je v okně: doplní se na celý obraz 16:9, chybějící kus zůstane prázdný.
 // Vrací rozměr plátna a odkud kam je obraz na výšku vidět (0 horní okraj, 1 spodní)
 function platno(v,el,c){const r=el.getBoundingClientRect(),l=Math.max(0,r.left),k=v.videoWidth/(Math.min(document.documentElement.clientWidth,r.right)-l)
  // přehrávač nemusí mít poměr 16:9, obraz je pak uprostřed
  const sw=Math.min(r.width,r.height*16/9),sh=sw*9/16,x=l-r.left-(r.width-sw)/2,y=Math.max(0,-r.top)-(r.height-sh)/2;c.width=Math.round(sw*k);c.height=Math.round(sh*k)
  c.getContext('2d',{willReadFrequently:true}).drawImage(v,x*k,y*k);return{od:y/sh,do:y/sh+v.videoHeight/k/sh,sw:c.width,sh:c.height}}
 // Při time-outu grafika místo hodin zápasu odpočítává čas do pokračování. Vrací true, když přečtený čas q, z není čas zápasu.
 // s.over je poslední čas zápasu, A akce z dat, sedi říká, že skóre v obraze odpovídá datům v tom čase
 function odpocet(s,q,z,n,A,zive,sedi){if(!A.length)return false
  const u=DEJE.uplynulo(q,z),data=A.reduce((m,e)=>Math.max(m,DEJE.uplynulo(e[0],e[1])),0),v=s.over;let o=s.odp
  if(o){const [,z0]=v;if(z!==o.z)o.stoji=n
   const skok=Math.abs(z-o.z+(n-o.n)/1e3)>3,zpet=z<=z0+1&&z>=z0-6&&(skok||n-o.stoji>1500)
   if(q!==v[0]||z>62||zpet||sedi&&u<=data&&z0>75||n-o.od>9e4&&u<=data+20){s.odp=null;s.min=null;s.over=[q,z,n];return false}
   o.z=z;o.n=n;s.over=[q,z0,n];return true}
  if(v&&v[0]===q){const z0=v[1],skok=z>z0+2||z<z0-(n-v[2])/1e3-3,to=A.some(e=>e[4]==='timeout'&&e[0]===q&&Math.abs(e[1]-z0)<=2)
   if(skok&&z<=62&&(to||zive&&u>data+20)&&!(sedi&&u<=data&&z0>75)){s.odp={od:n,z,n,stoji:n};s.over=[q,z0,n];return true}
   // po konci čtvrtiny běží odpočet přestávky
   if(z0<=3&&z>z0+2&&!sedi)return true}
  // obraz je za daty pozadu, daleko před nimi být nemůže
  return zive&&u>data+90}
 return{precti,platno,odpocet}})()
