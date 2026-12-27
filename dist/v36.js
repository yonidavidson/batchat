// Observed rows and predicted columns in data/v36/results.json.
// Order in both dimensions: feeding, mating protest, perch display, sleep cluster.
'use strict'
;(()=>{
 const data={"16":{"full":[[250,17,14,30],[14,61,20,37],[1,0,13,11],[453,522,469,2815]],"sound":[[159,52,27,73],[27,54,16,35],[0,5,7,13],[477,769,433,2580]],"ssl":[[226,30,24,31],[27,50,17,38],[0,4,7,14],[647,731,502,2379]],"sequence":[[240,14,14,43],[17,63,18,34],[2,0,9,14],[391,547,445,2876]],"order":[[230,19,10,52],[22,59,9,42],[0,2,10,13],[299,557,354,3049]],"no_gaps":[[230,42,11,28],[12,69,19,32],[1,2,9,13],[533,582,515,2629]],"gaps":[[155,20,37,99],[26,65,21,20],[21,1,1,2],[1130,1048,755,1326]],"combined":[[268,10,24,9],[32,60,7,33],[7,0,11,7],[316,781,295,2867]],"timed":[[289,1,9,12],[19,63,18,32],[7,0,13,5],[201,514,363,3181]],"v33":[[228,59,13,11],[65,54,7,6],[7,7,7,4],[1445,1858,529,427]]},"17":{"full":[[214,9,23,45],[49,286,17,173],[6,9,16,19],[531,1102,654,4216]],"sound":[[126,80,9,76],[58,178,51,238],[6,16,8,20],[652,1036,683,4132]],"ssl":[[177,30,7,77],[71,235,59,160],[4,19,14,13],[731,1375,1201,3196]],"sequence":[[187,23,41,40],[44,284,18,179],[8,8,14,20],[649,1089,633,4132]],"order":[[152,52,8,79],[53,214,11,247],[5,12,11,22],[507,1177,446,4373]],"no_gaps":[[186,13,9,83],[71,247,32,175],[5,12,19,14],[561,1219,952,3771]],"gaps":[[96,25,131,39],[18,292,25,190],[10,6,14,20],[1579,1477,817,2630]],"combined":[[207,46,23,15],[10,296,8,211],[3,20,11,16],[191,1353,329,4630]],"timed":[[233,10,30,18],[15,338,8,164],[3,15,15,17],[180,1259,401,4663]],"v33":[[127,80,18,66],[121,150,87,167],[8,21,12,9],[883,1415,978,3227]]}}
 const intervals={"16":{"sound":[8.5294695,36.393346],"combined":[-4.1753154,22.4986756],"sequence":[1.5003029,17.0281271],"ssl":[5.6928651,23.4774186],"no_gaps":[0.7973315,17.3058],"order":[-2.426214,18.800629]},"17":{"sound":[0.5459534,23.510931],"combined":[-4.2639524,4.5529846],"sequence":[0.6498915,10.7713044],"ssl":[2.6232782,13.8895171],"no_gaps":[-3.3485115,6.236203],"order":[4.1035137,13.9607732]}}
 const get=id=>document.getElementById('v36-'+id)
 const tr=(en,he)=>I18N.he?he:en
 const labels=['Feeding','Mating protest','Perch display','Sleep cluster'].map(I18N.t)
 const sum=values=>values.reduce((a,b)=>a+b,0)
 const num=value=>value.toLocaleString('en-US')
 const pct=(value,digits=2)=>value.toFixed(digits)+'%'
 const number=value=>'<bdi dir="ltr">'+value+'</bdi>'
 const signed=value=>number((value>0?'+':'')+value.toFixed(2))
 const accuracy=matrix=>sum(matrix.map((row,i)=>25*row[i]/sum(row)))
 const falseSleep=matrix=>sum(matrix.slice(0,3).map(row=>row[3]))
 const name={
  full:tr('v36 · Sound, order and gaps','גרסה 36 · קול, סדר ומרווחים'),
  sound:tr('v35 · Single call, no clock','גרסה 35 · קריאה בודדת ללא שעה'),
  ssl:tr('Self-supervision, single call','למידה עצמית, קריאה בודדת'),
  sequence:tr('Earlier calls, no self-supervision','קריאות קודמות ללא למידה עצמית'),
  order:tr('Sound + order · 4 and 24 calls','קול וסדר · 4 ו־24 קריאות'),
  no_gaps:tr('v36 · Both models, no gaps','גרסה 36 · שני המודלים ללא מרווחים'),
  gaps:tr('Gaps alone','מרווחים בלבד'),
  timed:tr('v36 · Add the time of day','גרסה 36 · עם שעת ההקלטה'),
  combined:tr('v35 · Sound and time of day','גרסה 35 · קול ושעת ההקלטה'),
  v33:tr('v33 · Original encoder','גרסה 33 · המקודד המקורי')
 }
 const short={
  sound:tr('v35 · Audio','גרסה 35 · קול'),
  ssl:tr('Single call','קריאה בודדת'),
  sequence:tr('No pretraining','ללא אימון מקדים'),
  order:tr('Sound + order','קול וסדר'),
  no_gaps:tr('No gaps','ללא מרווחים'),
  gaps:tr('Gaps only','מרווחים בלבד'),
  timed:tr('v36 · With clock','גרסה 36 · שעה'),
  combined:tr('v35 · Time + audio','גרסה 35 · שעה וקול'),
  v33:tr('v33','גרסה 33')
 }
 const notes={
  sound:tr('The acoustic baseline scores each call in isolation using five sets of sound measurements.',
   'המודל הקודם מסווג כל קריאה בנפרד לפי חמש קבוצות של מאפיינים קוליים.'),
  ssl:tr('This version learned sound patterns before classification, then used a single call at a time.',
   'גרסה זו למדה דפוסים בצליל לפני הסיווג, ואז בחנה כל קריאה בנפרד.'),
  sequence:tr('This control replaces the learned patterns with principal components of the acoustic features and removes the neural network.',
   'בבדיקה הזו החלפנו את הדפוסים שנלמדו בלמידה עצמית ברכיבים עיקריים של המאפיינים הקוליים והסרנו את הרשת העצבית.'),
  order:tr('This part of the model uses the sound of the current call and the previous 4 and 24 calls in order, without measuring the gaps.',
   'חלק זה במודל משתמש בצליל הקריאה הנוכחית ובסיכומים של 4 ושל 24 הקריאות הקודמות לפי הסדר, בלי למדוד את המרווחים.'),
  no_gaps:tr('Both models keep the order of the calls. We removed the intervals and stopped weighting previous calls by the elapsed time.',
   'שני המודלים מקבלים את סדר הקריאות. הסרנו את המרווחים בין הקריאות ואת השקלול לפי הזמן שחלף.'),
  gaps:tr('This control uses only the spacing of previous calls. It cannot hear any of the recordings.',
   'בבדיקה הזו סיפקנו למודל רק את המרווחים בין הקריאות, ללא הצליל עצמו.'),
  timed:tr('We gave the same v36 model the daily patterns learned for each setting from the training group, as in v35.',
   'כמו בגרסה 35, הוספנו למודל את הדפוס היומי של כל מצב לפי קבוצת האימון.'),
  combined:tr('This v35 model also receives the time of day. It can use the lab schedule to identify the setting.',
   'בגרסה זו המודל מקבל גם את שעת ההקלטה ויכול להיעזר בסדר היום במעבדה.'),
  v33:tr('The original encoder used a single call and learned to predict upcoming sound frames.',
   'המקודד המקורי השתמש בקריאה בודדת ולמד לחזות את המשך הצליל.')
 }
 let test=16,reference='sound'
 function compare(key){
  reference=key
  const full=data[test].full,ref=data[test][key]
  for(const button of get('models').querySelectorAll('button')){
   button.setAttribute('aria-pressed',button.dataset.model===key)
  }
  const difference=accuracy(full)-accuracy(ref)
  get('change').innerHTML='<div>'+tr('Change in balanced accuracy','שינוי בדיוק המאוזן')+
   '</div><strong>'+signed(difference)+' <small>'+tr('points','נקודות אחוז')+'</small></strong>'
  const score=(model,i)=>{
   const row=model[i]
   return '<td>'+number(num(row[i])+' / '+num(sum(row)))+number(pct(100*row[i]/sum(row),1))+'</td>'
  }
  get('classes').innerHTML='<table><thead><tr><th scope="col">'+tr('Correct calls','זיהויים נכונים')+
   '</th><th scope="col">'+number('BatChat v36')+'</th><th scope="col">'+short[key]+'</th></tr></thead><tbody>'+
    [3,0,1,2].map(i=>'<tr data-context="'+i+'"><th scope="row">'+labels[i]+'</th>'+score(full,i)+score(ref,i)+'</tr>').join('')+
    '</tbody></table>'
  const neg=num(sum(full.slice(0,3).map(sum)))
  const fp=num(falseSleep(full)),old=num(falseSleep(ref))
  get('insight').innerHTML='<strong>'+tr(
   'Of '+neg+' other calls, v36 marked '+fp+' as sleep by mistake. The comparison model marked '+old+'.',
   'מתוך '+neg+' הקריאות האחרות גרסה 36 סיווגה בטעות '+fp+' כשינה, לעומת '+old+' במודל ההשוואה.')+'</strong> '+notes[key]
  const bounds=intervals[test][key]
  const ci=get('ci')
  ci.hidden=!bounds
  if(bounds){
   const range=number('['+bounds.map(v=>(v>=0?'+':'')+v.toFixed(1)).join(', ')+']')
   ci.innerHTML=tr('Resampling five callers gives a 95% interval of '+range+' points for the change.',
    'בדגימה חוזרת של חמשת העטלפים התקבל רווח סמך של 95% לשינוי, '+range+' נקודות אחוז.')
   if(bounds[0]<=0&&bounds[1]>=0)ci.innerHTML+=tr(' It includes zero, so the advantage is uncertain.',' הרווח כולל אפס, ולכן אין ודאות שיש יתרון.')
  }
  const count=num(sum(full[3].slice(0,3)))
  const explain=tr(
   'Researchers observed '+num(sum(full[3]))+' interactions in the sleep cluster. BatChat v36 missed '+count+'. Here are the three settings it predicted for them.',
   'החוקרים תיעדו '+num(sum(full[3]))+' מפגשים בקבוצת השינה. גרסה 36 החמיצה '+count+' מהם. כך התחלקו התחזיות השגויות בין שלושת המצבים האחרים.')
  const missed=(a,label)=>'<div><h4>'+label+'</h4>'+[0,1,2].map(i=>{
   const v=a[3][i]
   return '<div class="v36-missed"><span>'+labels[i]+'</span>'+number(num(v))+'</div>'
  }).join('')+'</div>'
  get('breakdown').innerHTML='<p class="v34-fine">'+explain+'</p>'+missed(full,number('BatChat v36'))+missed(ref,short[key])
 }
 function show(group){
  test=group
  const source=test===16?17:16
  const d=data[test],size=num(sum(d.full.map(sum)))
  get('16').setAttribute('aria-pressed',test===16)
  get('17').setAttribute('aria-pressed',test===17)
  const single=pct(accuracy(d.ssl)),full=pct(accuracy(d.full)),sequence=pct(accuracy(d.sequence))
  get('cohort').innerHTML=tr(
   'We trained on group '+source+' and tested '+size+' calls from five other bats in group '+test+'. Balanced accuracy reached <strong>'+full+'</strong>. It fell to '+single+' without earlier calls and to '+sequence+' without self-supervision.',
   'אימנו על קבוצה '+source+' ובדקנו '+size+' קריאות של חמישה עטלפים אחרים בקבוצה '+test+'. הדיוק המאוזן הגיע ל־<strong>'+full+'</strong>. ללא קריאות קודמות הוא ירד ל־'+single+', וללא למידה עצמית ל־'+sequence+'.')
  get('models').innerHTML=['full','sound','ssl','sequence','order','no_gaps','gaps','v33','timed','combined'].map(k=>{
   const rate=accuracy(d[k])
   const tag=k==='full'?'div':'button'
   return '<'+tag+' class="v36-model" data-model="'+k+'"><span class="v36-label"><span>'+name[k]+'</span>'+
    number(pct(rate))+'</span><span class="v36-rail" aria-hidden="true"><i style="width:'+rate+'%"></i></span></'+tag+'>'
  }).join('')
  for(const button of get('models').querySelectorAll('button'))button.onclick=()=>compare(button.dataset.model)
  compare(reference)
 }
 get('question').textContent=tr('Which model did best in group 16?', 'איזה מודל הצליח הכי הרבה בקבוצה 16?')
 get('selection').textContent=tr('We compared 100 combinations without time of day. One scored 61.86% in group 16 but fell to 54.52% in group 17. We chose the highest average across both groups, 58.69%. It scored 61.17% and 56.21%.',
  'השווינו 100 שילובים בלי שעת ההקלטה. אחד מהם הגיע ל־61.86% בקבוצה 16, אבל ירד ל־54.52% בקבוצה 17. בחרנו בשילוב עם הממוצע הגבוה ביותר בשתי הקבוצות, 58.69%. הוא הגיע ל־61.17% ול־56.21%.')
 get('alternative').textContent=tr('A close second used three history windows and gave both models equal weight. In group 16 it detected 3,110 sleep calls with 88 false alerts. That is 295 more detections and 10 more false alerts than our choice. It scored 61.23% in group 16 and 56.06% in group 17.',
  'השילוב שהגיע למקום השני נתן לשני המודלים משקל שווה והשתמש בשלושה חלונות זמן. בקבוצה 16 הוא זיהה 3,110 קריאות שינה עם 88 זיהויי שווא. אלה 295 זיהויים נכונים נוספים במחיר של 10 זיהויי שווא נוספים. הדיוק המאוזן שלו היה 61.23% בקבוצה 16 ו־56.06% בקבוצה 17.')
 get('16').onclick=()=>show(16)
 get('17').onclick=()=>show(17)
 show(16)

 const stages=[
  [tr('Reconstruct a hidden sound','שחזור צליל חסר'),tr('We hid tiny slices of each call. A neural network used the surrounding sound to reconstruct their acoustic features. We used recordings from both groups for this step, without any behavior labels.',
   'הסתרנו קטעי צליל קצרים מכל קריאה. רשת עצבית למדה לשחזר את המאפיינים שלהם בעזרת הצלילים הסמוכים. בשלב הזה השתמשנו בהקלטות משתי הקבוצות ללא תוויות התנהגות.')],
  [tr('Find repeating patterns','זיהוי דפוסים חוזרים'),tr('A second model learned which features persist across neighboring calls in the training group. It compared each call with up to 12 earlier calls and measured intervals across as many as 32.',
   'מודל שני למד אילו מאפייני קול חוזרים בקריאות סמוכות בקבוצת האימון. הוא השווה כל קריאה לעד 12 קריאות קודמות ומדד מרווחים לאורך רצף של עד 32 קריאות קודמות.')],
  [tr('Test in another colony','מבחן במושבה אחרת'),tr('Only the training colony supplied labels for the four behaviors. We combined the two models, giving twice as much weight to the second one, then tested on the other colony and reversed the roles.',
   'לסיווג ארבעת המצבים השתמשנו רק בתוויות ממושבת האימון. שילבנו את התחזיות ונתנו למודל השני משקל כפול. בדקנו את התוצאה במושבה האחרת ואז החלפנו בין הקבוצות.')]
 ]
 get('steps').innerHTML=stages.map(([title,body],index)=>'<div><b>0'+(index+1)+'</b><h3>'+title+'</h3><p>'+body+'</p></div>').join('')
 // The marks show four actual predecessors of demo 251571, ordered by start.
 const gaps=[67, 51, 23, 13, 0]
 const timingModes=['order','full','timed']
 const descriptions={
  order:tr('This model uses sound and the order of calls. This branch summarizes the previous 4 and 24 calls, regardless of how far apart they were.',
   'בחלק הזה של המודל סיכמנו את הצלילים של 4 ושל 24 הקריאות הקודמות לפי סדר ההקלטה, בלי למדוד את הזמן שחלף ביניהן.'),
  full:tr('Four calls in the test set started 67, 51, 23 and 13 seconds before the sample. The full v36 model combines a sequence of calls with intervals like these. It never receives the time of day.',
   'ארבע קריאות במאגר התחילו 67, 51, 23 ו־13 שניות לפני הדוגמה. גרסה 36 לומדת מסדר הקריאות וממרווחים כאלה, בלי לקבל את שעת ההקלטה.'),
  timed:tr('The same sequence can occur at any hour. Here we also told the model when in the day each call was recorded. Its score may reflect a shared lab schedule.',
   'אותו רצף יכול להופיע בכל שעה. בבדיקה הזאת מסרנו למודל גם באיזו שעה ביממה הוקלטה כל קריאה. התוצאה עשויה לשקף את סדר היום המשותף במעבדה.')
 }
 function timing(key){
  for(const k of timingModes)get(k).setAttribute('aria-pressed',key===k)
  const order=key==='order'
  const timeline=get('line')
  Array.from(timeline.children).forEach((mark,i)=>{
   mark.style.left=(order?i*25:100-100*gaps[i]/gaps[0])+'%'
   mark.textContent=order?String(i+1):(i===4?'0':'−'+gaps[i])+tr(' s',' ש׳')
  })
  for(const group of [16,17])get('ba'+group).textContent=pct(accuracy(data[group][key]))
  get('note').textContent=descriptions[key]
 }
 for(const key of timingModes)get(key).onclick=()=>timing(key)
 timing('full')
 get('time').innerHTML=tr('Adding the hour raised group 16 balanced accuracy to <strong>66.84%</strong>. This model found 3,181 sleep calls, up from 2,867 with v35 and its clock. Both had 49 false sleep alerts. But shifting timestamps six hours dropped the new score to 49.30%, while the version using only relative intervals stayed at 61.17%. <a href="#approach">Try the earlier clock test</a>.',
  'הוספת השעה העלתה את הדיוק המאוזן בקבוצה 16 ל־<strong>66.84%</strong>. כך זיהינו 3,181 קריאות שינה, לעומת 2,867 בגרסה 35 עם שעה. בשני המקרים היו 49 זיהויי שווא של שינה. כשהזזנו את השעון בשש שעות ירד הדיוק בגרסה החדשה ל־49.30%, ואילו המודל שמסתמך על מרווחים בלבד להערכת הזמן נשאר ב־61.17%. <a href="#approach">נסו את מבחן השעון הקודם</a>.')
 get('feeding').textContent=tr('We retrained the same model on two groups of adults. Without the hour of day it improved on v35 audio from 42.26% to 44.37% in group 9 and from 36.27% to 38.78% in group 10. It missed nearly every feeding call, finding just 4 of 237 and 0 of 19, respectively.',
  'אימנו את אותו מודל מחדש בשתי קבוצות בוגרים. ללא שעת ההקלטה, בהשוואה לגרסה 35 לפי קול בלבד, הדיוק המאוזן עלה בקבוצה 9 מ־42.26% ל־44.37% ובקבוצה 10 מ־36.27% ל־38.78%. המודל החמיץ כמעט את כל קריאות האכילה וזיהה רק 4 מתוך 237 בקבוצה 9 ואף אחת מ־19 בקבוצה 10.')
 get('week').textContent=tr('We also ran pretraining only in the training colony, then calibrated on one unlabeled week in the new colony. With 32 calls for calibration in group 16, we scored 48.89% on 4,695 later calls, up from 42.71% for v35 audio. We detected just 1 of 25 perch displays. With 95 calls in group 17, we scored 56.28% on the remaining 7,274 calls, up from 41.12%.',
  'בניסוי נפרד ביצענו את האימון המקדים רק במושבת האימון. לכיול השתמשנו בשבוע הראשון במושבת המבחן, בלי תוויות. בקבוצה 16 כיילנו לפי 32 קריאות. הדיוק המאוזן ב־4,695 הקריאות הבאות עלה מ־42.71% בגרסה 35 לפי קול בלבד ל־48.89%, אבל זיהינו רק איום אחד מתוך 25. בקבוצה 17 כיילנו לפי 95 קריאות והדיוק המאוזן ב־7,274 הקריאות הבאות עלה מ־41.12% ל־56.28%.')
 get('limits').textContent=tr('In our main comparison we used the full batch of unlabeled recordings for pretraining and calibration. A single first call is insufficient. We compared many models on two groups at the same lab, so an independent test at another facility is still needed.',
  'בהשוואה המרכזית השתמשנו בכל ההקלטות ללא תוויות לאימון המקדים ולכיול. קריאה ראשונה אחת אינה מספיקה. בדקנו מודלים רבים על שתי קבוצות באותה מעבדה, ולכן נחוץ מבחן עצמאי במעבדה אחרת.')

 // Reuse the public half-speed demo from the lab. No audio loads before a tap.
 const button=get('listen'),icon=button.querySelector('i')
 const original=get('sample-title').textContent
 const playText=button.getAttribute('aria-label')
 let epoch=0,raf=0,player,samples
 function cancel(){
  ++epoch
  if(player){player.onended=null;player.stop();player.disconnect();player=null}
  cancelAnimationFrame(raf)
  button.setAttribute('aria-pressed','false')
  button.setAttribute('aria-label',playText)
  get('progress').setAttribute('width',0)
  get('sample-title').textContent=original
  icon.className='play'
 }
 window.addEventListener('pagehide',cancel)
 document.addEventListener('visibilitychange',()=>{if(document.hidden)cancel()})
 document.addEventListener('click',event=>{if(!button.contains(event.target)&&button.getAttribute('aria-pressed')==='true')cancel()},true)
 async function load(){
  const bank=window.BAT_PACK?Uint8Array.from(atob(window.BAT_PACK.colonyPCM),c=>c.charCodeAt(0)).buffer:
    await fetch('colony.pcm').then(r=>{if(!r.ok)throw Error();return r.arrayBuffer()})
  const pcm=new Int16Array(bank,2*493362,48000)
  const peak=pcm.reduce((m,v)=>Math.max(m,Math.abs(v)),1)
  return Float32Array.from(pcm,v=>v*.24/peak)
 }
 button.onclick=async()=>{
  if(button.getAttribute('aria-pressed')==='true'){cancel();return}
  stop()
  const ticket=++epoch
  icon.className='stop'
  button.setAttribute('aria-pressed','true')
  button.setAttribute('aria-label',tr('Stop playback','עצירת השמעה'))
  get('sample-title').textContent=tr('Loading audio…','טוענים את ההקלטה…')
  try{
   ac??=new AudioContext()
   await ac.resume()
   samples??=await load()
   if(ticket!==epoch)return
   const buffer=ac.createBuffer(1,samples.length,32000)
   buffer.copyToChannel(samples,0)
   player=ac.createBufferSource()
   player.playbackRate.value=.5
   player.buffer=buffer
   player.connect(ac.destination)
   player.onended=cancel
   const start=ac.currentTime
   player.start()
   get('sample-title').textContent=original
   const tick=()=>{
    get('progress').setAttribute('width',Math.min(360,180*(ac.currentTime-start)/buffer.duration))
    raf=requestAnimationFrame(tick)
   }
   tick()
  }catch{
   if(ticket!==epoch)return
   cancel()
   get('sample-title').textContent=tr('Audio unavailable · Retry','השמע לא זמין · נסו שוב')
  }
 }

 const dialog=get('cinema'),film=get('film')
 const track=film.querySelector('track[srclang="'+(I18N.he?'he':'en')+'"]')
 track.default=true
 get('watch').onclick=()=>{
  stop()
  dialog.showModal()
  if(!film.getAttribute('src'))film.src='sequence-v36.mp4?v=3600000001'
  if(track.track)track.track.mode='showing'
  film.play().catch(()=>{})
 }
 get('close').onclick=()=>dialog.close()
 dialog.onclose=()=>film.pause()
 film.onerror=()=>{get('film-error').hidden=false}
})()
