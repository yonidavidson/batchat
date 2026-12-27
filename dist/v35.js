// Aggregate counts from the cross-colony experiments. Each vector contains correct
// classifications for feeding, mating protest, perch display and the sleep cluster.
'use strict'
;(()=>{
 const get=id=>document.getElementById('v35-'+id)
 const tr=(en,he)=>I18N.he?he:en
 const data={
  "16":{"total":[311,132,25,4259],"v33":[228,54,7,427],"sound":[159,54,7,2580],"clock":[258,52,3,2114],"combined":[268,60,11,2867],"shifted":[101,33,8,2348],"source":[296,71,5,1689],"fp":{"v33":21,"sound":121,"clock":27,"combined":49,"shifted":118,"source":15,"timedHierarchy":13,"hierarchy":43},"uncertainty":{"v33":[7.403586,25.760644],"clock":[-0.998041,19.05274],"sound":[10.122093,18.20994],"source":[2.304054,15.319239]},"recovered":2493,"lost":53,"week":59.281859,"timedHierarchy":[289,76,6,1499],"hierarchy":[222,78,3,1092]},
  "17":{"total":[291,525,50,6503],"v33":[127,150,12,3227],"sound":[126,178,8,4132],"clock":[175,356,2,3982],"combined":[207,296,11,4630],"shifted":[101,132,7,3830],"source":[210,254,18,4280],"fp":{"v33":242,"sound":334,"clock":175,"combined":242,"shifted":431,"source":251,"timedHierarchy":300,"hierarchy":333},"uncertainty":{"v33":[14.180102,20.342388],"clock":[1.93664,14.456666],"sound":[4.809906,19.193686],"source":[-2.053368,1.524321]},"recovered":1965,"lost":562,"week":54.592159,"timedHierarchy":[244,127,20,4428],"hierarchy":[203,107,5,3977]}
 }
 const references={
  v33:tr('v33 · Original encoder','גרסה 33 · המקודד המקורי'),
  sound:tr('Sound alone','קול בלבד'),
  clock:tr('Time of day alone','שעת ההקלטה בלבד'),
  source:tr('Without colony calibration','ללא התאמה למושבה'),
  shifted:tr('Clock shifted by 6 hours','שעון מוזז בשש שעות'),
  timedHierarchy:tr('Hierarchy + time','מודל היררכי ושעה'),
  hierarchy:tr('v34 · Three training groups','גרסה 34 · שלוש קבוצות אימון'),
  always:tr('Always predict sleep','תמיד מנבאים שינה')
 }
 const short={
  v33:tr('Original v33','גרסה 33'),
  source:tr('Uncalibrated','ללא התאמה'),
  shifted:tr('6 hours later','שש שעות אחרי'),
  timedHierarchy:tr('Hierarchy + time','מודל היררכי ושעה'),
  hierarchy:tr('v34 hierarchy','מודל היררכי 34'),
  sound:tr('Sound alone','קול בלבד'),
  clock:tr('Time alone','שעה בלבד'),
  always:tr('Sleep only','שינה בלבד')
 }
 const labels=['Feeding','Mating protest','Perch display','Sleep cluster'].map(I18N.t)
 const num=x=>x.toLocaleString('en-US')
 const pct=(x,d=1)=>x.toFixed(d)+'%'
 const plus=x=>(x>0?'+':'')+num(x)
 const ltr=x=>'<bdi dir="ltr">'+x+'</bdi>'
 const sum=values=>values.reduce((a,b)=>a+b,0)
 const score=(correct,total)=>sum(correct.map((n,i)=>25*n/total[i]))
 const count=(value,total,isRef)=>{
  const rate=100*value/total
  const label=isRef?short[get('base').value]:'BatChat v35'
  return '<div class="'+(isRef?'v35-ref':'v35-main')+'" role="group" aria-label="'+label+'"><div class="v35-tally">'+ltr(num(value)+' / '+num(total))+ltr(pct(rate))+'</div>'+
   '<div class="v35-track" aria-hidden="true"><i style="--rate:'+rate+'%"></i></div></div>'
 }
 let test=16
 function show(group){
  test=group
  const ref=get('base').value
  const {total,combined:current,fp}=data[group]
  const before=ref==='always'?[0,0,0,total[3]]:data[group][ref]
  const n=sum(total),a=score(current,total),b=score(before,total)
  const delta=ltr((a>b?'+':'')+(a-b).toFixed(2))
  get('16').setAttribute('aria-pressed',group===16)
  get('17').setAttribute('aria-pressed',group===17)
  const source=group===16?17:16
  get('cohort').textContent=tr(
   'We trained on group '+source+' and tested '+num(n)+' calls from group '+group+'. The groups shared no bats. We ranked sounds across the whole test colony without using its labels.',
   'אימנו על קבוצה '+source+' ובדקנו '+num(n)+' קריאות מקבוצה '+group+'. אין עטלפים משותפים לשתי הקבוצות. דירגנו את מאפייני הקול בכל מושבת המבחן בלי להשתמש בתוויות שלה.')
  get('head').innerHTML='<div><span>'+tr('Balanced accuracy','דיוק מאוזן')+'</span><b class="v35-diff">'+delta+' '+tr('points','נקודות אחוז')+'</b></div>'+
   '<div class="v35-main"><span><bdi dir="ltr">BatChat v35</bdi></span><strong>'+ltr(pct(a,2))+'</strong></div>'+
   '<div class="v35-ref"><span>'+short[ref]+'</span><strong>'+ltr(pct(b,2))+'</strong></div>'
  get('bars').innerHTML=[3,2,0,1].map(i=>{
   const diff=current[i]-before[i]
   return '<div class="v35-pair" data-observed="'+i+'"><div><h4>'+labels[i]+'</h4><small>'+tr('Difference','הפרש')+' '+ltr(plus(diff))+'</small></div>'+
    count(current[i],total[i],false)+count(before[i],total[i],true)+'</div>'
  }).join('')
  const note={
   v33:tr('The new model recognized '+num(data[group].recovered)+' sleep calls that v33 missed, but missed '+num(data[group].lost)+' that v33 caught. All five bats improved on sleep.',
    'המודל החדש זיהה '+num(data[group].recovered)+' קריאות שינה שגרסה 33 פספסה, והחמיץ '+num(data[group].lost)+' שהיא זיהתה. שיעור הזיהוי עלה אצל כל חמשת העטלפים.'),
   source:tr('We standardized sounds using training statistics alone. This control requires no recordings from other members of the test colony.',
    'בבדיקה הזאת תקננו את מאפייני הקול לפי נתוני האימון בלבד. אין צורך בהקלטות נוספות ממושבת המבחן.'),
   shifted:tr('We moved every test timestamp six hours forward. The sound stayed exactly the same.',
    'הזזנו את השעה של כל קריאת מבחן שש שעות קדימה. הצליל נשאר זהה.'),
   timedHierarchy:tr('This model keeps the earlier perch predictions and uses sound and time to decide between sleep, feeding and mating protests. It uses training data from one group.',
    'המודל הזה משמר את תחזיות האיום של מודל קודם ומשתמש בצליל ובשעה כדי להכריע בין שינה, אכילה והתנגדות להזדווגות. הוא מתאמן על קבוצה אחת.'),
   hierarchy:tr('The earlier hierarchy trained on groups '+source+', 1 and 2 and decided on sleep first. The training sets differ.',
    'המודל ההיררכי הקודם התאמן על קבוצות '+source+', 1 ו־2 והכריע קודם אם הקריאה קשורה לשינה. קבוצות האימון שונות.'),
   sound:tr('This control uses the sound of each call without the recording time.',
    'בבדיקה הזאת השתמשנו רק בצליל של כל קריאה, בלי שעת ההקלטה.'),
   clock:tr('This control predicts the setting from the recording time alone. It never hears the call.',
    'בבדיקה הזאת המודל מקבל רק את שעת ההקלטה ומנבא את המצב בלי לשמוע את הקריאה.'),
   always:tr('This illustration labels every call as sleep. It gets every sleeping-group interaction right and misses all three other settings.',
    'בהמחשה הזו כל קריאה מסווגת כשינה. כך מזהים את כל הקריאות בקבוצת השינה ומפספסים את כל הקריאות בשלושת המצבים האחרים.')
  }
  const negatives=n-total[3]
  const previous=ref==='always'?negatives:fp[ref]
  const falseCalls=tr('Of '+num(negatives)+' calls outside the sleep cluster, BatChat v35 labeled '+num(fp.combined)+' as sleep, compared with '+num(previous)+' for the alternative.',
    'מתוך '+num(negatives)+' קריאות מחוץ לקבוצת השינה, גרסה 35 סיווגה בטעות '+num(fp.combined)+' כשינה לעומת '+num(previous)+' במודל ההשוואה.')
  const interval=data[group].uncertainty[ref]
  const confidence=interval?'<br>'+tr('Paired 95% interval for the change in balanced accuracy, resampling callers','רווח סמך של 95% לשינוי בדיוק המאוזן בדגימה חוזרת של עטלפים')+
   ' '+ltr('['+interval.map(v=>(v>0?'+':'')+v.toFixed(1)).join(', ')+']')+' '+tr('points.','נקודות אחוז.'):''
  const uncertain=interval&&interval[0]<=0&&interval[1]>=0?
   tr(' This interval includes zero, so we cannot establish an advantage.',' הרווח כולל אפס, ולכן אי אפשר לקבוע שיש יתרון.'):''
  get('insight').innerHTML='<strong>'+falseCalls+'</strong> '+note[ref]+confidence+uncertain
  const prevalence=pct(100*total[3]/n)
  get('balance').textContent=tr(
   'Guessing sleep every time gets '+prevalence+' of calls right in group '+group+'. Balanced accuracy averages the four detection rates, so that strategy scores just 25%.',
   'אם מנבאים שינה בכל פעם, צודקים ב־'+prevalence+' מהקריאות בקבוצה '+group+'. הדיוק המאוזן הוא ממוצע שיעורי הזיהוי של ארבעת המצבים, ולכן השיטה הזאת מקבלת רק 25%.')
  const leverage=Math.round(total[3]/total[2])
  get('perch').textContent=tr(
   'Only '+total[2]+' calls were perch displays. Recognizing one more changes the balanced score as much as recognizing about '+leverage+' additional sleep calls. Small differences deserve caution.',
   'רק '+total[2]+' קריאות היו איומים ללא מגע. זיהוי נכון של איום אחד נוסף משפיע על הדיוק המאוזן כמו זיהוי של כ־'+leverage+' קריאות שינה נוספות. לכן חשוב להיזהר בהסקת מסקנות מפערים קטנים.')
 }
 Object.entries(references).forEach(([key,label])=>get('base').add(new Option(label,key)))
 get('16').onclick=()=>show(16)
 get('17').onclick=()=>show(17)
 get('base').onchange=()=>show(test)
 show(16)

 const methods=[
  [tr('Rank the sounds','מדרגים בתוך כל מושבה'),tr('We ranked each sound measurement within its own colony. This takes a batch of calls from the new colony, so it cannot give a result from a single first call.',
   'דירגנו כל מדד קולי ביחס לקריאות האחרות באותה מושבה. לשם כך דרוש אוסף הקלטות מהמושבה החדשה. קריאה ראשונה אחת אינה מספיקה.')],
  [tr('Combine five models','משלבים חמישה מודלים'),tr('We trained five logistic classifiers on one colony, giving equal weight to each setting. We averaged their predictions from the spectrum, changes over time, spectral shape, syllable rhythm and loudness pattern.',
   'אימנו חמישה מודלים של רגרסיה לוגיסטית על מושבה אחת, עם משקל שווה לכל מצב. מיצענו את התחזיות לפי תחומי התדר, השינוי לאורך זמן, צורת הספקטרום, קצב ההברות ודפוסי העוצמה.')],
  [tr('Add the time of day','מוסיפים את השעה'),tr('We estimated when calls in each setting were common in the training group, smoothing across midnight. We multiplied the sound scores by the corresponding time estimates and chose the highest score.',
   'לכל מצב הערכנו באילו שעות הקריאות היו נפוצות בקבוצת האימון, תוך שמירה על רצף בין סוף היום לתחילתו. הכפלנו את ציוני השמע באומדנים המתאימים לשעת ההקלטה ובחרנו במצב שקיבל את הציון הגבוה ביותר.')]
 ]
 get('steps').innerHTML=methods.map(([title,body],i)=>'<div><b>0'+(i+1)+'</b><h3>'+title+'</h3><p>'+body+'</p></div>').join('')
 // Fixed visual scale, 0–100% balanced accuracy, in both directions.
 const controls=['sound','clock','combined']
 const column=group=>{
  const d=data[group]
  const label=tr('Test group ','קבוצת מבחן ')+group
  return '<div><h3>'+label+'</h3>'+controls.map(k=>{
   const value=score(d[k],d.total)
   const name=k==='combined'?tr('Sound + time','קול ושעה'):short[k]
   return '<div data-model="'+k+'"><div class="v35-tally"><span>'+name+'</span>'+ltr(pct(value,2))+'</div>'+
    '<div class="v35-track" aria-hidden="true"><i style="--rate:'+value+'%"></i></div></div>'
  }).join('')+'</div>'
 }
 get('controls').innerHTML='<div class="kicker">'+tr('BALANCED ACCURACY BY INPUT','דיוק מאוזן לפי סוג המידע')+'</div><div class="v34-grid">'+column(16)+column(17)+'</div>'
 function clockTest(shift){
  get('real').setAttribute('aria-pressed',!shift)
  get('shift').setAttribute('aria-pressed',shift)
  const summary=[16,17].map(g=>{
   const d=data[g]
   return '<div>'+tr('Group ','קבוצה ')+g+'<strong>'+ltr(pct(score(shift?d.shifted:d.combined,d.total)))+'</strong></div>'
  }).join('')
  const explanation=shift?
   tr('Same recordings, six hours later on the clock. Balanced accuracy drops sharply in both directions. The sound alone cannot explain the gain.',
   'אותן הקלטות, עם שעה מאוחרת בשש שעות. הדיוק המאוזן צונח בשני הכיוונים. אי אפשר לייחס את השיפור לצליל בלבד.'):
   tr('These are the original scores. Shift all test timestamps forward by six hours while keeping the recordings and model fixed.',
   'אלה התוצאות בשעות ההקלטה המקוריות. אפשר להזיז את השעון בשש שעות קדימה ולהשאיר את ההקלטות ואת המודל ללא שינוי.')
  get('shifted').innerHTML=summary+'<p>'+explanation+'</p>'
 }
 get('shift').onclick=()=>clockTest(true)
 get('real').onclick=()=>clockTest(false)
 clockTest(false)
 get('caution').textContent=tr('Five young bats lived in each of two chambers in the same lab. Shared feeding times could make the clock a shortcut. We tested several methods on these groups, so the results are exploratory. A new colony on a different schedule would be a stronger test.',
  'בכל אחד משני חדרים באותה מעבדה חיו חמישה עטלפים צעירים. זמני האכלה משותפים עשויים להפוך את השעה לקיצור דרך. בדקנו כמה שיטות על אותן קבוצות, ולכן התוצאות ראשוניות. המבחן הבא צריך להיות במושבה חדשה עם סדר יום אחר.')
 const selection=document.createElement('p')
 selection.textContent=tr('We chose a single model for both directions. It had the highest mean balanced accuracy, 57.96%. One variant scored 60.93% in group 16 but fell to 49.90% on the reverse test. We kept the model that reached 60.74% and 55.18%.',
  'בחרנו מודל אחד לשני הכיוונים, עם הדיוק המאוזן הממוצע הגבוה ביותר, 57.96%. גרסה אחרת הגיעה ל־60.93% בקבוצה 16, אבל ירדה ל־49.90% בכיוון ההפוך. המודל שבחרנו הגיע ל־60.74% ול־55.18%.')
 get('extra').appendChild(selection)
 get('week').textContent=tr('We calibrated on just the first seven days of unlabeled calls in each test group. Using 32 calls in group 16 and 95 in group 17, we scored '+pct(data[16].week)+' and '+pct(data[17].week)+' on the later calls, respectively.',
  'התאמנו את הדירוג רק לפי נתוני שבעת הימים הראשונים בכל קבוצת מבחן, ללא תוויות. אחרי כיול על 32 קריאות בקבוצה 16 ועל 95 בקבוצה 17, הדיוק המאוזן בקריאות המאוחרות הגיע ל־'+pct(data[16].week)+' ול־'+pct(data[17].week)+' בהתאמה.')
 get('adult').textContent=tr('We trained the same design on two adult groups in turn. It scored 54.4% on group 9 and 49.2% on group 10. In group 10 the clock alone scored 49.5%, slightly above the combination.',
  'אימנו את אותו מודל מחדש בכל אחת משתי קבוצות בוגרים. הוא השיג 54.4% בקבוצה 9 ו־49.2% בקבוצה 10. בקבוצה 10 השעה לבדה הניבה 49.5%, מעט יותר מהשילוב.')
 const dialog=get('cinema'),film=get('film')
 const track=film.querySelector('track[srclang="'+(I18N.he?'he':'en')+'"]')
 track.default=true
 get('watch').onclick=()=>{
  stop()
  dialog.showModal()
  if(!film.getAttribute('src'))film.src='context-v35.mp4?v=3500000001'
  if(track.track)track.track.mode='showing'
  film.play().catch(()=>{})
 }
 get('close').onclick=()=>dialog.close()
 dialog.onclose=()=>film.pause()
 film.onerror=()=>{get('film-error').hidden=false}
})()
