// Perspective scene in metres. The backdrop is a static illustration.
// Camera, wings, wavefronts and roost use world coordinates. Foreground foliage uses parallax.
'use strict'
;(()=>{
 const canvas=$('sky'),box=$('viewport'),g=canvas.getContext('2d')
 const pi=Math.PI,{sin,cos,min,max}=Math,leaf=[2.2,.08,-.7]
 const sum=(a,b)=>a.map((v,i)=>v+b[i]),sub=(a,b)=>a.map((v,i)=>v-b[i])
 const mul=(a,k)=>a.map(v=>v*k),dot=(a,b)=>a.reduce((v,u,i)=>v+u*b[i],0)
 const cross=([a,b,c],[x,y,z])=>[b*z-c*y,c*x-a*z,a*y-b*x]
 const unit=v=>mul(v,1/(Math.hypot(...v)||1))
 const clamp=(n,a,b)=>min(b,max(a,n))
 let w,h,Y=0,X=0,eye,forward,right,up,focal,rafId,run=null,ms=0,drag,yes=true
 let seed=27
 const rng=()=>((seed=Math.imul(1664525,seed)+1013904223>>>0)/4294967296)
 const stars=Array.from({length:150},()=>[(rng()-.5)*16,(rng()-.5)*7,3-rng()*11,rng()*6])
 function size(){
  w=canvas.clientWidth;h=canvas.clientHeight
  const scale=min(window.devicePixelRatio||1,2)
  canvas.width=Math.round(w*scale);canvas.height=Math.round(h*scale)
  g.setTransform(scale,0,0,scale,0,0)
 }
 function camera(q,t){
  const view=$('view').selectedIndex
  const middle=view===1?q:view===2?[.1,.3,.1]:[0,.12,0]
  const r=view===1?2.94:view===2?4.85:6.8
  const direction=sub(path(t+.001),path(t-.001))
  const turn=Math.atan2(direction[0],direction[2])
  const angle=Y+(view===1?turn-.68:(view===2?1.17:.18)+.27*(t-.5))
  eye=sum(middle,[r*sin(angle),r*(X+.12),r*cos(angle)])
  forward=unit(sub(middle,eye));right=unit(cross(forward,[0,1,0]));up=cross(right,forward)
  focal=min(1.07*w,1.65*h)
 }
 function project(q){
  const v=sub(q,eye),z=dot(v,forward)
  if(z<.1)return [-9999,-9999,-1]
  return [w/2+dot(v,right)*focal/z,h*.49-dot(v,up)*focal/z,focal/z]
 }
 function shape(points,fill,line,width=1){
  const list=points.map(project);if(list.some(p=>p[2]<=0))return
  g.beginPath()
  list.forEach(([x,y],i)=>i?g.lineTo(x,y):g.moveTo(x,y))
  if(fill){g.closePath();g.fillStyle=fill;g.fill()}
  if(line){g.strokeStyle=line;g.lineWidth=width;g.stroke()}
 }
 function dot3(q,r,c){
  const [x,y,k]=project(q);if(k<0)return
  g.beginPath();g.fillStyle=c;g.arc(x,y,max(.6,k*r),0,2*pi);g.fill()
 }
 // Radial shading for the projected fur and eyes. The light falls from above.
 function round(q,r,colors){
  const [x,y,k]=project(q);if(k<=0||k*r<.1)return
  const d=k*r,paint=g.createRadialGradient(x-.32*d,y-.5*d,.03*d,x,y,d)
  colors.forEach((c,i)=>paint.addColorStop(i/(colors.length-1),c))
  dot3(q,r,paint)
 }
 function wash(points,colors){
  const a=project(points[0]),b=project(points[1])
  const grad=g.createLinearGradient(a[0],a[1],b[0],b[1])
  colors.forEach((c,i)=>grad.addColorStop(i/(colors.length-1),c))
  return grad
 }
 function orbit(q,r,c){
  if(r<.01||r>4.9)return
  g.globalAlpha=.82*(1-r/4.9)
  for(const [a,b] of [[[0,1,0],[1,0,0]],[[0,0,1],[1,0,0]],[right,up]]){
   const ring=Array.from({length:65},(_,i)=>sum(q,sum(mul(a,r*cos(pi*i/32)),mul(b,r*sin(pi*i/32)))))
   shape(ring,null,c,1.35)
   g.globalAlpha*=.74
  }
  g.globalAlpha=1
 }
 function fronds(t){
  for(const side of [-1,1]){
   g.save();g.translate(side<0?-.04*w:w*1.04,h*1.03);g.scale(-side,1)
   const scale=min(w*.0028,h*.0035);g.scale(scale,scale)
   for(let j=0;j<5;j++){
    g.save()
    g.rotate(-1.28+j*.275+.07*side+.016*sin(j+t*5)+.045*Y*side)
    const r=[127,109,139,114,89][j],half=r*.091
    const tone=g.createLinearGradient(0,-half,0,half*1.5)
    tone.addColorStop(0,'#255748');tone.addColorStop(.5,'#092e2b');tone.addColorStop(1,'#021617')
    g.fillStyle=tone;g.beginPath();g.moveTo(0,0)
    g.bezierCurveTo(.48*r,-half*2.8,.79*r,-half,r,half*.45)
    g.quadraticCurveTo(.75*r,-half*.05,.47*r,half*.7)
    g.quadraticCurveTo(.26*r,half*1.25,0,0);g.fill()
    g.strokeStyle='#85ad7444';g.lineWidth=.78;g.beginPath();g.moveTo(0,0)
    g.quadraticCurveTo(.61*r,-half*.94,r,half*.45);g.stroke()
    g.restore()
   }
   g.restore()
  }
 }
 function roll(){
  const at=(a,l)=>sum(leaf,[(.16+l*.033)*cos(a)+.105*l,l+.55*sin(a)*max(0,l+.12),(.15+l*.032)*sin(a)])
  for(const [dir,base] of [[1,-.96],[-1,-1.36],[1,-2]]){
   const p=at(dir===1?0:pi,base)
   p[0]-=dir*.044
   const blade=(t,edge)=>sum(p,[dir*t*(1.4+base*.1),(.97*t-.67*t*t)+edge*.2*sin(t*pi),.31*t+edge*.16*sin(t*pi)])
   const vein=Array.from({length:19},(_,i)=>blade(i/18,0))
   for(const k of [1,-1]){
    const face=[...vein,...vein.map((_,i)=>blade((18-i)/18,k))]
    shape(face,wash([vein[0],vein.at(-1)],k>0?['#335922','#426f2f','#205839','#71a342']:['#15391e','#18472a','#173931']),'#70ab6955',.65)
    for(let i=1;i<16;i++)shape([vein[i],blade((i+2)/18,k)],null,'#b0df7044',.5)
   }
   shape(vein,null,'#caf179a8',.9)
  }
  const roof=[]
  for(let i=0;i<20;i++){
   const a=i*pi/10,b=a+pi/10
   const side=[at(a,-3.5),at(a,0),at(b,0),at(b,-3.5)]
   roof.push([dot(sub(side[0],eye),forward),side,'hsl('+(139+i/2)+' 58% '+(18+11*cos(a-.9))+'%)'])
  }
  roof.sort((a,b)=>b[0]-a[0]).forEach(([,s,c])=>shape(s,c,c,.7))
  const rim=Array.from({length:41},(_,j)=>at(j*pi/20,0))
  shape(rim,'#041511','#b9eb80',1.5)
  shape([at(3,0),sum(leaf,[-.115,.22,-.05]),at(4.5,0)],'#649637','#a5d682')
  shape([at(1,0),at(.15,0),at(.15,-1.05)],'#6eab4266','#a1cf7744')
  for(let j=0;j<9;j++){
   const a=j*pi/5
   shape(Array.from({length:10},(_,i)=>at(a+.03*i,-i*.27)),null,'#98b9524d',.7)
  }
  const face=sum(leaf,mul(up,.02))
  for(const s of [-1,1]){
   const ear=sum(face,mul(right,s*.036))
   const high=sum(ear,mul(up,.06))
   const shell=Array.from({length:25},(_,i)=>{
    const a=i*pi/12
    return sum(high,sum(mul(right,.022*cos(a)+s*.012*sin(a)),mul(up,.038*sin(a))))
   })
   shape(shell,wash([shell[6],shell[18]],['#d5965b','#875035','#271514']),'#d19960',1)
   shape(shell.map(p=>sum(mul(p,.69),mul(high,.31))),'#49241c')
  }
  round(face,.067,['#cd9450','#603721','#2a1713'])
  for(const s of [-1,1]){
   const a=sum(sum(face,mul(right,s*.031)),mul(up,.008))
   dot3(a,.011,'#040608');dot3(sum(a,mul(up,.004)),.004,'#ffeecc')
  }
  const snout=sum(face,mul(up,-.018))
  round(snout,.026,['#b37953','#532d1e','#2c1d19'])
  round(sum(snout,mul(up,.005)),.014,['#7d4c3e','#30201c'])
  for(const s of [-1,1])dot3(sum(sum(snout,mul(up,.007)),mul(right,s*.006)),.0034,'#160e0d')
 }
 const path=t=>[-1.82+3.03*t,.12+.47*(1-cos(2*pi*t))*.5+.09*sin(t*pi)**2,.52+1.46*sin(t*pi*1.4)]
 function bat(t){
  const q=path(t),dir=unit(sub(path(t+.002),path(t-.002)))
  const flat=unit(cross([0,1,0],dir)),vert=unit(cross(dir,flat)),roll=-.17-.4*sin(t*pi)
  const lateral=sum(mul(flat,cos(roll)),mul(vert,sin(roll))),v=cross(dir,lateral)
  const at=(x,y,z)=>sum(q,mul(sum(mul(lateral,x),sum(mul(v,y),mul(dir,z))),1.19))
  const beat=t*2*pi*4.3+.54,fold=(1-cos(beat))*.5
  const wing=s=>{
   const theta=.74*sin(beat)+.10,pitch=1.03*sin(beat-.68)-.10
   const elbow=[.19*cos(theta),.19*sin(theta),-.06]
   const wrist=[elbow[0]+.18*cos(theta+.23),elbow[1]+.18*sin(theta+.23),.095]
   const finger=(len,offset,back)=>at(s*(wrist[0]+len*cos(pitch+offset)*(1-.24*fold)),wrist[1]+len*sin(pitch+offset),wrist[2]-back)
   const e=at(s*elbow[0],elbow[1],elbow[2]),hand=at(s*wrist[0],wrist[1],wrist[2])
   const root=at(s*.043,0,.073),foot=at(s*.054,-.056,-.17)
   const digit=[finger(.37,0,.10),finger(.29,-.14,.263),finger(.14,-.26,.346),finger(-.044,-.34,.36),foot]
   shape([root,e,hand],'#392322','#e6ba85',1)
   shape([root,foot,e],'#210f14')
   for(let j=0;j<4;j++){
    const a=digit[j],b=digit[j+1]
    const membrane=Array.from({length:9},(_,i)=>{
     const d=i/8
     return sum(mul(sum(mul(a,1-d),mul(b,d)),1-.13*sin(pi*d)),mul(hand,.13*sin(pi*d)))
    })
    const sheen=.5+.4*sin(beat+s*.47+j*.2)
    const light='rgba('+Math.round(138+55*sheen)+','+Math.round(62+44*sheen)+',45,.89)'
    const silk=wash([hand,a],['#291c1c','#512f25',light,'#602e20ee'])
    shape([hand,...membrane],silk,'#e8bb8c88',.72)
    if(project(hand)[2]>170){
     for(let k=0;k<7;k++){
      const edge=membrane[k+1]
      const start=sum(mul(hand,.75),mul(edge,.25))
      const joint=sum(mul(start,.35),mul(edge,.65))
      shape([start,joint,edge],null,k%2?'#ffc38157':'#1a0d145c',.55)
      shape([joint,membrane[k]],null,'#ffe1a632',.45)
     }
    }
    shape([hand,a],null,'#241116',max(.9,project(a)[2]*.006))
    shape([hand,a],null,'#d7986599',.62)
   }
   shape([e,foot,hand],'#321d21','#b6765566')
   shape([root,e,hand,digit[0]],null,'#402326',max(2,project(e)[2]*.017))
   shape([root,e,hand,digit[0]],null,'#ffc785',max(1,project(e)[2]*.006))
   round(hand,.012,['#d1a472','#331917'])
  }
  const side=dot(lateral,sub(eye,q))>0?1:-1
  wing(-side)
  const looking=dot(unit(sub(eye,q)),dir)
  function head(){
   for(const s of [-side,side]){
    const start=at(s*.059,.033,.119)
    const ear=Array.from({length:23},(_,i)=>{
     const u=i*pi/11
     return at(s*(.051+.036*cos(u)+.014*sin(u)),.078+.063*sin(u),.125+.018*cos(u)-.016*sin(u))
    })
    shape(ear,wash([ear[16],ear[5]],['#32181a','#77382b','#d39157']),'#f8b777',.95)
    shape(ear.map(x=>sum(mul(x,.75),mul(start,.25))),'#48211ed9','#c48556',.55)
   }
   const center=at(0,.009,.141)
   round(center,.09,['#e5af73','#845334','#41251c','#28181b'])
   fur(center,.084,116)
   for(const s of [-1,1]){
    if(dot(unit(sub(eye,q)),sum(mul(lateral,s*.8),mul(dir,.73)))<-.02)continue
    const a=at(s*.046,.023,.195)
    round(a,.023,['#a7714a','#27140e','#23130f'])
    round(a,.0158,['#814b2d','#0b090b','#040509'])
    dot3(sum(sum(a,mul(right,-.004)),mul(up,.006)),.0045,'#fff9e0')
   }
   if(looking>-.28){
    round(at(0,-.019,.203),.043,['#c99463','#7a4734','#321d1d'])
    const nose=at(0,-.009,.236)
    round(nose,.022,['#995f53','#43241f','#251516'])
    for(const s of [-1,1])dot3(at(s*.009,-.009,.249),.005,'#171014')
   }
  }
  function fur(q,r,count){
   const [x,y,k]=project(q)
   if(k*r<5)return
   for(let i=0;i<count;i++){
    const a=i*2.39996,b=r*k*Math.sqrt((i+.5)/count),dx=b*cos(a),dy=b*sin(a)
    g.beginPath();g.moveTo(x+dx*.85,y+dy*.85)
    g.lineTo(x+dx*1.065,y+dy*1.065+.5)
    g.strokeStyle=i%3?'#e7a76254':'#2b150e91';g.lineWidth=.72;g.stroke()
   }
  }
  if(looking<0)head()
  const spine=Array.from({length:23},(_,i)=>at(0,-.006,(i-11)*.012))
  const cover=[...spine.map((p,i)=>sum(p,mul(up,(.064+.038*cos((i-11)*.145))))),...spine.map((p,i)=>sum(p,mul(up,-(.064+.038*cos((i-11)*.145))))).reverse()]
  const chest=wash([cover[11],cover[34]],['#b58353','#694128','#4e2f22','#281918'])
  shape(cover,chest)
  for(let i=0;i<spine.length;i++){
   const j=looking>0?i:22-i,center=spine[j],r=.064+.038*cos((j-11)*.145)
   dot3(center,r,chest)
  }
  for(let i=0;i<spine.length;i+=2)fur(spine[i],.064+.038*cos((i-11)*.145),64)
  wing(side)
  if(looking>=0)head()
 }
 function draw(){
  if(!w||!h)return
  const delay=model?.delay||178,t=clamp(ms/(delay+150),0,1),q=path(t)
  camera(q,t)
  g.clearRect(0,0,w,h)
  const fade=g.createLinearGradient(0,0,0,h)
  fade.addColorStop(0,'#01151a77');fade.addColorStop(.42,'#06233905');fade.addColorStop(1,'#011318dd')
  g.fillStyle=fade;g.fillRect(0,0,w,h)
  for(const [x,y,z,r] of stars){
   const a=.45+.36*sin(t*11+r)
   const pos=[x+.08*sin(t*4+r),y+.12*cos(t*3+r),z],scale=project(pos)[2]
   if(scale>0)dot3(pos,min(.012,2.6/scale),'rgba(255,222,125,'+a+')')
  }
  fronds(t)
  const seeLeaf=dot(sub(leaf,eye),forward)>1.12
  if(seeLeaf)roll()
  if(run){
   for(let j=0;j<7;j++)orbit(path(j*.017),.343*(ms-j*5.75),'#ffbc5c')
   if(yes&&seeLeaf)for(const p of model.pulses)orbit(leaf,.343*(ms-delay-p[0]),'#7ffbd5')
  }
  const trail=Array.from({length:38},(_,j)=>path(t-j*.003)).reverse()
  shape(trail,null,'#ffdc8b70',1.4);bat(t)
  function mark(pos,name,color,dy){
   const [x,y,k]=project(pos)
   if(k<0)return
   g.font='600 11px system-ui';g.textAlign='center';g.fillStyle=color
   const py=clamp(y+dy,64,h-54),px=clamp(x,52,w-52)
   if(x<-8||x>w+8)return
   g.shadowColor='#000';g.shadowBlur=8;g.fillText(I18N.t(name),px,py);g.shadowBlur=0
  }
  if($('view').selectedIndex!==1)mark(q,'IN FLIGHT','#ffda90',-max(44,project(q)[2]*.81))
  if(seeLeaf&&$('view').selectedIndex!==1)mark(leaf,'ROOST','#a1ffda',max(37,project(leaf)[2]*.28))
  set('clock',Math.round(ms)+' ms')
  if(run){
   const playing=ms>=delay
   const count=model.pulses.filter(a=>ms>=delay+a[0]).length
   set('flightStage',ms<36?'Inquiry':!playing?'Listening…':yes?'Reply · '+count+' / '+model.pulses.length:'No response')
   if(run.pan){
    const x=project(playing?leaf:q)[0]
    run.pan.pan.setTargetAtTime(clamp((x/w-.5)*1.9,-.92,.92),ac.currentTime,.025)
   }
  }
 }
 function frame(){
  if(!run)return
  ms=clamp((ac.currentTime-run.begin)*50,0,model.delay+150)
  draw();rafId=requestAnimationFrame(frame)
 }
 function finish(){
  if(!run)return
  const active=run;run=null;cancelAnimationFrame(rafId)
  active.voice.onended=null;active.voice.stop();active.voice.disconnect();active.pan?.disconnect()
  if(active.bed){active.bed.stop();active.bed.disconnect()}
  set('fly','Fly again');set('flightStage',ms>model.delay+140?'Flight complete':'Flight stopped')
  draw()
 }
 window.stopFlight=finish
 function ambience(length){
  const n=Math.round(length*24000),buf=ac.createBuffer(2,n,24000)
  for(let k=0;k<2;k++){
   const a=buf.getChannelData(k);let wind=0,prev=0
   for(let i=0;i<n;i++){
    const t=i/24000,z=Math.random()-.5;wind=.975*wind+.025*z
    const chirp=max(0,sin(4.47*t+k*2.3))**12*max(0,sin(134*t))**2*sin(2*pi*(3910+140*k)*t)
    a[i]=(.075*wind+.0014*(z-prev)+.003*chirp)*min(1,t*3,(length-t)*3)
    prev=z
   }
  }
  const a=ac.createBufferSource();a.buffer=buf;a.connect(ac.destination);return a
 }
 let ticket=0
 async function fly(row){
  stop();const tag=++ticket
  if(!box.classList.contains('wide')){
   const bounds=box.getBoundingClientRect()
   if(bounds.top<64||bounds.bottom>window.innerHeight-60)box.parentElement.scrollIntoView({block:'center',behavior:'instant'})
  }
  const mode=$('scenario').value,rows=experiments.roost.rows
  if(!row&&mode==='random')row=rows[Math.floor(Math.random()*rows.length)]
  yes=row?row[5]>0:mode!=='quiet'
  const copy=signal.slice()
  if(!yes)copy.fill(0,Math.round(model.delay*960))
  set('flightNote',(row?'Field trial on '+row[0]+' · '+row[4]+' inquiry and '+row[5]+' response calls. Illustrating only whether a reply occurred. ':'')+(yes?'Studio reply at '+model.delay+' ms. ':'Silent roost. ')+'Flight and ambience are simulated. Sound is slowed 20×.')
  try{
   ac??=new AudioContext();await ac.resume()
   if(tag!==ticket)return
   const buf=ac.createBuffer(1,copy.length,48000);buf.copyToChannel(copy,0)
   const voice=ac.createBufferSource(),pan=ac.createStereoPanner?.()
   voice.buffer=buf
   if(pan){voice.connect(pan);pan.connect(ac.destination)}else voice.connect(ac.destination)
   const begin=ac.currentTime+.04,bed=ambience(buf.duration)
   run={voice,begin,pan,bed};bed.start(begin);voice.start(begin)
   voice.onended=()=>{ms=model.delay+150;finish()}
   set('fly','Stop flight');frame()
  }catch{finish();set('flightNote','Sound unavailable. Use a browser with audio enabled.')}
 }
 function boot(){
  size();draw()
  window.runFlight=fly;$('fly').disabled=false
  $('fly').onclick=()=>run?finish():fly()
  const defaultNote=$('flightNote').innerHTML
  $('scenario').onchange=()=>{
   finish();ms=0;draw();set('flightStage','Ready to fly');set('fly','Start flight')
   if($('scenario').value==='quiet')set('flightNote','The flying bat calls and the leaf stays silent. Flight and ambience are simulated. Sound is slowed 20×.')
   else $('flightNote').innerHTML=defaultNote
  }
  function orient(delta=0){Y=clamp(Y+delta,-1.25,1.25);draw()}
  $('view').onchange=()=>{Y=X=0;draw()}
  $('panL').onclick=()=>orient(-.22);$('panR').onclick=()=>orient(.22)
  canvas.onpointerdown=e=>{drag=[e.clientX,e.clientY,Y,X];canvas.setPointerCapture?.(e.pointerId)}
  canvas.onpointermove=e=>{
   if(!drag)return
   Y=drag[2]+(drag[0]-e.clientX)/w*2.6;X=clamp(drag[3]+(e.clientY-drag[1])/h,-.38,.48);orient()
  }
  canvas.onpointerup=canvas.onpointercancel=()=>drag=null
  function expand(on){
   box.classList.toggle('wide',on);document.body.classList.toggle('full',on)
   $('wide').setAttribute('aria-pressed',String(on));set('wide',on?'Exit':'Expand')
   size();draw()
  }
  $('wide').onclick=()=>expand(!box.classList.contains('wide'))
  document.addEventListener('keydown',e=>{if(e.key==='Escape'&&box.classList.contains('wide'))expand(false)})
  const resize=()=>{size();draw()}
  if(window.ResizeObserver)new ResizeObserver(resize).observe(canvas)
  else window.addEventListener('resize',resize)
  document.addEventListener('visibilitychange',()=>{if(document.hidden)finish()})
 }
 if(window.readyLab)boot();else window.addEventListener('labready',boot,{once:true})
})()
