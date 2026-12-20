'use strict'
;(()=>{
const percent=x=>(100*x).toFixed(1)+'%'
const total=a=>a.reduce((x,y)=>x+y,0)
const random=n=>Math.floor(Math.random()*n)
const shuffle=list=>{const a=list.slice();for(let i=a.length-1;i>0;i--){const j=random(i+1);[a[i],a[j]]=[a[j],a[i]]}return a}
const show=(id,ok)=>$(id).hidden=!ok
function range(y,n){
 const z=1.959964,p=y/n,k=1+z*z/n,m=p+z*z/(2*n),h=z*Math.sqrt(p*(1-p)/n+z*z/(4*n*n))
 return percent(Math.max(0,(m-h)/k))+'–'+percent(Math.min(1,(m+h)/k))
}
function trials(){
 const {rows,avg}=experiments.roost
 const ids=[...new Set(rows.map(r=>r[2]))].sort((a,b)=>a-b)
 const labels=i=>'R'+String(i).padStart(2,'0')
 $('identity').innerHTML=ids.map(i=>'<option value="'+i+'">'+labels(i)+'</option>').join('')
 let current,expected
 function present(r){
  current=r
  const [date,fly,id,seconds,n]=r,earlier=rows.filter(t=>t[0]<date)
  const previous=earlier.filter(t=>t[2]===id).sort((a,b)=>a[0].localeCompare(b[0]))
  const h=previous.length,yes=previous.filter(t=>t[5]>0).length
  const pop=earlier.length?earlier.filter(t=>t[5]>0).length/earlier.length:.5
  expected=(yes+3*pop)/(h+3)
  $('identity').value=String(id)
  set('trialNo',date+'  /  '+seconds+' s')
  set('trialTitle',n+' '+(n===1?'inquiry':'inquiry calls'))
  set('trialInfo','Flying bat F'+fly+'  ·  '+(n*60/seconds).toFixed(1)+' calls per minute')
  $('pastDots').innerHTML=previous.map(t=>'<i class="'+(t[5]?'on':'')+'"></i>').join('')
  set('pastSummary',h?yes+' of '+h+' earlier trials had responses.':'First trial for this roosting bat. Using the earlier population rate'+(earlier.length?'.':' fallback of 50%.'))
  set('probability',percent(expected))
  $('oddsBar').style.width=100*expected+'%'
  set('odds','Chance of any response during this trial, estimated from prior days.')
  set('uncertainty',h?'Earlier fraction · 95% Wilson interval '+range(yes,h):'No individual estimate yet.')
  show('guess',true);show('reveal',false);show('afterTrial',false)
 }
 function latest(id){present(rows.filter(r=>r[2]===id).sort((a,b)=>b[0].localeCompare(a[0]))[0])}
 $('identity').onchange=e=>latest(+e.target.value)
 $('shuffle').onclick=$('nextTrial').onclick=()=>present(rows[(rows.indexOf(current)+1+random(rows.length-1))%rows.length])
 for(const el of $('guess').querySelectorAll('[data-answer]'))el.onclick=()=>{
  const count=current[5],hit=(count>0)===(el.dataset.answer==='yes')
  show('guess',false);show('reveal',true);show('afterTrial',true)
  set('reveal',(hit?'You called it. ':'A different outcome. ')+(count?count+' response call'+(count===1?'':'s')+' recorded.':'No response calls recorded.')+' Across all 446 trials, '+percent(avg)+' had at least one.')
 }
 $('replayTrial').onclick=()=>{location.hash='forest';$('scenario').value=current[5]?'reply':'quiet';window.runFlight(current)}
 present(rows.find(r=>r[2]===19&&r[0]===rows.filter(t=>t[2]===19).map(t=>t[0]).sort().at(-1)))
}
function egypt(){
 const study=experiments.egypt
 const labels=['','Separation','Biting','Feeding','Fighting','Grooming','Isolation','Kissing','Landing','Mating protest','Threat-like','General','Sleep cluster']
 $('situation').innerHTML=[3,4,12,2,5,6,7,8,9,10,11,1].map(i=>'<option value="'+i+'">'+labels[i]+'</option>').join('')
 const render=()=>{
  const k=+$('situation').value,j=+$('before').value
  const n=j<0?study.context[k]:study.detail[k][j],p=j<0?study.base[k]:study.cond[k][j],count=total(n)
  $('behaviors').innerHTML=['Cower','Fly away','Stay','Crawl away'].map((l,i)=>'<div><div class="row"><span>'+l+'</span><span><b class="mint">'+percent(p[i])+'</b> · '+n[i]+' observed</span></div><div class="rail"><i style="width:'+100*p[i]+'%"></i>'+(count?'<b style="left:'+100*n[i]/count+'%"></b>':'')+'</div></div>').join('')
  set('caution',(count?count.toLocaleString('en-US')+' interactions. ':'No matches. Showing the broader estimate only. ')+(count&&count<30?'Small sample. ':'')+'Green is the estimate. White ticks mark the observed fraction when available.')
 }
 $('situation').onchange=$('before').onchange=render;render()
}
function evidence(){
 const {roost:r,detection:d,egypt:e,timing:t}=experiments
 const scores=(names,values,dec=4)=>'<div class="scores">'+values.map((x,i)=>'<div><span>'+names[i]+'</span><b>'+x.toFixed(dec)+'</b></div>').join('')+'</div>'
 $('benchmark').innerHTML='<article><h3>Who answers?</h3><div class="meta">Disc-winged bats · 446 trials · '+r.individuals+' roosting individuals</div>'+
 '<p>There were 191 silent trials. We held out each roosting individual in both roles. Grouping by inquiry rate did slightly worse than predicting the training average. This comparison uses whole-trial counts, so it cannot predict the response to one whistle.</p>'+
 scores(['Average','Inquiry rate'],r.metrics)+
 '<p>For '+r.history[0]+' repeat trials, using the roosting bat’s earlier behavior improved the Brier score compared with the average of past days. These are separate evaluations.</p>'+scores(['Past average','Individual history'],r.history.slice(1))+
 '<details><summary>Observed responses by inquiry rate</summary>'+r.bins.map(([n,h],i)=>'<p>'+['Under 5','5 to under 10','10 to under 20','20 or more'][i]+' per minute · '+h+' / '+n+' trials · '+percent(h/n)+'</p>').join('')+'<p>Year, group and repeated pairs may matter. Historical counts do not establish a fixed personality or the meaning of a call.</p></details></article>'+
 '<article><h3>Does the listener leave?</h3><div class="meta">Egyptian fruit bats · '+e.test.toLocaleString('en-US')+' interactions · '+e.people+' identified listeners</div>'+
 '<p>We held out one listener at a time, excluding its files and known appearances from training. The pre-call action helped predict whether the bat flew or crawled away. Lower Brier score means smaller probability errors.</p>'+scores(['Colony','Context','+ Arrival'],e.brier)+'</article>'+
 '<article><h3>When is the next syllable?</h3><p>Mean error in milliseconds across 161 intervals. The running median uses only earlier intervals in the same call. Another syllable is assumed.</p>'+scores(['Other bats','Last interval','Running median'],t,2)+'</article>'
 const details=document.createElement('details')
 details.innerHTML='<summary>Detector errors by individual</summary><table><thead><tr><th>Bat</th><th>Detected</th><th>False alarms</th></tr></thead><tbody>'+d.folds.map(([id,tn,fp,fn,tp])=>'<tr><td>'+id+'</td><td>'+tp+' / '+(tp+fn)+'</td><td>'+fp+' / '+(tn+fp)+'</td></tr>').join('')+'</tbody></table><p>Paired centers were selected from 19 clips, with one subject supplying almost half the test windows. Do not extrapolate these rates to field recordings.</p>'
 $('benchmark').nextElementSibling.append(details)
}
function film(){
 const cues=[[0,'Forest flight','forest'],[scenes[4],'Adjust the timing','studio'],[scenes[6],'Compare real calls','compare'],[scenes[107],'Recreate nine syllables','studio',0],[scenes[108],'Recreate seventeen syllables','studio',1],[scenes[9],'Meet the pair','profiles'],[scenes[14],'Predict a trial','trials'],[scenes[15],'See the results','research'],[scenes[17],'Generate a reply','talk'],[scenes[19],'Listen for echoes','echo'],[scenes[22],'Visit the colony','egypt'],[scenes[23],'Hear both bats','turns'],[scenes[24],'Return to the forest','forest']]
 const names=['Opening','Timing','Recordings','Short','Long','Pairs','Predict','Evidence','Whistle','Echoes','Israel','Duets','Forest']
 $('chapters').replaceChildren(...cues.map(([time],i)=>{const b=document.createElement('button');b.dataset.time=time;b.textContent=I18N.t(names[i]);return b}))
 let guided=false,last=0,saved=0
 const cue=t=>cues.filter(x=>x[0]<=t+.002).at(-1)
 const label=()=>{const c=cue(movie.currentTime);set('jump',I18N.t(c[1])+' ↗');set('cueLabel',guided?'Guided mode · Pause at each chapter, then try the scene or press play.':'Explore the current scene or jump to a chapter.')}
 $('interactive').onclick=()=>{guided=!guided;$('interactive').setAttribute('aria-pressed',String(guided));set('interactive',guided?'Auto-pause on ✓':'Pause for experiments');last=movie.currentTime;label()}
 movie.addEventListener('timeupdate',()=>{
  const t=movie.currentTime,c=cue(t)
  if(guided&&!movie.seeking&&last<c[0]&&c[0]<=t&&t-last<1.5)movie.pause()
  last=t;label()
 })
 function seek(t){
  if(movie.readyState)movie.currentTime=t
  else movie.addEventListener('loadedmetadata',()=>movie.currentTime=t,{once:true})
  last=t;movie.play().catch(()=>{})
 }
 for(const b of $('chapters').children)b.onclick=()=>seek(+b.dataset.time)
 $('jump').onclick=()=>{
  saved=movie.currentTime;const c=cue(saved);movie.pause();cinema.close();show('resume',true)
  if(c[2]==='studio'){$('reset').click();if(c[3]!=null)$('preset').children[c[3]].click()}
  if(c[2]==='profiles'){$('profileBat').value='40';$('profileBat').onchange()}
  location.hash=c[2];$(c[2]).scrollIntoView({block:'start'})
 }
 $('resume').onclick=()=>{stop();show('resume',false);cinema.showModal();seek(saved)}
 label()
}
// Strict, digest-checked reader for one public RDS. No R code is executed.
async function readRecordings(bytes){
 if(bytes.byteLength!==3800952)throw Error('Use the original response_calls.RDS archive (3.8 MB).')
 const hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),n=>n.toString(16).padStart(2,'0')).join('')
 if(hash!=='49c92fd7aa74f9b87100f0073f6089b05df73c91768899e2675852804a5e37c5')throw Error('This copy does not match the referenced archive.')
 const raw=await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()
 const d=new DataView(raw),waves=[]
 let p=33891
 for(let i=0;i<19;i++){
  if(i){let q=p;while(p<q+2000&&!(d.getInt32(p)===13&&d.getInt32(p+4)>80000&&d.getInt32(p+4)<150000))p++}
  const n=d.getInt32(p+4);p+=8
  const a=new Float32Array(n)
  for(let j=0;j<n;j++,p+=4)a[j]=d.getInt32(p)/32768
  waves.push(a)
 }
 return waves
}
function pairAudio(list,id){
 const end=calls[id].pulses.at(-1),duration=end[0]+end[1]
 const n=Math.round(400*(duration+4)),orig=list[id].slice(39200,39200+n)
 const fake=synth(buildReply(calls,id,id,0,178))
 const est=Float32Array.from({length:n},(_,i)=>{
  const at=176*960+i*2.4,j=Math.floor(at)
  return fake[j]+(fake[j+1]-fake[j])*(at-j)
 })
 if(orig.length!==n)throw Error('Incomplete clip')
 const tracks=[orig,est].map(x=>{
  const z=Float32Array.from(x,(v,i)=>v*Math.min(1,i/500,(x.length-i-1)/500))
  const rms=Math.sqrt(z.reduce((a,b)=>a+b*b,0)/z.length)||1
  return z.map(v=>v/rms)
 })
 const peak=Math.max(...tracks.map(t=>t.reduce((m,v)=>Math.max(m,Math.abs(v)),0)))
 const level=Math.min(.055,.50/peak)
 return tracks.map(t=>t.map(v=>v*level))
}
function ears(){
 let archive,idx=0,pair,deck,correct,heard,answers,player
 const button=(txt,fn,style='button outline')=>{const b=document.createElement('button');b.className=style;b.textContent=txt;b.onclick=fn;return b}
 function listen(x,b,finish){
  stop()
  const original=b.textContent
  ac??=new AudioContext()
  ac.resume().catch(()=>set('recStatus','Tap play again to enable sound.'))
  const buf=ac.createBuffer(1,x.length,20000);buf.copyToChannel(x,0)
  const src=ac.createBufferSource();src.buffer=buf;src.connect(ac.destination)
  player=src;source=src
  b.textContent='Playing…'
  const reset=()=>{b.textContent=original;player=null}
  src.onended=()=>{if(player===src){source=null;reset();finish?.()}}
  window.endClip=reset;src.start()
 }
 window.extraStop=()=>{if(player){player.onended=null;window.endClip()}window.stopFlight?.()}
 function trace(x,c){
  const k=c.getContext('2d');k.clearRect(0,0,c.width,c.height);k.strokeStyle='#79e6c2';k.beginPath()
  for(let i=0;i<c.width;i++){
   let m=0
   for(let j=Math.floor(i*x.length/c.width);j<(i+1)*x.length/c.width;j++)m=Math.max(m,Math.abs(x[j]))
   const d=Math.min(58,m*170)+1;k.moveTo(i,60-d);k.lineTo(i,60+d)
  }
  k.stroke()
 }
 const track=$('track')
 function compare(){
  stop();idx=+track.value;pair=pairAudio(archive,idx)
  $('twins').replaceChildren()
  for(const [i,txt] of ['Field recording','Reconstruction'].entries()){
   const box=document.createElement('div'),c=document.createElement('canvas')
   c.width=440;c.height=120;c.setAttribute('aria-label',txt+' waveform');trace(pair[i],c)
   const b=button('▶ '+txt,()=>listen(pair[i],b))
   box.append(c,b);$('twins').append(box)
  }
  set('recDescription','Archive bat '+calls[idx].bat+' · '+calls[idx].pulses.length+' syllables · '+(pair[0].length/20000).toFixed(2)+' s at 20×. The reconstruction uses this call’s measured contours. Both clips have matching RMS levels. Background noise can give the answer away.')
 }
 async function open(file){
  $('loadRec').disabled=$('archive').disabled=true
  set('recStatus','Opening the sound archive…')
  try{
   if(!window.DecompressionStream||!window.crypto?.subtle)throw Error('Use a recent browser over HTTPS for verified recordings.')
   let data
   if(file){if(file.size!==3800952)throw Error('Select the original response_calls.RDS.');data=await file.arrayBuffer()}
   else{
    const r=await fetch($('rdsLink').href,{credentials:'omit',referrerPolicy:'no-referrer',signal:AbortSignal.timeout(25000)})
    if(!r.ok)throw Error('Archive unavailable')
    data=await r.arrayBuffer()
   }
   archive=await readRecordings(data)
   track.innerHTML=calls.map((o,i)=>'<option value="'+i+'">Call '+(i+1)+' · Bat '+o.bat+'</option>').join('')
   track.value='16';track.onchange=compare;compare()
   show('openArchive',false);show('room',true)
   set('recStatus','19 recordings loaded · Archive verified')
  }catch(e){set('recStatus',e.message+'. Download the original RDS above and open it here, or try again online.')}
  finally{$('loadRec').disabled=$('archive').disabled=false}
 }
 $('loadRec').onclick=()=>open();$('archive').onchange=e=>{if(e.target.files[0])open(e.target.files[0]);e.target.value=''}
 $('scanReal').onclick=()=>{
  scan(archive[idx],400000)
  set('fileStatus','Recording '+(idx+1)+' · Training archive · descriptive analysis only.')
  location.hash='analyze'
 }
 window.useClosest=async id=>{
  stop();location.hash='compare';$('compare').scrollIntoView({block:'start'})
  if(!archive)await open()
  if(!archive)return
  $('backRoom').click();track.value=String(id);compare()
  $('twins').querySelector('button').click()
 }
 function next(){
  stop()
  const id=deck[answers.length],xy=pairAudio(archive,id)
  correct=random(2);heard=[false,false]
  show('advance',false);$('blindPair').replaceChildren()
  set('verdict','');set('round','ROUND '+(answers.length+1)+' / 5')
  const choices=[],plays=[]
  for(let i=0;i<2;i++){
   const arm='AB'[i],box=document.createElement('div')
   const b=button('▶ Play '+arm,()=>listen(xy[Number(i!==correct)],b,()=>{
    heard[i]=true;if(heard.every(Boolean))choices.forEach(k=>k.disabled=false)
   }),'button outline')
   const pick=button('Choose '+arm,()=>{
    if(!heard.every(Boolean)||!$('advance').hidden)return
    stop();answers.push([id+1,'AB'[correct],arm,Number(i===correct)])
    choices.forEach(k=>k.disabled=true)
    set('verdict',(i===correct?'Correct. ':'Listen again if you like. ')+'The field recording was '+ 'AB'[correct]+'.')
    set('advance',answers.length===5?'See my results':'Next round →')
    show('advance',true)
   },'button primary')
   pick.disabled=true
   b.addEventListener('click',()=>{if(!$('advance').hidden)heard=[false,false]})
   choices.push(pick);plays.push(b);box.append(b,pick);$('blindPair').append(box)
  }
 }
 function end(){
  stop();show('testRoom',false);show('summaryQuiz',true)
  const score=total(answers.map(row=>row[3]))
  set('grade',score+' of 5 correct')
  set('gradeNote','A random choice averages 2.5 out of five. Five rounds are too few to reliably measure your ability.')
  const c=$('consent'),b=$('contribute')
  c.checked=false;c.disabled=false;b.disabled=true
  show('consentBox',location.origin==='https://yonidavidson.github.io')
  set('shared',location.origin==='https://yonidavidson.github.io'?'':'Offline or preview session. Your score stays here.')
  c.onchange=()=>b.disabled=!c.checked
  b.onclick=async()=>{
   if(!c.checked||b.disabled)return
   b.disabled=c.disabled=true
   const url='https://batchat-field-lab.yonidavidson.chatgpt.site/score'
   const opts=()=>({credentials:'omit',referrerPolicy:'no-referrer',signal:AbortSignal.timeout(12000)})
   set('shared','Adding your score…')
   try{
    const r=await fetch(url,{...opts(),method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({consent:true,correct:score})})
    if(!r.ok||!(await r.json()).added)throw Error()
   }catch{set('shared','No confirmation received. Your score is still shown locally. No automatic retry.');return}
   set('shared','Thank you. Your score was added to the totals.')
   try{
    const result=await (await fetch(url,opts())).json()
    if(result.sessions>=10)set('shared','Score added. Across '+result.sessions+' contributed sessions, '+percent(result.correct/(result.sessions*5))+' of guesses were correct. Repeat visits can count.')
    else if(result.minimum)set('shared','Score added. Group totals appear after 10 sessions.')
   }catch{}
  }
  $('csv').onclick=()=>{
   const a=document.createElement('a');a.download='BatChat-listening.csv'
   a.href=URL.createObjectURL(new Blob(['archive_call,recording,choice,correct\n'+answers.map(x=>x.join(',')).join('\n')+'\n'],{type:'text/csv'}))
   a.click();setTimeout(()=>URL.revokeObjectURL(a.href),4000)
  }
 }
 $('advance').onclick=()=>answers.length===5?end():next()
 $('quiz').onclick=()=>{
  const ids=shuffle([...new Set(calls.map(c=>c.bat))]).slice(0,5)
  deck=ids.map(id=>shuffle(calls.map((_,i)=>i).filter(i=>calls[i].bat===id))[0])
  answers=[];show('room',false);show('testRoom',true);next()
 }
 $('backRoom').onclick=$('quit').onclick=()=>{stop();show('room',true);show('summaryQuiz',false);show('testRoom',false);answers=[];set('shared','')}
}
function boot(){
 trials();egypt();evidence();film();ears()
 const links=[...$('trail').querySelectorAll('a:not(#toTop)')]
 const menu=$('jumpMenu')
 for(const link of links)menu.add(new Option(link.textContent,link.hash))
 menu.onchange=()=>{
  const target=menu.value.slice(1)
  menu.blur();location.hash=target
  $(target).scrollIntoView({block:'start'})
 }
 $('trail').classList.add('ready')
 if('IntersectionObserver' in window){
  const io=new IntersectionObserver(changes=>{
   const a=changes.find(x=>x.isIntersecting)
   if(a)for(const link of links){
    const match=link.hash==='#'+a.target.id
    link.classList.toggle('selected',match)
    if(match&&document.activeElement!==menu)menu.value=link.hash
   }
  },{rootMargin:'-14% 0px -58% 0px'})
  links.forEach(link=>io.observe($(link.hash.slice(1))))
 }
}
if(window.readyLab)boot();else window.addEventListener('labready',boot,{once:true})
})()
