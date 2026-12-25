function buildReply(calls,a,b,w,delay){
 const A=calls[a].pulses,B=calls[b].pulses
 const count=Math.round(A.length+(B.length-A.length)*w)
 function at(p,u){
   const k=u*(p.length-1),i=Math.floor(k)
   return p[i].map((v,j)=>v+(p[Math.min(i+1,p.length-1)][j]-v)*(k-i))
 }
 const pulses=Array.from({length:count},(_,i)=>{
   const u=i/Math.max(1,count-1),p=at(A,u),q=at(B,u)
   return p.map((x,j)=>x+(q[j]-x)*w)
 })
 return {pulses,delay}
}
function synth({pulses,delay}){
 const x=new Float32Array((delay+Math.max(150,Math.ceil(pulses.at(-1)[0]+pulses.at(-1)[1]+2)))*960),tau=2*Math.PI
 const curve=(a,u)=>{let k=u*(a.length-1),i=Math.floor(k);return a[i]+(a[Math.min(i+1,a.length-1)]-a[i])*(k-i)}
 function emit(start,ms,hz,amp,level){
  let j=Math.round(start*960),n=Math.round(ms*960),phase=0
  for(let i=0;i<n;i++){
   const u=i/(n-1),fade=.5-.5*Math.cos(Math.PI*Math.min(1,10*Math.min(u,1-u)))
   phase=(phase+tau*curve(hz,u)/960)%tau
   x[i+j]+=level*fade*curve(amp,u)*Math.sin(phase)
  }
 }
 emit(0,35.82,[39.12,32.4,25.84,21.9,16.53],[.01,.65,1,.63,.01],.34)
 for(const p of pulses)emit(delay+p[0],p[1],p.slice(2,18),p.slice(18),.28)
 return x
}
function features(x,sr){
 const n=x.length
 let mean=0
 for(const v of x)mean+=v/n
 const w=new Float64Array(n)
 let total=0
 for(let i=0;i<n;i++){w[i]=(x[i]-mean)*(.5-.5*Math.cos(i*2*Math.PI/(n-1)));total+=w[i]*w[i]}
 let band=0,peak=0,freq=0
 for(let k=38;k<=85;k++){
  const a=2*Math.PI*k*1000/sr,c=2*Math.cos(a)
  let z=0,y=0
  for(const sample of w){const val=sample+c*z-y;y=z;z=val}
  const p=Math.max(0,2*(z*z+y*y-c*z*y)/(n*total+1e-20))
  band+=p
  if(p>peak){peak=p;freq=k}
 }
 return [band,peak,freq]
}

function analyze(x,sr,fit){
 const {mu,sd,b}=fit
 const max=x.reduce((a,f)=>Math.max(a,Math.abs(f)),0)||1
 const classes=[],n=Math.round(sr/1000)
 let best=0,peak=0
 for(let i=0;i+n<=x.length;i+=n){
  const [band,p,f]=features(x.subarray(i,i+n),sr)
  let energy=0
  for(let j=i;j<i+n;j++)energy+=x[j]*x[j]
  const level=Math.log(Math.max(.00001,Math.sqrt(energy/n)/max))
  const k=Number([band,p,level].reduce((z,f,l)=>z+b[l+1]*(f-mu[l])/sd[l],b[0])>=0)
  classes.push(k)
  if(k&&p>best){best=p;peak=f}
 }
 return {classes,peak}
}
function parseWave(bytes){
 const d=new DataView(bytes),tag=i=>String.fromCharCode(...new Uint8Array(bytes,i,4))
 if(bytes.byteLength<44||tag(0)!=='RIFF'||tag(8)!=='WAVE')throw Error('Choose a PCM WAV file.')
 let sr,channels,offset,size
 for(let i=12;i+8<=bytes.byteLength;){
  const key=tag(i),n=d.getUint32(i+4,true);i+=8
  if(n+i>bytes.byteLength)throw Error('The WAV file is truncated.')
  if(key==='fmt '){
   if(n<16||d.getUint16(i,true)!==1||d.getUint16(i+14,true)!==16)throw Error('Use 16-bit integer PCM.')
   sr=d.getUint32(i+4,true);channels=d.getUint16(i+2,true)
  }
  if(key==='data'){offset=i;size=n}
  i+=n+(n%2)
 }
 if(!(sr>=180000&&sr<=600000))throw Error('This detector requires full-speed ultrasonic audio at 180–600 kHz. A slowed clip or ordinary phone recording will not work.')
 if(!offset||![1,2].includes(channels)||size<channels*sr/500)throw Error('Include at least 1 ms of mono or stereo audio.')
 const n=Math.min(Math.floor(size/channels/2),Math.floor(sr*.35))
 return {sr,x:Float32Array.from({length:n},(_,i)=>d.getInt16(offset+2*i*channels,true)/32768)}
}
function wav(x){
 const bytes=new ArrayBuffer(44+2*x.length),d=new DataView(bytes)
 const tag=(i,v)=>[...v].forEach((s,n)=>d.setUint8(i+n,s.charCodeAt(0)))
 tag(0,'RIFF');d.setUint32(4,bytes.byteLength-8,true);tag(8,'WAVEfmt ');d.setUint32(16,16,true)
 d.setUint16(20,1,true);d.setUint16(22,1,true);d.setUint32(24,48000,true);d.setUint32(28,96000,true)
 d.setUint16(32,2,true);d.setUint16(34,16,true);tag(36,'data');d.setUint32(40,2*x.length,true)
 x.forEach((v,i)=>d.setInt16(44+2*i,Math.round(v*32767),true))
 return bytes
}

// Interface
'use strict'
const $=id=>document.getElementById(id)
const pairs=[[16,9,.4],[17,18,.48],[13,14,.58]]
let calls,results,experiments,scenes,colony,m,ac,source,raf,selected=0,expansion=20,signal,clip,clipRate,model,paintId
const set=(id,s)=>{$(id).textContent=I18N.t(s)}
function select(id,index){[...$(id).children].forEach((btn,i)=>btn.setAttribute('aria-pressed',i===index))}
function stop(){
 window.stopClassifier?.();window.stopNight?.();window.extraStop?.()
 if(source){source.onended=null;source.stop();source.disconnect();source=null}
 cancelAnimationFrame(raf);$('cursor').hidden=true
 $('play').innerHTML='<i class="play"></i>Play exchange'
 $('hear').innerHTML='<i class="play"></i>Hear slowed clip'
}
async function play(data,rate,isClip){
 if(!data)return
 stop()
 try{
  ac??=new AudioContext();await ac.resume()
  const buffer=ac.createBuffer(1,data.length,48000)
  buffer.copyToChannel(data,0)
  if(source)stop()
  const active=ac.createBufferSource()
  source=active;active.buffer=buffer;active.playbackRate.value=rate;active.connect(ac.destination)
  const start=ac.currentTime+.045
  active.onended=()=>{if(active===source){source=null;stop();if(!isClip)set('listenStatus','Exchange complete. Try a different blend or compare the longer reply.')}}
  active.start(start)
  if(isClip){$('hear').innerHTML='<i class="stop"></i>Stop clip';return}
  $('play').innerHTML='<i class="stop"></i>Stop exchange'
  const point=()=>{
   const ms=Math.max(0,(ac.currentTime-start)*50*rate),g=$('spectrum').clientWidth
   $('cursor').hidden=false;$('cursor').style.left=(32+(g-46)*ms/(model.delay+150))+'px'
   const count=model.pulses.filter(p=>ms>=model.delay+p[0]).length
   let msg=ms<36?'Inquiry · falling whistle':ms<model.delay?'Waiting for the reply · '+model.delay+' ms from the start':'Generated reply · syllable '+count+' of '+model.pulses.length
   if($('listenStatus').textContent!==msg)set('listenStatus',msg)
   raf=requestAnimationFrame(point)
  };point()
 }catch(e){stop();set(isClip?'fileStatus':'listenStatus','Audio unavailable. Open in a browser with sound enabled.')}
}
const playMain=()=>play(signal,20/expansion,false)
function refresh(){
 if(!calls)return
 stop()
 const [a,b]=pairs[selected],w=Number($('blend').value)/100,d=Number($('delay').value)
 model=buildReply(calls,a,b,w,d)
 if(m){
   const n=m.generate(a,b,w,d),addr=m.samples()
   signal=new Float32Array(m.memory.buffer,addr,n).slice()
 }else signal=synth(model)
 const r=model.pulses,last=r.at(-1)
 set('blendVal',Math.round(100*w)+'%');set('delayVal',d+' ms')
 set('a','Bat '+calls[a].bat+' · '+calls[a].pulses.length+' syllables')
 set('b','Bat '+calls[b].bat+' · '+calls[b].pulses.length+' syllables')
 set('count','Reply · '+r.length+' syllables')
 set('details','Reply duration '+(last[0]+last[1]).toFixed(1)+' ms. '+(d===178?'Timing matches the field average.':'Timing shifted from the 178 ms average.'))
 set('listenStatus','Ready to play · '+((d+150)*expansion/1000).toFixed(1)+' s at this speed.')
 cancelAnimationFrame(paintId);paintId=requestAnimationFrame(draw)
}
function surface(canvas){
 const scale=Math.min(2,window.devicePixelRatio||1),w=canvas.clientWidth,h=canvas.clientHeight
 canvas.width=Math.round(w*scale);canvas.height=Math.round(h*scale)
 const ctx=canvas.getContext('2d');ctx.scale(scale,scale)
 return {ctx,w,h}
}
function draw(){
 if(!model)return
 const {ctx:c,w,h}=surface($('spectrum')),width=w-46,height=h-35
 const x=t=>32+width*t/(model.delay+150),y=f=>10+height*(1-f/90)
 c.lineWidth=1;c.font='12px monospace';c.textAlign='right';c.fillStyle='#93acb8';c.strokeStyle='#15303e'
 for(let k=0;k<=80;k+=20){c.fillText(k,26,y(k)+4);c.beginPath();c.moveTo(32,y(k));c.lineTo(w-14,y(k));c.stroke()}
 c.textAlign='center'
 for(let k=0;k<=model.delay+150;k+=width>480?50:100){c.fillText(k,x(k),h-4);c.beginPath();c.moveTo(x(k),y(0));c.lineTo(x(k),y(90));c.stroke()}
 const mark=x(model.delay)
 c.setLineDash([3,4]);c.strokeStyle='#7eb6b4';c.beginPath();c.moveTo(mark,y(90));c.lineTo(mark,y(0));c.stroke();c.setLineDash([])
 c.textAlign='right';c.fillStyle='#bddbd9';c.fillText(model.delay+' ms',mark-7,y(79))
 // Fourier energy from current PCM. Multiple time samples per pixel keep brief pulses visible.
 const widthPx=Math.max(1,Math.floor(width)),win=256
 const hann=Array.from({length:win},(_,i)=>.5-.5*Math.cos(i*2*Math.PI/(win-1)))
 const bins=Array.from({length:48},(_,k)=>2*Math.cos(2*Math.PI*(k+1)*.1/48))
 const b=new Float64Array(win)
 for(let i=0;i<widthPx;i++){
  let levels=new Float64Array(48),period=(model.delay+150)/widthPx
  let steps=Math.ceil(period/.5)
  for(let step=0;step<steps;step++){
    const t=(i+(step+.5)/steps)*period
    if(t>36&&t<model.delay)continue
    let sum=0,j=Math.round(t*960)-128
    for(let l=0;l<win;l++){b[l]=(signal[j+l]||0)*hann[l];sum+=b[l]**2}
    if(sum<1e-7)continue
    for(let k=0;k<45;k++){
      const f=bins[k];let a=0,p=0
      for(let l=0;l<win;l++){const z=b[l]+f*a-p;p=a;a=z}
      levels[k]=Math.max(levels[k],a*a+p*p-f*a*p)
    }
  }
  const color=i+32<mark?'#ffc075':'#6deaca'
  for(let k=0;k<45;k++){
   if(levels[k]<.03)continue
   let u=Math.min(1,(Math.log10(levels[k])+1.55)/4)
   c.globalAlpha=u*u;c.fillStyle=color;c.fillRect(i+31,y(2*k+2)-2,3,height/45+3)
   if(u>.74){c.fillStyle='#fffde6';c.globalAlpha=(u-.74)*2.6;c.fillRect(i+32,y(2*k+2)-1,1,3)}
  }
 }
 c.globalAlpha=1
}
function scan(x,sr){
 stop()
 const {classes,peak}=analyze(x,sr,experiments.detection)
 $('result').hidden=false
 const {ctx,w,h}=surface($('strip'))
 classes.forEach((v,i)=>{ctx.fillStyle=v?'#79e6c2':'#385360';ctx.fillRect(i*w/classes.length,v?3:h*.42,Math.max(1,w/classes.length-1),v?h-6:h*.16)})
 set('scanText',classes.reduce((a,b)=>a+b,0)+' of '+classes.length+' windows resemble syllables.'+(peak?' Strongest matching bin near '+peak+' kHz.':' No strong match.'))
 const step=sr/(48000*20)
 clip=Float32Array.from({length:Math.floor(x.length/step)},(_,i)=>x[Math.floor(i*step)]*.55)
 clipRate=1
}
function predict(i){
 const k=[3,12,4][i],o=results.departure,[n,y,m,z]=o.data[k]
 select('context',i)
 $('forecast').innerHTML='<div><strong>'+(100*o.prob[k]).toFixed(1)+'%</strong>Predicted departure</div><div><strong>'+(100*z/m).toFixed(1)+'%</strong>Observed departure</div>'
 set('fcNote','The listener flew or crawled away in '+z+' of '+m.toLocaleString('en-US')+' held-out interactions. The model used '+n.toLocaleString('en-US')+' training examples in this context.')
}
function wire(){
 const pick=i=>{selected=i;select('preset',i);$('blend').value=Math.round(100*pairs[i][2]);refresh()}
 for(const [id,fn] of Object.entries({context:predict,preset:pick,speed:i=>{expansion=(i+1)*10;select('speed',i);refresh()}})){
  ;[...$(id).children].forEach((el,i)=>el.onclick=()=>fn(i))
 }
 $('play').disabled=false
 
 $('play').onclick=()=>{if(source){stop();set('listenStatus','Playback stopped.')}else playMain()}
 $('blend').oninput=$('delay').oninput=refresh
 $('reset').onclick=()=>{$('delay').value=178;select('speed',1);expansion=20;pick(0)}
 $('save').onclick=()=>{
   const a=document.createElement('a')
   a.href=URL.createObjectURL(new Blob([wav(signal)],{type:'audio/wav'}))
   a.download='batchat-'+model.pulses.length+'-syllables-20x.wav';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000)
   set('listenStatus','Exported the simulated exchange at 20× time expansion.')
 }
 $('sample').onclick=()=>{
   const d=model.delay
   const x=Float32Array.from({length:60000},(_,i)=>signal[Math.floor((d+i/400)*960)]*2)
   scan(x,400000);set('fileStatus','Synthetic reply · 150 ms. Green marks candidate windows. This is a demonstration, not a test recording.')
 }
 $('file').onchange=async e=>{
   const f=e.target.files[0];if(!f)return
   try{if(f.size>20000000)throw Error('Select a WAV under 20 MB.')
    const {x,sr}=parseWave(await f.arrayBuffer());scan(x,sr)
    set('fileStatus','First channel · up to 350 ms. Green marks candidate windows, including possible false positives.')
   }catch(err){$('result').hidden=true;set('fileStatus',err.message)}
 }
 $('hear').onclick=()=>source?stop():play(clip,clipRate,true)
 window.addEventListener('resize',()=>{cancelAnimationFrame(paintId);paintId=requestAnimationFrame(draw)})
 predict(0);refresh()
}
const movie=$('film'),cinema=$('cinema')
$('watch').onclick=$('rewatch').onclick=()=>{stop();cinema.showModal();if(I18N.he&&movie.textTracks[1])movie.textTracks[1].mode='showing';if(!movie.getAttribute('src'))movie.src='batchat.mp4?v=3000000000';$('resume').hidden=true;movie.play().catch(()=>{})}
movie.onerror=()=>{$('videoError').hidden=false}
$('close').onclick=()=>cinema.close();cinema.onclose=()=>movie.pause()
for(let j=1;j<28;j++){
 const p=document.createElement('i');p.style.cssText='top:'+(j*j*53%81+8)+'%;left:'+(j*37%52+46)+'%;animation-delay:-'+j*.42+'s'
 document.querySelector('.motes').appendChild(p)
}
async function init(){
 const pack=window.BAT_PACK
 const data=async name=>{const r=await fetch(name+'.json');if(!r.ok)throw Error(name);return r.json()}
 ;[calls,results,experiments,scenes,colony]=pack?[pack.calls,pack.results,pack.experiments,pack.scenes,pack.pairs]:await Promise.all(['calls','results','experiments','scenes','pairs'].map(data))
 try{
  const bytes=pack?Uint8Array.from(atob(pack.wasm),s=>s.charCodeAt(0)):await (await fetch('batchat.wasm')).arrayBuffer()
  m=(await WebAssembly.instantiate(bytes)).instance.exports
 }catch{m=null}
 set('engine',m?'Rust · WebAssembly':'JavaScript audio')
 wire()
 window.readyLab=true;window.dispatchEvent(new Event('labready'))
}
init().catch(()=>set('engine','Audio data unavailable. Open the bundled index.html or start a local server.'))
