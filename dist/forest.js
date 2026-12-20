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
  const r=view===1?2.35:view===2?4.85:6.8
  const angle=Y+(view===1?-.85:view===2?1.17:.18)+.27*(t-.5)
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
   const blade=(t,edge)=>sum(p,[dir*t*(1.4+base*.1),(.97*t-.67*t*t)+edge*.2*sin(t*pi),.31*t+edge*.16*sin(t*pi)])
   const vein=Array.from({length:19},(_,i)=>blade(i/18,0))
   for(const k of [1,-1])shape([...vein,...vein.map((_,i)=>blade((18-i)/18,k))],k>0?'#357242':'#144d34','#70ab6955',.65)
   shape(vein,null,'#a0ce7477',1)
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
  dot3(leaf,.061,'#68452b');dot3(sum(leaf,[.025,.02,.04]),.012,'#ffebd0')
 }
 const path=t=>[-1.82+3.03*t,.12+.47*(1-cos(2*pi*t))*.5+.09*sin(t*pi)**2,.52+1.46*sin(t*pi*1.4)]
 function bat(t){
  const q=path(t),dir=unit(sub(path(t+.002),path(t-.002)))
  const flat=unit(cross([0,1,0],dir)),vert=unit(cross(dir,flat)),roll=-.17-.4*sin(t*pi)
  const lateral=sum(mul(flat,cos(roll)),mul(vert,sin(roll))),v=cross(dir,lateral)
  const at=(x,y,z)=>sum(q,mul(sum(mul(lateral,x),sum(mul(v,y),mul(dir,z))),1.19))
  const beat=t*2*pi*4.3+.54,fold=(1-cos(beat))*.5
  const wing=s=>{
   const theta=.86*sin(beat)+.10,pitch=.94*sin(beat-.68)-.10
   const elbow=[.19*cos(theta),.19*sin(theta),-.06]
   const wrist=[elbow[0]+.18*cos(theta+.23),elbow[1]+.18*sin(theta+.23),.095]
   const finger=(len,offset,back)=>at(s*(wrist[0]+len*cos(pitch+offset)*(1-.24*fold)),wrist[1]+len*sin(pitch+offset),wrist[2]-back)
   const e=at(s*elbow[0],elbow[1],elbow[2]),hand=at(s*wrist[0],wrist[1],wrist[2])
   const root=at(s*.043,0,.073),foot=at(s*.054,-.056,-.17)
   const digit=[finger(.35,0,.105),finger(.255,-.16,.224),finger(.135,-.3,.30),finger(-.055,-.28,.352),foot]
   shape([root,e,hand],'#392322','#e6ba85',1)
   shape([root,foot,e],'#210f14')
   for(let j=0;j<4;j++){
    const a=digit[j],b=digit[j+1]
    const membrane=Array.from({length:9},(_,i)=>{
     const d=i/8
     return sum(mul(sum(mul(a,1-d),mul(b,d)),1-.13*sin(pi*d)),mul(hand,.13*sin(pi*d)))
    })
    shape([hand,...membrane],j%2?'#814431ec':'#60302bf2','#e8bb8c99',.8)
    shape([hand,a],null,'#1c1821',1.15)
   }
   shape([e,foot,hand],'#321d21','#b6765566')
   shape([root,e,hand,digit[0]],null,'#fac184',1.08)
  }
  const side=dot(lateral,sub(eye,q))>0?1:-1
  wing(-side)
  for(let j=-7;j<=6;j++)dot3(at(0,-.016, .019*j),.057+.021*cos(j*.26),'#3a251f')
  wing(side)
  dot3(at(0,.004,.143),.08,'#d08e54')
  dot3(at(0,-.007,.16),.074,'#794228')
  dot3(at(0,-.029,.18),.058,'#a46034')
  for(const s of [-1,1]){
   shape([at(s*.075,.025,.11),at(s*.072,.13,.108),at(s*.012,.06,.18)],'#60341f','#f2b47a')
   dot3(at(s*.044,.026,.207),.016,'#010510')
   dot3(at(s*.045,.031,.215),.005,'#fff')
  }
  dot3(at(0,-.021,.214),.032,'#523025')
  dot3(at(0,-.015,.24),.012,'#221812')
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
   dot3([x+.08*sin(t*4+r),y+.12*cos(t*3+r),z],.012,'rgba(255,222,125,'+a+')')
  }
  fronds(t);roll()
  if(run){
   for(let j=0;j<7;j++)orbit(path(j*.017),.343*(ms-j*5.75),'#ffbc5c')
   if(yes)for(const p of model.pulses)orbit(leaf,.343*(ms-delay-p[0]),'#7ffbd5')
  }
  const trail=Array.from({length:38},(_,j)=>path(t-j*.003)).reverse()
  shape(trail,null,'#ffdc8b70',1.4);bat(t)
  function mark(pos,name,color,dy){
   const [x,y,k]=project(pos)
   if(k<0)return
   g.font='600 11px system-ui';g.textAlign='center';g.fillStyle=color
   const py=clamp(y+dy,64,h-54),px=clamp(x,52,w-52)
   if(x<-8||x>w+8)return
   g.shadowColor='#000';g.shadowBlur=8;g.fillText(name,px,py);g.shadowBlur=0
  }
  mark(q,'IN FLIGHT','#ffda90',-max(32,min(65,w*.08)))
  mark(leaf,'ROOST','#a1ffda',37)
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
  $('scenario').onchange=()=>{finish();ms=0;draw();set('flightStage','Ready to fly');set('fly','Start flight')}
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
