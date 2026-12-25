'use strict'
;(()=>{
 const tr=(en,he)=>I18N.he?he:en
 const label=y=>y?tr('Sleep cluster','מנוחה בקבוצה'):tr('Feeding','אכילה')
 const msg=(en='',he='')=>$('clStatus').textContent=tr(en,he)
 const txt=(id,s)=>$(id).textContent=s
 const playLabel=()=>tr('Play at ½ speed','השמעה בחצי מהירות')
 const listenLabel=()=>tr('Listen live','האזנה בזמן אמת')
 const pct=v=>(100*v).toFixed(1)+'%'
 const names=[tr('Frequency bands','תחומי תדרים'),tr('Predictive encoder','מקודד חיזוי'),tr('Combined','שילוב')]
 const clips=$('clSamples'),mic=$('clMic'),cursor=$('clCursor')
 let fit,bank,loading,current,match,index=-1,epoch=0,player,marker,recorder,stream,node,timeout,live=false
 function read(item){
   return Float32Array.from(bank.subarray(item.offset,item.offset+item.length),v=>v/32768)
 }
 function endCapture(){
   clearTimeout(timeout)
   stream?.getTracks().forEach(t=>t.stop());stream=null
   if(recorder){recorder.port.onmessage=null;recorder.disconnect();recorder=null}
   node?.disconnect();node=null;live=false
   mic.setAttribute('aria-pressed','false');mic.textContent=listenLabel()
 }
 window.stopClassifier=()=>{
   ++epoch
   if(live){
     msg('Microphone off.','המיקרופון כבוי.')
     $('clPlay').disabled=!current
     $('clCompare').hidden=!match
   }
   endCapture()
   if(player){player.onended=null;player.stop();player.disconnect();player=null}
   cancelAnimationFrame(marker);cursor.hidden=true
   txt('clPlay',playLabel())
   if(match)txt('clCompare',compareText())
 }
 function compareText(){
   return tr('Hear a similar call · ','האזנה לקריאה דומה · ')+label(match.label)
 }
 function draw(frames){
   const canvas=$('clChart'),ctx=canvas.getContext('2d')
   if(!ctx)return
   const w=canvas.width,h=canvas.height
   ctx.fillStyle='#03101d';ctx.fillRect(0,0,w,h)
   frames.forEach((row,i)=>row.forEach((v,j)=>{
     const a=Math.max(0,Math.min(1,(v+.88)/.88))**1.6
     const r=4+64*a+187*a**4,g=18+221*a,b=31+142*a-56*a**4
     ctx.fillStyle='rgb('+r+','+g+','+b+')'
     ctx.fillRect(i*w/frames.length,h-(j+1)*h/row.length,w/frames.length+1,h/row.length+1)
   }))
   ctx.fillStyle='#adede326'
   for(let k=1;k<4;k++){ctx.fillRect(0,h*k/4,w,1);ctx.fillRect(w*k/4,0,1,h)}
 }
 function render(input,idx=-1){
   const x=BatFeatures.analyze(input),result=BatFeatures.score(x,fit)
   current=x.samples;index=idx
   Array.from(clips.children).forEach((b,j)=>b.setAttribute('aria-pressed',idx===j))
   const item=fit.examples[idx]
   const seconds=(current.length/32000).toFixed(2)
   txt('clSource',item?tr('TEST CALL ','קריאת מבחן ')+(idx+1)+'/8':live?tr('MICROPHONE','מיקרופון'):tr('YOUR AUDIO','הקלטה מקומית'))
   txt('clMeta',(item?'#'+item.file+'  ·  ':'')+seconds+' s')
   draw(x.frames)
   $('clPlay').disabled=live||!result
   $('clObservation').hidden=true
   $('clReveal').hidden=!item;$('clReveal').disabled=false
   const rejected=!result||result.outlier
   $('clCompare').hidden=live||rejected
   $('clBars').hidden=rejected
   match=null
   if(rejected){
     txt('clTitle',!result?tr('Too quiet','השמע חלש מדי'):tr('No close match','אין התאמה קרובה'))
     txt('clHint',tr('Try a clear, isolated call or choose an example.','נסו קריאה ברורה ומבודדת או בחרו דוגמה מהמאגר.'))
     return
   }
   match=fit.references[result.nearest.i]
   txt('clCompare',compareText())
   const sleep=Math.max(1,Math.min(99,Math.round(result.p*100)))
   txt('clTitle',Math.abs(result.p-.5)<.1?tr('Close call','אין הכרעה ברורה'):label(Number(result.p>.5)))
   $('clFill').style.width=(100-sleep)+'%'
   txt('clFeed',label(0)+' '+(100-sleep)+'%')
   txt('clSleep',label(1)+' '+sleep+'%')
   txt('clHint',item?tr('Relative scores for two settings. This clip was held out of training.','ציונים יחסיים לשני מצבים. ההקלטה לא השתתפה באימון.'):
     tr('An experimental comparison. Any sound can get a score, even if no bat is present.','השוואה ניסיונית. כל צליל עשוי לקבל ציון גם אם אין בסביבה עטלף.'))
 }
 function choose(i){
   stop();msg();render(read(fit.examples[i]),i)
 }
 function evidence(){
   const [a,b,c]=fit.splits,w=fit.heads[fit.winner]
   txt('clSplit',tr('We used '+a.n+' clips for training, '+b.n+' for model selection and '+c.n+' for the final test. Each group covers different days, with equal numbers of both settings each day.',
     'השתמשנו ב־'+a.n+' קטעים לאימון, ב־'+b.n+' לבחירת המודל וב־'+c.n+' למבחן הסופי. לכל קבוצה ימים נפרדים, עם מספר שווה של קטעים משני המצבים בכל יום.'))
   fit.heads.forEach((head,i)=>{
     const row=$('clRows').insertRow()
     if(head===w)row.className='clChosen'
     for(const s of [names[i]+(head===w?tr(' · in use',' · פעיל'):''),pct(head.validation),pct(head.test)])row.insertCell().textContent=s
   })
   const [[f,fe],[se,s]]=w.matrix
   txt('clMatrix',tr('On the last '+c.days.length+' days the selected model got '+f+' of '+(f+fe)+' feeding clips and '+s+' of '+(se+s)+' sleep-cluster clips right.',
    'בשלושת הימים האחרונים המודל הנבחר זיהה נכון '+f+' מתוך '+(f+fe)+' קטעי אכילה ו־'+s+' מתוך '+(se+s)+' קטעי מנוחה בקבוצה.'))
 }
 async function playClip(similar){
   if(player){stop();return}
   stop()
   const ticket=epoch
   try{
     ac??=new AudioContext();await ac.resume()
     if(ticket!==epoch)return
     const samples=similar?read(match):current
     const level=.32/Math.max(.001,samples.reduce((s,x)=>Math.max(s,Math.abs(x)),0))
     const buf=ac.createBuffer(1,samples.length,32000);buf.copyToChannel(samples.map(v=>v*level),0)
     player=ac.createBufferSource();player.buffer=buf;player.playbackRate.value=.5;player.connect(ac.destination)
     player.onended=()=>{if(ticket===epoch)stop()}
     const at=ac.currentTime
     player.start();msg()
     txt(similar?'clCompare':'clPlay',tr('Stop playback','עצירת השמעה'))
     if(similar){msg('Training example #'+match.file+' · '+label(match.label),'דוגמת אימון מס׳ '+match.file+' · '+label(match.label));return}
     cursor.hidden=false
     const tick=()=>{
       cursor.style.left=Math.min(100,(ac.currentTime-at)*50/buf.duration)+'%'
       marker=requestAnimationFrame(tick)
     };tick()
   }catch{stop();msg('Audio playback unavailable.','לא ניתן להשמיע שמע בדפדפן הזה.')}
 }
 $('clPlay').onclick=()=>playClip(false)
 $('clCompare').onclick=()=>playClip(true)
 $('clNext').onclick=()=>{
   if(!fit||!bank){msg();start();return}
   choose((index+1)%fit.examples.length)
 }
 $('clReveal').onclick=()=>{
   const item=fit.examples[index]
   if(!item)return
   const y=item.label
   txt('clObservation',tr('Observed setting · ','מה ראו החוקרים? ')+label(y))
   $('clReveal').hidden=true;$('clObservation').hidden=false
 }
 $('clUpload').onchange=async e=>{
   const file=e.target.files[0];if(!file)return
   e.target.value=''
   stop();const ticket=epoch
   try{
     if(file.size>20*1024*1024)throw Error()
     const bytes=await file.arrayBuffer()
     await load()
     if(ticket!==epoch)return
     render(CallAudio.parse(bytes))
     msg('Analyzed up to 1.5 seconds around the loudest part in channel one.','נותחו עד שנייה וחצי סביב הצליל החזק ביותר בערוץ הראשון.')
   }catch{
     if(ticket===epoch)msg('Use a 16-bit PCM WAV, 32–384 kHz, 0.2–12 s, up to 20 MB. Previous result unchanged.','בחרו קובץ WAV בקידוד PCM של 16 סיביות, 32–384 קה״ץ, באורך 0.2–12 שניות ועד 20 מ״ב. התוצאה הקודמת נשארה מוצגת.')
   }
 }
 // An AudioWorklet buffers microphone samples without routing the input to speakers.
 const processor=`class ColonyFrames extends AudioWorkletProcessor {
   constructor(){super();this.buf=new Float32Array(4096);this.pos=0}
   process(inputs){
     const samples=inputs[0][0]
     if(samples)for(const value of samples){
       this.buf[this.pos++]=value
       if(this.pos===this.buf.length){this.port.postMessage(this.buf);this.pos=0}
     }
     return true
   }
 }
 registerProcessor('colony-frames',ColonyFrames)`
 let moduleReady
 mic.onclick=async()=>{
   if(live){stop();return}
   stop();const ticket=epoch
   live=true;mic.setAttribute('aria-pressed','true');mic.textContent=tr('Cancel','ביטול')
   msg('Waiting for microphone permission…','ממתינים לאישור שימוש במיקרופון…')
   try{
     ac??=new AudioContext();await ac.resume()
     if(ticket!==epoch)return
     if(!moduleReady){
       const url=URL.createObjectURL(new Blob([processor],{type:'text/javascript'}))
       try{await ac.audioWorklet.addModule(url);moduleReady=true}finally{URL.revokeObjectURL(url)}
     }
     if(ticket!==epoch)return
     const capture=await navigator.mediaDevices.getUserMedia({audio:{noiseSuppression:false,echoCancellation:false,autoGainControl:false,channelCount:1}})
     if(ticket!==epoch){capture.getTracks().forEach(t=>t.stop());return}
     stream=capture;node=ac.createMediaStreamSource(stream)
     recorder=new AudioWorkletNode(ac,'colony-frames',{numberOfOutputs:0})
     mic.textContent=tr('Stop listening','עצירת האזנה')
     msg('Listening for up to six seconds…','האזנה למשך שש שניות לכל היותר…')
     const buffer=new Float32Array(Math.round(ac.sampleRate*1.5))
     let n=0,update=0,latest
     const finish=()=>{
       if(ticket!==epoch||!live)return
       endCapture()
       if(latest)render(latest)
       msg(latest?'Microphone off. Showing the last window.':'Microphone off. No audio received.',latest?'המיקרופון כבוי. מוצג הקטע האחרון.':'המיקרופון כבוי. לא התקבל שמע.')
     }
     recorder.port.onmessage=({data})=>{
       if(ticket!==epoch||!live)return
       const len=Math.min(buffer.length,data.length)
       buffer.copyWithin(0,len);buffer.set(data.subarray(data.length-len),buffer.length-len)
       n+=len;update+=len
       if(update>=ac.sampleRate*.5){
         update=0
         latest=CallAudio.convert(buffer.slice(-Math.min(n,buffer.length)),ac.sampleRate)
         render(latest)
       }
     }
     node.connect(recorder)
     timeout=setTimeout(finish,6000)
   }catch{
     if(ticket===epoch){stop();msg('Microphone unavailable. Try an example or a WAV file.','המיקרופון לא זמין. נסו דוגמה או קובץ WAV.')}
   }
 }
 async function setup(){
   const pack=window.BAT_PACK
   if(pack){
     fit=pack.classifier
     bank=new Int16Array(Uint8Array.from(atob(pack.colonyPCM),c=>c.charCodeAt(0)).buffer)
   }else{
     const [meta,audio]=await Promise.all([fetch('colony.json?v=1'),fetch('colony.pcm?v=1')])
     if(!meta.ok||!audio.ok)throw Error('audio')
     fit=await meta.json();bank=new Int16Array(await audio.arrayBuffer())
   }
   fit.examples.forEach((r,i)=>{
     const b=document.createElement('button')
     b.textContent=i+1;b.setAttribute('aria-label',tr('Test call ','קריאת מבחן ')+(i+1))
     b.onclick=()=>choose(i);clips.append(b)
   })
   evidence()
   render(read(fit.examples[0]),0)
   mic.disabled=false;$('clNext').disabled=false
 }
 function load(){
   return loading??=setup().catch(e=>{
     loading=null;txt('clTitle',tr('Audio unavailable','השמע לא זמין'))
     msg('Select Next example to retry.','בחרו בדוגמה הבאה כדי לנסות שוב.')
     $('clNext').disabled=false
     throw e
   })
 }
 // On a direct visit the browser jumps before the earlier field charts
 // have their data. Re-anchor once, unless the visitor has moved on.
 const landing=location.hash
 const openBenchmark=()=>{if(['#four-way','#colonies'].includes(location.hash))$(location.hash.slice(1)).open=true}
 window.addEventListener('hashchange',openBenchmark)
 openBenchmark()
 if(['#classify','#four-way','#colonies'].includes(landing)){
   const controller=new AbortController()
   const cancel=()=>controller.abort()
   for(const event of ['wheel','touchstart','pointerdown','keydown','hashchange','pagehide'])
     window.addEventListener(event,cancel,{once:true,passive:true,signal:controller.signal})
   const anchor=()=>requestAnimationFrame(()=>{
     if(!controller.signal.aborted&&location.hash===landing)
       $(landing.slice(1)).scrollIntoView({behavior:'instant',block:'start'})
     cancel()
   })
   if(window.readyLab)anchor()
   else window.addEventListener('labready',anchor,{once:true,signal:controller.signal})
 }
 const start=()=>load().catch(()=>{})
 if(!('IntersectionObserver' in window)||location.hash==='#classify'||window.BAT_PACK)start()
 else{
   const io=new IntersectionObserver(entries=>{
     if(entries.some(row=>row.isIntersecting)){io.disconnect();start()}
   },{rootMargin:'500px'})
   io.observe($('classify'))
 }
 document.addEventListener('visibilitychange',()=>{if(document.hidden)window.stopClassifier()})
 window.addEventListener('pagehide',window.stopClassifier)
})()
