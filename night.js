'use strict'
;(()=>{
const {he,t}=I18N,L=SoundLab
const tr=(en,iw)=>he?iw:en
const out=(id,en,iw)=>set(id,tr(en,iw))
let epoch=0,stream,monitor,timer,contextNode,frameId,player,onFinish,session=false
function clearMic(){
 stream?.getTracks().forEach(a=>a.stop());stream=null
 contextNode?.disconnect();contextNode=null
 clearTimeout(timer);cancelAnimationFrame(monitor)
 session=false
 out('whistle','Use microphone','הפעלת המיקרופון')
}
window.stopNight=()=>{
 epoch++;clearMic();cancelAnimationFrame(frameId)
 if(player){player.onended=null;player.stop();player.disconnect();player=null}
 if(onFinish){const done=onFinish;onFinish=null;done(true)}
 $('turnHead').hidden=true
 window.endEcho?.()
}
const context=async()=>{ac??=new AudioContext();await ac.resume();return ac}
async function sound(x,sr,id,report,done){
 stop();const token=epoch
 try{
  await context()
  if(token!==epoch)return
  const b=ac.createBuffer(1,x.length,sr);b.copyToChannel(x,0)
  const v=player=ac.createBufferSource();v.buffer=b;v.connect(ac.destination)
  const start=ac.currentTime+.03
  v.onended=()=>{if(player!==v)return;player=null;v.disconnect();cancelAnimationFrame(frameId);onFinish=null;done?.(false)}
  onFinish=done
  v.start(start)
  function tick(){
   if(player!==v)return
   report?.(L.limit((ac.currentTime-start)/b.duration,0,1))
   frameId=requestAnimationFrame(tick)
  }
  tick()
 }catch{if(token!==epoch)return
  if(player){player.onended=null;player.disconnect();player=null}
  onFinish=null;done?.(true)
  out(id,'Audio unavailable. Tap again to retry.','השמע אינו זמין. לחצו שוב כדי לנסות.')}
}
function download(data,name,type){
 const a=document.createElement('a')
 a.href=URL.createObjectURL(new Blob([data],{type}));a.download=name;a.click()
 setTimeout(()=>URL.revokeObjectURL(a.href),3500)
}
function studio(){
 const m=L.fit(calls)
 let seed=317,count=10,steer=0,trace=[1900,1850,1680,1510,1330,1120,1020,930],base,change,near,level=0,turn=0
 const amount=$('amount'),kind=$('parameter')
 const synthReply=p=>synth({delay:45,pulses:p}).slice(45*960,Math.ceil((46+L.describe(p)[1])*960))
 function drawNotes(pos=-1){
  const {ctx:c,w,h}=surface($('duetPlot'))
  if(w<5||!base)return
  c.lineWidth=1
  for(let j=1;j<6;j++){c.strokeStyle='#91dee51a';c.beginPath();c.moveTo(0,j*h/6);c.lineTo(w,j*h/6);c.stroke()}
  const split=.32*w
  c.strokeStyle='#99cfc938';c.beginPath();c.moveTo(split,10);c.lineTo(split,h-10);c.stroke()
  c.lineCap='round';c.lineJoin='round';c.shadowBlur=9
  c.strokeStyle=c.shadowColor='#ffc074';c.lineWidth=2.4;c.beginPath()
  trace.forEach((a,i)=>c.lineTo(5+(split-16)*i/Math.max(1,trace.length-1),h*(.9-.78*a/3300)))
  c.stroke()
  const xmax=Math.max(...[base,change].map(a=>L.describe(a)[1]))
  for(const [ix,p] of [base,change].entries()){
   c.lineWidth=ix?2.3:1.5;c.shadowBlur=ix?8:0
   c.strokeStyle=c.shadowColor=ix?'#7af2c8':'#b4c8d582'
   for(const a of p){
    c.beginPath()
    for(let j=0;j<16;j++)c.lineTo(split+9+(w-split-18)*(a[0]+j*a[1]/15)/xmax,h*(.91-.82*(a[j+2]-25)/65))
    c.stroke()
   }
  }
  c.shadowBlur=0
  if(pos>=0){c.fillStyle='#fff';c.fillRect(split+(w-split)*pos,6,1.6,h-12)}
 }
 function render(){
  const n=Number(amount.value),k=kind.value
  change=L.vary(base,k,n);near=L.nearest(calls,change)
  level=k==='level'?n:0
  set('delta',(n>0?'+':'')+n+({pitch:' kHz',level:' dB',timing:'%'})[k])
  const stats=[base,change,calls[near].pulses].map(L.describe)
  const names=[tr('Syllables','הברות'),tr('Length · ms','משך · מ״ש'),tr('Pitch · kHz','גובה · קה״ץ'),tr('Syllable · ms','הברה · מ״ש')]
  $('labStats').innerHTML='<table><thead><tr><th></th><th>A</th><th>B</th><th>'+tr('Real','מוקלט')+'</th></tr></thead><tbody>'+names.map((s,j)=>'<tr><th>'+s+'</th>'+stats.map(x=>'<td>'+x[j].toFixed(j?1:0)+'</td>').join('')+'</tr>').join('')+'</tbody></table>'
  out('matchNote','Call '+(near+1)+' · Bat '+calls[near].bat+' · 3.8 MB archive on first use.','קריאה '+(near+1)+' · עטלף '+calls[near].bat+' · בפתיחה הראשונה ייטען ארכיון של 3.8 מ״ב.')
  drawNotes()
 }
 function newCall(){base=m.generate(seed,count,steer);render()}
 function reply(duo=false,prefix=null){
  const b=synthReply(change),a=duo?synthReply(base):prefix
  const offset=a?a.length+Math.round(.38*48000):0
  const x=new Float32Array(offset+b.length);if(a)x.set(a);x.set(b,offset)
  sound(x,48000,'duetStatus',u=>{
   const i=u*x.length,first=i<offset
   const label=first?(duo?tr('A · Original','A · המקור'):tr('Example whistle','שריקה לדוגמה')):tr('B · Generated reply','B · תגובה סינתטית')
   if($('duetStatus').textContent!==label)set('duetStatus',label)
   drawNotes(first?-1:(i-offset)/b.length)
  },cancel=>{drawNotes();out('duetStatus',cancel?'Playback stopped.':'Try another whistle or adjust one setting.',cancel?'ההשמעה נעצרה.':'אפשר לשרוק שוב או לשנות משתנה אחד.')})
 }
 function input(hz,duration,demo){
  trace=hz;turn++
  const mid=hz.slice().sort((a,b)=>a-b)[Math.floor(hz.length/2)]
  count=L.limit(Math.round(4+duration*8),5,18)
  steer=L.limit(3.6*Math.log2(mid/1300),-4,4)
  seed=Math.abs(Math.round(100*mid+duration*37+turn*31))>>>0
  amount.value=0;newCall()
  out('inputMeta',mid+' Hz · '+duration.toFixed(2)+' s',mid+' הרץ · '+duration.toFixed(2)+' שנ׳')
  out('listenMode',demo?'EXAMPLE':'LOCAL WHISTLE',demo?'דוגמה':'שריקה מקומית')
  let first
  if(demo){
   let phase=0
   first=Float32Array.from({length:Math.round(48000*duration)},(_,i)=>{
    const u=i/(48000*duration)
    phase+=2*Math.PI*(1900-940*u)/48000
    return .14*Math.sin(phase)*Math.sin(Math.PI*u)**.72
   })
  }
  reply(false,first)
 }
 function example(){input(Array.from({length:45},(_,i)=>Math.round(1900-940*i/44)),.84,true)}
 $('exampleTone').onclick=example;$('begin').onclick=example
 $('whistle').onclick=async()=>{
  if(session){stop();out('duetStatus','Listening cancelled.','ההאזנה הופסקה.');return}
  stop();const token=epoch;session=true
  out('whistle','Cancel','ביטול')
  out('duetStatus','Allow the microphone, then whistle a steady note.','אשרו גישה למיקרופון ושרקו צליל רצוף.')
  try{
   await context()
   if(token!==epoch)return
   const capture=await navigator.mediaDevices.getUserMedia({audio:{echoCancellation:false,autoGainControl:false,noiseSuppression:false},video:false})
   if(token!==epoch){capture.getTracks().forEach(t=>t.stop());return}
   stream=capture
   contextNode=ac.createMediaStreamSource(capture)
   const analyzer=ac.createAnalyser();analyzer.fftSize=2048;contextNode.connect(analyzer)
   const buf=new Float32Array(analyzer.fftSize),hz=[]
   let start,last,now=performance.now(),previous=0
   function conclude(){
    if(token!==epoch||!session)return
    clearMic()
    if(hz.length>=4&&last-start>=85)input(hz,(last-start+32)/1000,false)
    else{trace=[];drawNotes();out('duetStatus','No steady whistle detected. Try a longer, clearer note or the example.','לא זוהתה שריקה יציבה. נסו שריקה ממושכת וברורה או את הדוגמה.')}
   }
   const hear=time=>{
    if(token!==epoch||!session)return
    if(time-previous>=27){
     previous=time;analyzer.getFloatTimeDomainData(buf)
     const f=L.tone(buf,ac.sampleRate)
     if(f){start??=time;last=time;hz.push(f);trace=hz;drawNotes()}
     out('duetStatus','Listening · '+Math.max(0,(3000-time+now)/1000).toFixed(1)+' s'+(f?' · '+f+' Hz':''),'מקשיב · '+Math.max(0,(3000-time+now)/1000).toFixed(1)+' שנ׳'+(f?' · '+f+' הרץ':''))
     if(last&&time-last>230&&hz.length>=4){conclude();return}
    }
    monitor=requestAnimationFrame(hear)
   }
   timer=setTimeout(conclude,3000);hear(now)
  }catch{if(token===epoch){clearMic();out('duetStatus','Microphone unavailable. Try the example or enable access in your browser.','המיקרופון אינו זמין. נסו את הדוגמה או אפשרו גישה בדפדפן.')}}
 }
 $('resetAB').onclick=()=>{stop();amount.value=0;render()}
 kind.onchange=()=>{
  stop();const [lo,hi,v]=({pitch:[-8,8,3],timing:[0,30,15],level:[-12,6,-6]})[kind.value]
  amount.min=lo;amount.max=hi;amount.value=v;render()
 }
 amount.oninput=()=>{stop();render()}
 $('anotherVoice').onclick=()=>{seed=(seed+7919)>>>0;newCall();reply()}
 $('replayVoice').onclick=()=>reply()
 $('ab').onclick=()=>reply(true)
 $('saveVoice').onclick=()=>download(wav(synthReply(change)),'BatChat-reply-20x.wav','audio/wav')
 $('exportLab').onclick=()=>download(JSON.stringify({version:3,synthetic:true,seed,count,steer,parameter:kind.value,delta:+amount.value,levelChangeDB:level,closestArchiveCall:near+1,units:'onset and length in ms, 16 frequency values in kHz, 16 relative amplitudes',A:base,B:change},null,2),'BatChat-experiment.json','application/json')
 $('closest').onclick=()=>window.useClosest(near)
 newCall();window.addEventListener('resize',()=>drawNotes())
}
function profiles(){
 const rows=experiments.roost.rows,ids=[...new Set(rows.map(a=>a[2]))].sort((a,b)=>a-b)
 const pick=$('profileBat')
 for(const id of ids)pick.add(new Option('R'+String(id).padStart(2,'0'),id))
 pick.value='40'
 pick.onchange=()=>{
  const a=rows.filter(r=>r[2]===+pick.value).sort((a,b)=>a[0].localeCompare(b[0])),n=a.filter(r=>r[5]).length
  const ids=[...new Set(a.map(r=>r[1]))].sort((a,b)=>a-b)
  out('nPartners',ids.length+' flying partners',ids.length+' שותפים במעוף')
  out('profileResult',n+' of '+a.length+' trials with a response','תגובה ב־'+n+' מתוך '+a.length+' ניסויים')
  $('partners').replaceChildren()
  for(const f of ids){
   const row=document.createElement('div');row.className='partner';row.dir='ltr'
   row.innerHTML='<b>F'+f+'</b>'
   for(const r of a.filter(t=>t[1]===f)){
    const b=document.createElement('button')
    b.className=r[5]?'answer':'silent'
    b.setAttribute('aria-label','F'+f+' · '+r[0]+' · '+r[4]+' / '+r[5])
    b.onclick=()=>{
     for(const c of $('partners').querySelectorAll('button'))c.setAttribute('aria-pressed',String(b===c))
     set('detailDate',r[0]+'  ·  F'+f+' → R'+r[2])
     out('partnerCount',r[3]+' s · '+r[4]+' inquiries · '+r[5]+' response calls',r[3]+' שניות · '+r[4]+' קריאות חיפוש · '+r[5]+' קריאות תגובה')
    }
    row.append(b)
   }
   $('partners').append(row)
  }
  const buttons=[...$('partners').querySelectorAll('button')]
  ;(buttons.find(b=>b.getAttribute('aria-label').includes('474'))||buttons[0]).click()
 };pick.onchange()
}
function dashboard(){
 const h=L.history(experiments.roost.rows),b=L.benchmark(calls)
 const boxes=(names,v)=>names.map((s,i)=>'<div><span>'+s+'</span><b>'+v[i]+'</b></div>').join('')
 $('pairMetrics').innerHTML=boxes([tr('Pairs on several days','זוגות בכמה ימים'),tr('Both outcomes','שתי תוצאות'),tr('Share','שיעור')],[h.repeat,h.changed,(100*h.changed/h.repeat).toFixed(1)+'%'])
 const table=(headers,values)=>'<table><thead><tr>'+headers.map(x=>'<th>'+x+'</th>').join('')+'</tr></thead><tbody>'+values.map(r=>'<tr>'+r.map(x=>'<td>'+x+'</td>').join('')+'</tr>').join('')+'</tbody></table>'
 $('pairTable').innerHTML=table(tr(['Earlier pair','Trials','Average','History'],['הזוג בעבר','ניסויים','ממוצע','היסטוריה']),h.scores.map(([n,p,q],i)=>[tr(['All','Unseen','Seen'],['הכול','טרם נצפה','נצפה'])[i],n,p.toFixed(4),q.toFixed(4)]))
 $('reliability').innerHTML=table(tr(['Bin','Trials','Forecast','Observed'],['טווח','ניסויים','תחזית','בפועל']),h.cal.map(([n,p,q],i)=>[(20*i)+'–'+(i*20+20)+'%',n,(p*100).toFixed(1)+'%',(q*100).toFixed(1)+'%']))
 $('generatorTest').innerHTML=boxes(tr(['Transitions','Model · kHz','Copy · kHz'],['מעברים','מודל · קה״ץ','העתקה · קה״ץ']),[b.n,b.loss.toFixed(2),b.copy.toFixed(2)])
 $('readTotals').onclick=async()=>{
  const btn=$('readTotals');btn.disabled=true
  try{
   const r=await fetch('https://batchat-field-lab.yonidavidson.chatgpt.site/score',{credentials:'omit',referrerPolicy:'no-referrer',signal:AbortSignal.timeout(10000)})
   if(!r.ok)throw Error()
   const a=await r.json()
   if(a.sessions>=10){
    const rate=(100*a.correct/(5*a.sessions)).toFixed(1)+'%'
    out('totalStatus',a.sessions+' contributed sessions · '+rate+' correct. Repeat participation is possible.',a.sessions+' סבבים ששותפו · '+rate+' תשובות נכונות. ייתכנו השתתפויות חוזרות.')
   }else out('totalStatus','Fewer than ten contributions. Group results are still private.','פחות מעשרה סבבים שותפו. התוצאות הקבוצתיות עדיין חסויות.')
  }catch{out('totalStatus','Group results unavailable. Check online on the public site.','התוצאות הקבוצתיות אינן זמינות. בדקו באתר הציבורי בחיבור לרשת.')}
  finally{btn.disabled=false}
 }
}
function recordings(){
 const files=Object.keys(colony.index),pick=$('turnFile'),head=$('turnHead')
 let bytes,pending,waveData,cut,part
 const load=()=>pending??=(async()=>{
  const buf=window.BAT_PACK?Uint8Array.from(atob(window.BAT_PACK.turns),c=>c.charCodeAt(0)).buffer:
   await fetch('turns.bin',{signal:AbortSignal.timeout(35000)}).then(r=>{if(!r.ok)throw Error();return r.arrayBuffer()})
  const hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',buf)),x=>x.toString(16).padStart(2,'0')).join('')
  if(hash!==colony.digest)throw Error()
  bytes=new DataView(buf)
 })()
 function draw(){
  const {ctx:c,w,h}=surface($('turnWave'))
  if(w<1)return
  const x=w*cut
  c.fillStyle='#ffc0740c';c.fillRect(0,0,x,h)
  c.fillStyle='#79e6c20c';c.fillRect(x,0,w-x,h)
  for(let j=0;j<w;j++){
   let max=0
   if(waveData)for(let i=Math.floor(j/w*waveData.length);i<Math.floor((j+1)/w*waveData.length);i++)max=Math.max(max,Math.abs(waveData[i]))
   c.fillStyle=j<x?'#ffc074':'#79e6c2'
   const hh=waveData?Math.max(1,.47*h*Math.sqrt(max/.48)):1
   c.fillRect(j,h*.5-hh,1,hh*2)
  }
  c.fillStyle='#fff';c.fillRect(x,0,1,h)
 }
 function prepare(){
  const [offset]=colony.index[pick.value],n=part[8]-part[5]+1
  let peak=1
  waveData=Float32Array.from({length:n},(_,i)=>{const v=bytes.getInt16(2*(offset+i+part[5]-1),true);peak=Math.max(peak,Math.abs(v));return v})
  for(let i=0;i<n;i++)waveData[i]*=.48/peak
  draw()
 }
 for(const id of files)pick.add(new Option('#'+id,id))
 pick.onchange=()=>{
  stop();part=colony.events.find(a=>a[0]===+pick.value)
  cut=(part[7]-part[5])/(part[8]-part[5]+1)
  const [,a,b]=part
  $('turnLegend').innerHTML='<span class="gold">'+a+' → '+b+'</span><span class="mint">'+b+' → '+a+'</span>'
  const at=((part[7]-part[5])/250).toFixed(1)
  out('boundary','Role change at '+at+' ms · 8× slower · '+colony.names[pick.value][0],'החלפת תפקידים אחרי '+at+' מ״ש · האטה פי 8 · '+colony.names[pick.value][0])
  if(bytes){prepare();set('turnState','')}
  else{draw();out('turnState','First play loads all six recordings (7.6 MB).','בהשמעה הראשונה ייטענו שש ההקלטות (7.6 מ״ב).')}
 }
 async function hear(which){
  if(which===0&&onFinish&&!head.hidden){stop();return}
  stop();const token=epoch
  try{
   const activation=context();activation.catch(()=>{})
   if(!bytes)out('turnState','Checking the original samples…','בודקים את הדגימות המקוריות…')
   await Promise.all([load(),activation]);if(epoch!==token)return
   prepare()
   const split=part[7]-part[5],a=which===2?split:0,b=which===1?split:waveData.length
   const x=waveData.slice(a,b)
   for(let i=0;i<150;i++){x[i]*=i/150;x[x.length-i-1]*=i/150}
   head.hidden=false
   out('turnPlay','Stop','עצירה')
   out('turnState','Playing verified audio at 8× time expansion.','משמיעים הקלטה מאומתת בהאטה פי 8.')
   sound(x,31250,'turnState',p=>{head.hidden=false;head.style.left=(100*(a+(b-a)*p)/waveData.length)+'%'},()=>{head.hidden=true;out('turnPlay','Play both','השמעת שני הקטעים');set('turnState','')})
  }catch{pending=null;out('turnState','Could not verify or play the audio. Check your connection and retry.','לא ניתן לאמת או להשמיע את ההקלטה. בדקו את החיבור ונסו שוב.')}
 }
 ;['turnPlay','turnFirst','turnSecond'].forEach((id,i)=>$(id).onclick=()=>hear(i))
 pick.onchange();window.addEventListener('resize',draw)
}
function init(){studio();profiles();dashboard();recordings()
 document.addEventListener('visibilitychange',()=>{if(document.hidden)stop()})
 window.addEventListener('pagehide',stop)
}
if(window.readyLab)init();else window.addEventListener('labready',init,{once:true})
})()
