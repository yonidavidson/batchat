'use strict'
// First-person projection and monostatic returns, in metres. Obstacles are cylinders.
;(()=>{
const {sin,cos,hypot,atan2,PI}=Math
const rad=PI/180,sub=(a,b)=>atan2(sin(a-b),cos(a-b))
const rnd=SoundLab.rng(614)
const trees=[[0,5.36,.36],[-3.2,7,.52],[2.3,9,.46],[-.7,12,.45],[1.4,16,.32],[-2,18,.6],[0,21,.55],[3,22,.45]]
for(let z=-8;z<34;z+=1.9)for(const k of [-1,1])trees.push([k*(4.7+2*rnd()),z+rnd(),.27+.48*rnd()])
const grains=Array.from({length:680},()=>[(rnd()-.5)*22,rnd()*45-10,rnd()*.38,1+rnd()*1.5])
const eye=$('vista'),{he}=I18N,label=(a,b)=>he?b:a
let x=0,z=0,yaw=0,game=true,anim,nodes=[],timer,last=[],stamp=null,box
function locate(){
 return trees.map(([u,v,r])=>({d:hypot(u-x,v-z)-r,r,a:sub(atan2(u-x,v-z),yaw)})).sort((a,b)=>a.d-b.d)
}
function draw(t=-1){
 const {w,h,ctx:c}=box
 if(!w||!h)return
 const horizon=.44*h,focal=w*.64
 const g=c.createLinearGradient(0,0,0,h)
 g.addColorStop(0,'#000814');g.addColorStop(.43,'#0c303b');g.addColorStop(.55,'#09212e');g.addColorStop(1,'#010d17')
 c.fillStyle=g;c.fillRect(0,0,w,h)
 function project(u,v,y){
  const forward=(u-x)*sin(yaw)+(v-z)*cos(yaw)
  if(forward<.12)return null
  const k=focal/forward
  return [w*.5+((u-x)*cos(yaw)-(v-z)*sin(yaw))*k,horizon+(1.42-y)*k,k]
 }
 const exit=project(0,24,1.42)
 if(exit){
  const [u,v,k]=exit,r=Math.min(w,Math.max(24,k*2.6))
  const halo=c.createRadialGradient(u,v,0,u,v,r)
  halo.addColorStop(0,'#fdd990a6');halo.addColorStop(1,'#e7ab4800');c.fillStyle=halo;c.fillRect(u-r,v-r,2*r,2*r)
  c.fillStyle='#ffdc99';c.fillRect(u-1,v-r*.5,2,r)
 }
 for(const [u,v,y,s] of grains){
  const p=project(u,v,y);if(!p||p[0]<0||p[0]>w||p[1]>h)continue
  const distance=hypot(u-x,v-z)
  c.fillStyle=Math.abs(t*343/20-distance)<.8?'#94ffca':'#64b9be73'
  c.fillRect(p[0],p[1],s,s*.64)
 }
 for(const a of locate().reverse()){
  if(Math.abs(a.a)>1.2)continue
  const k=focal/((a.d+a.r)*cos(a.a)),u=w*.5+Math.tan(a.a)*focal,r=k*a.r,base=horizon+1.42*k
  if(u+r<0||u-r>w)continue
  const hit=last.includes(a.d),at=40*a.d/343
  let glow=hit&&t>=at?Math.max(0,1-(t-at)/1.6):0
  if($('vision').checked)glow=Math.max(glow,.6)
  if(!glow)continue
  c.globalAlpha=glow
  const trunk=c.createLinearGradient(u-r,0,u+r,0)
  trunk.addColorStop(0,'#79ebcf');trunk.addColorStop(.16,'#1b6471');trunk.addColorStop(.7,'#072832');trunk.addColorStop(1,'#2c7775')
  c.fillStyle=trunk;c.beginPath();c.moveTo(u-r*.7,-10);c.lineTo(u+r*.7,-10)
  c.quadraticCurveTo(u+r*.72,base-r*.43,u+r*1.45,base)
  c.quadraticCurveTo(u,base+.42*r,u-r*1.45,base)
  c.quadraticCurveTo(u-r*.76,base-.48*r,u-r*.7,-10);c.fill()
  c.strokeStyle='#c5ffda';c.lineWidth=1
  for(let j=0;j<7;j++){
   const e=base-r*j*.77
   c.beginPath();c.ellipse(u,e,r*(j===0?1.4:.78),Math.max(1,.14*r),0,0,PI*2);c.stroke()
  }
  if(glow>.64&&hit){
   c.font='bold 14px monospace';c.textAlign='center';c.fillStyle='#e6ffeb';c.fillText(a.d.toFixed(1)+' m',u,Math.min(h-92,base+24))
  }
  c.globalAlpha=1
 }
 if(t>=0){
  for(let j=0;j<3;j++){
   const range=t*343/20-j*.55;if(range<.2)continue
   c.strokeStyle='rgba(120,248,213,'+Math.min(1,4/range)+')';c.lineWidth=2
   c.beginPath()
   for(let i=-34;i<=34;i++){
    const a=i*rad
    c.lineTo(w*.5+focal*Math.tan(a),horizon+1.4*focal/(range*cos(a)))
   }
   c.stroke()
  }
 }
 const bearing=sub(atan2(-x,24-z),yaw),u=w/2+SoundLab.limit(bearing,-.73,.73)*w*.55
 c.fillStyle='#ffc778';c.beginPath();c.moveTo(u,64);c.lineTo(u-6,74);c.lineTo(u+6,74);c.closePath();c.fill()
 c.strokeStyle='#abf6deaa';c.beginPath();c.arc(w*.5,horizon,8,0,PI*2);c.stroke()
 if(!game){c.fillStyle='#001522bf';c.fillRect(0,0,w,h);c.fillStyle='#a6f2d2';c.textAlign='center';c.font='26px Georgia';c.fillText(label('You found the clearing','מצאתם את קרחת היער'),w/2,h/2,w-20)}
}
function resize(){box=surface(eye);draw()}
function update(message){
 set('heading',Math.round(yaw/rad)+'°')
 set('progress',Math.max(0,24-z).toFixed(1)+(he?' מ׳':' m'))
 set('range',message||label('Send a pulse to reveal the trees.','שלחו פעימה כדי לגלות את העצים.'))
 draw()
}
function cancel(){
 cancelAnimationFrame(anim);clearTimeout(timer)
 for(const a of nodes){a.stop();a.disconnect()}
 nodes=[];stamp=null
 if($('range').textContent===label('Listening…','מאזינים…'))update()
}
window.endEcho=cancel
function move(turn){
 if(!game)return
 stop();last=[]
 if(turn)yaw=SoundLab.limit(yaw+turn*15*rad,-PI/2,PI/2)
 else{
  for(let i=1;i<=10;i++){
   const nx=x+i*.1*sin(yaw),nz=z+i*.1*cos(yaw)
   if(Math.abs(nx)>4.05||trees.some(([u,v,r])=>hypot(nx-u,nz-v)<r+.28)){
    update(label('Blocked. Turn and send another pulse.','הדרך חסומה. פנו ושלחו עוד פעימה.'));return
   }
  }
  x+=sin(yaw);z+=cos(yaw)
 }
 if(z>=23.98){game=false;update(label('Trail complete. Restart to fly again.','המסלול הושלם. אפשר להתחיל מחדש.'));return}
 update()
}
let ticket=0
async function ping(){
 if(!game)return
 stop();const tag=++ticket
 const hits=locate().filter(a=>Math.abs(a.a)<=34*rad&&a.d<=12).slice(0,4)
 last=hits.map(a=>a.d)
 const a=hits[0],value=a?a.d.toFixed(1)+' m · '+(2000*a.d/343).toFixed(1)+' ms':''
 const side=!a?'':Math.abs(a.a)<.10?label('Ahead','מלפנים'):a.a<0?label('Left','משמאל'):label('Right','מימין')
 const message=a?side+' · '+value:label('No returns within 12 m in this cone.','לא התקבל הד בגזרה הזאת בטווח 12 מטרים.')
 let ready=false
 try{
  ac??=new AudioContext();await ac.resume()
  if(ticket!==tag)return
  const b=ac.createBuffer(1,6240,48000),d=b.getChannelData(0)
  for(let i=0;i<d.length;i++){const t=i/48000;d[i]=.16*sin(2*PI*(3300*t-7500*t*t))*sin(PI*i/d.length)**2}
  const zero=ac.currentTime+.02
  for(const [delay,gain,pan] of [[0,1,0],...hits.map((p,i)=>[40*p.d/343,(.76/(1+.16*p.d))/(1+i*.4),sin(p.a)*1.7])]){
   const v=ac.createBufferSource(),level=ac.createGain(),p=ac.createStereoPanner?.()
   v.buffer=b;level.gain.value=gain;v.connect(level)
   if(p){p.pan.value=pan;level.connect(p);p.connect(ac.destination)}else level.connect(ac.destination)
   nodes.push(v);v.start(zero+delay)
  }
  ready=true
 }catch{}
 if(ticket!==tag)return
 stamp=performance.now()
 set('range',label('Listening…','מאזינים…'))
 timer=setTimeout(()=>set('range',message+(ready?'':label(' · Visual only',' · תצוגה בלבד'))),a?Math.round(a.d*40000/343):1400)
 const step=()=>{
  if(stamp===null)return
  const t=(performance.now()-stamp)/1000
  draw(t);if(t<3.1)anim=requestAnimationFrame(step)
 }
 step()
}
function init(){
 $('turnLeft').onclick=()=>move(-1);$('turnRight').onclick=()=>move(1);$('forward').onclick=()=>move(0)
 $('ping').onclick=ping;$('vision').onchange=()=>draw()
 $('restart').onclick=()=>{stop();x=z=yaw=0;game=true;last=[];update()}
 $('flightPad').onkeydown=e=>{
  if(['ArrowUp','ArrowLeft','ArrowRight',' '].includes(e.key)){
   e.preventDefault()
   if(e.key===' ')ping();else move(e.key==='ArrowLeft'?-1:e.key==='ArrowRight'?1:0)
  }
 }
 window.endEcho=()=>{ticket++;cancel()}
 resize();update()
 window.addEventListener('resize',resize)
}
if(window.readyLab)init();else window.addEventListener('labready',init,{once:true})
})()
