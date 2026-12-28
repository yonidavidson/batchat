// Aggregate confusion matrices. Observed situations are rows and predictions are columns.
'use strict'
;(()=>{
 const reports={"1":{"E":{"matrix":[[82,40,7,264],[6,33,3,60],[0,0,0,0],[30,2,5,228]],"ba":0.46418605658212203},"D":{"matrix":[[17,65,3,308],[4,43,2,53],[0,0,0,0],[18,11,15,221]],"ba":0.43292929635246485},"offline":{"matrix":[[20,33,9,331],[13,49,0,40],[0,0,0,0],[34,3,23,205]],"ba":0.4349558825882842}},"2":{"E":{"matrix":[[117,48,38,332],[8,36,14,267],[0,0,0,0],[231,79,31,772]],"ba":0.3410272213728394},"D":{"matrix":[[41,57,9,428],[4,50,7,264],[0,0,0,0],[166,93,29,825]],"ba":0.3239071866827113},"offline":{"matrix":[[64,79,8,384],[10,111,6,198],[0,0,0,0],[239,85,36,753]],"ba":0.3792381649972904}}}
 const get=id=>document.getElementById('v39-'+id)
 const tr=(en,he)=>I18N.he?he:en
 const sum=xs=>xs.reduce((a,b)=>a+b,0)
 const fmt=x=>x.toLocaleString('en-US')
 const ltr=x=>'<bdi dir="ltr">'+x+'</bdi>'
 const pct=x=>x==null?'—':(x*100).toFixed(2)+'%'
 const ratio=(x,n)=>n?x/n:null
 const labels=[tr('Feeding','אכילה'),tr('Mating protest','מחאה בעת הזדווגות'),tr('Threat display','הצגת איום'),tr('Sleep cluster','קבוצת שינה')]
 const names=[["v38 · earlier calls","גרסה 38 · קריאות קודמות"],["v37 · earlier calls","גרסה 37 · קריאות קודמות"],["v38 · full archive","גרסה 38 · ארכיון מלא"]].map(x=>tr(...x))
 const cohorts=Object.keys(reports)
 const keys=['E','D','offline']
 const groupKeys=cohorts.length>1?['all',...cohorts]:cohorts
 const modelName=k=>names[keys.indexOf(k)]
 let selectedGroup=groupKeys[0],selectedModel=keys[0],selectedRow=3
 function scores(model){
  const chosen=selectedGroup==='all'?cohorts:[selectedGroup]
  const groups=chosen.map(g=>reports[g][model])
  const matrix=groups[0].matrix.map((r,i)=>r.map((_,j)=>sum(groups.map(g=>g.matrix[i][j]))))
  const ba=sum(groups.map(g=>g.ba))/groups.length
  const totals=matrix.map(sum)
  const hits=matrix[3][3]
  const falseAlarms=sum(matrix.slice(0,3).map(r=>r[3]))
  return {matrix,ba,totals,hits,falseAlarms}
 }
 function setup(container,list,choose){
  return list.map((key,index)=>{
   const b=document.createElement('button')
   b.id='v39-'+container+'-'+key
   b.type='button'
   b.onclick=()=>choose(key,index)
   get(container).appendChild(b)
   return b
  })
 }
 const groupButtons=setup('groups',groupKeys,k=>{selectedGroup=k;render()})
 const models=setup('models',keys,k=>{selectedModel=k;render()})
 const observed=[3,0,1]
 const contexts=setup('labels',observed,i=>{selectedRow=i;renderCalls()})
 groupButtons.forEach((b,i)=>b.textContent=groupKeys[i]==='all'?tr('Both groups','שתיהן'):tr('Group ','קבוצה ')+groupKeys[i])
 get('groups').hidden=groupKeys.length===1
 get('labels').setAttribute('aria-label',tr('Choose the observed situation','בחירת המצב שנצפה'))
 function renderCalls(){
  const {matrix,totals}=scores(selectedModel)
  const row=matrix[selectedRow],n=totals[selectedRow]
  contexts.forEach((b,index)=>{
   const i=observed[index]
   b.setAttribute('aria-pressed',i===selectedRow)
   b.innerHTML='<span>'+labels[i]+'</span>'+ltr(fmt(matrix[i][i])+' / '+fmt(totals[i]))
  })
  const title=tr('Predictions for '+fmt(n)+' calls','התחזיות ל־'+fmt(n)+' קריאות')
  get('predicted').innerHTML='<h4>'+title+'</h4>'+row.map((v,i)=>
   '<div class="v39-predrow'+(i===selectedRow?' correct':'')+'"><span>'+labels[i]+'</span>'+
   ltr(fmt(v)+' <b>'+pct(ratio(v,n))+'</b>')+'<i aria-hidden="true"><u style="width:'+pct(ratio(v,n)??0)+'"></u></i></div>').join('')
 }
 function render(){
  groupButtons.forEach((b,i)=>b.setAttribute('aria-pressed',selectedGroup===groupKeys[i]))
  models.forEach((b,i)=>{
   const k=keys[i],rate=scores(k).ba
   b.setAttribute('aria-pressed',selectedModel===k)
   b.innerHTML='<span>'+modelName(k)+'</span><b dir="ltr">'+pct(rate)+'</b><i aria-hidden="true"><u style="width:'+pct(rate)+'"></u></i>'
  })
  const {hits,totals,falseAlarms,matrix}=scores(selectedModel)
  const n=sum(totals)
  const overall=sum(matrix.map((r,i)=>r[i]))
  get('count').innerHTML='<b>'+modelName(selectedModel)+'</b><span>'+tr(ltr(fmt(overall)+' / '+fmt(n))+' correct overall ('+ltr(pct(ratio(overall,n)))+')',ltr(fmt(overall)+' / '+fmt(n))+' זיהויים נכונים בסך הכול ('+ltr(pct(ratio(overall,n)))+')')+'</span>'
  get('sleep').innerHTML=[[hits,tr('Correct sleep calls','זיהויי שינה נכונים')],[falseAlarms,tr('False sleep alerts','התרעות שווא על שינה')]].map(([x,t])=>'<div><strong>'+ltr(fmt(x))+'</strong><span>'+t+'</span></div>').join('')
  const recall=pct(ratio(hits,totals[3])),precision=pct(ratio(hits,hits+falseAlarms))
  get('outcome').innerHTML=tr('Of '+fmt(totals[3])+' calls recorded in a resting group, BatChat recognized '+ltr(recall)+'. Of all calls it labeled as sleep, '+ltr(precision)+' were correct.',
   'מתוך '+fmt(totals[3])+' קריאות שהוקלטו בקבוצת שינה, המודל זיהה '+ltr(recall)+'. מתוך כל הקריאות שסיווג כקריאות שינה, '+ltr(precision)+' אכן הוקלטו בקבוצת שינה.')
  renderCalls()
 }
 render()
 if(I18N.he){
  document.title='BatChat · '+"שתי מושבות חדשות"
  get('film-title').textContent='קולות חדשים'
  get('title').innerHTML="שתי מושבות <em>חדשות</em>"
  get('intro').textContent="בדקנו את גרסה 38 על שתי מושבות קיץ עם 15 עטלפים שלא השתתפו באימון, בלי שעת ההקלטה. בהשוואה לגרסה 37 זיהינו יותר קריאות אכילה וחסכנו 130 התרעות שווא על שינה, אבל החמצנו עוד 46 קריאות מקבוצת השינה."
  get('scoreTitle').textContent="שיעור זיהוי ממוצע בשלושה מצבים"
  get('gain').textContent="2,733 קריאות · 37.84% בגרסה 37"
  get('jump').textContent='איך הפרדנו בין האימון לבדיקה? ↓'
 }
 get('k1').textContent=tr('01   /   TRANSFER TEST','01   /   מבחן ההכללה')
 get('results').innerHTML=tr('Which calls did <em>BatChat recognize?</em>','אילו קריאות <em>המודל זיהה?</em>')
 get('where').innerHTML=tr(...["We scored 760 calls in group 1 and 1,973 in group 2. The archive labels covered feeding, mating protests and interactions in a resting group. The models could still predict a threat display. Every such prediction counted as an error. Earlier scores included all four contexts and cannot be compared directly.","בדקנו 760 קריאות בקבוצה 1 ו־1,973 בקבוצה 2. המדגם כלל שלושה סוגי קריאות הקשורים לאכילה, למחאה בעת הזדווגות או לאינטראקציה בקבוצת שינה. המודלים יכלו לחזות גם הצגת איום, וכל תחזית כזאת נספרה כטעות. אי אפשר להשוות את הציונים ישירות לניסויים הקודמים שכללו ארבעה מצבים."])
 get('compare').textContent=tr('Mean recall across three contexts','שיעור זיהוי ממוצע בשלושה מצבים')
 get('explain').textContent=tr('Each context and group gets equal weight. The white line marks 33.33%, the score for always choosing one observed context. Guessing among all four labels uniformly would average 25%. Counts combine both groups when selected.', 'לכל מצב ולכל קבוצה משקל שווה. הקו הלבן מציין 33.33%, הציון שמקבלים מבחירה קבועה באחד משלושת המצבים שנצפו. ניחוש אחיד בין כל ארבע האפשרויות יניב בממוצע 25%. בתצוגה המשותפת מספרי הקריאות משתי הקבוצות מחוברים.')
 get('contexts').textContent=tr('How did it label each call?', 'איך סווגו הקריאות?')
 get('choose').textContent=tr('Choose an observed situation to see the predictions. Each button shows correct calls out of the total.', 'בחרו מצב כדי לראות איך המודל סיווג את הקריאות שהוקלטו בו. בכל כפתור מופיע מספר הזיהויים הנכונים מתוך כלל הקריאות במצב זה.')
 get('definition').textContent=tr('“Sleep” refers to an interaction in a resting group. The recording does not tell us whether the calling bat was asleep.', '״שינה״ היא אינטראקציה בקבוצת עטלפים במנוחה. מההקלטה לבדה אי אפשר לדעת אם העטלף שקרא היה ישן.')
 get('k2').textContent=tr('02   /   EXPERIMENT DESIGN','02   /   תכנון הניסוי')
 get('method').innerHTML=tr('How we kept the <em>test separate.</em>','איך הפרדנו בין <em>האימון לבדיקה?</em>')
 function roster(label,groups,n,color){
  const mark='<path fill="currentColor" d="M1 3 Q5 0 10 5 L11 2 13 4 15 2 16 5 Q21 0 25 3 Q22 4 22 8 Q18 7 17 11 Q14 10 13 15 Q12 10 9 11 Q8 7 4 8 Q4 4 1 3"/>'
  const row=5
  const iconArray=Array.from({length:n},(_,i)=>'<g transform="translate('+(i%row)*28+','+Math.floor(i/row)*18+')">'+mark+'</g>').join('')
  return '<div><span>'+label+'</span><b>'+groups+'</b><span>'+n+tr(' bats',' עטלפים')+'</span><svg viewBox="0 0 140 '+Math.ceil(n/row)*18+'" style="color:'+color+'" aria-hidden="true">'+iconArray+'</svg></div>'
 }
 get('map').innerHTML=roster(tr('Training','אימון'),tr(...["Groups 16 and 17","קבוצות 16 ו־17"]),10,'var(--mint)')+'<p><strong>0</strong>'+tr('bats in common','עטלפים משותפים')+'</p>'+roster(tr('Test','בדיקה'),tr(...["Groups 1 and 2","קבוצות 1 ו־2"]),15,'var(--gold)')
 get('model').textContent=tr(...["We fixed the comparison before scoring. The earlier model used sound and activity patterns. Version 38 added a Transformer that considers up to 64 earlier calls, more labeled examples from the training groups and a second check for feeding whenever it predicted sleep.","קבענו את ההשוואה לפני חישוב הציונים. המודל הקודם הסתמך על צלילים ודפוסי פעילות. בגרסה 38 הוספנו מודל Transformer שבוחן עד 64 קריאות קודמות, דוגמאות מתויגות נוספות מקבוצות האימון ובדיקת אכילה בכל פעם שהמודל חזה אינטראקציה בקבוצת שינה."])
 get('flow').textContent=tr(...["The training and test sets shared no recording IDs or identical audio. We replayed 11,541 clips in sequence. Across both colonies the first seven days supplied 620 clips for calibration. Of the remaining clips, 8,188 from other contexts contributed to the sequence. Only the 2,733 calls in the three study contexts counted toward the score.","לא מצאנו מזהי הקלטה או קובצי קול זהים בנתוני האימון והמבחן. המודל קיבל 11,541 קטעים לפי הסדר. בשבעת הימים הראשונים נאספו בשתי המושבות יחד 620 קטעים לכיול. בהמשך נכללו ברצף גם 8,188 קטעים ממצבים אחרים. רק 2,733 הקריאות בשלושת מצבי המחקר נכללו בחישוב הציון."])
 get('steps').innerHTML=[[["Separate the recordings","We trained each model separately on group 16 and group 17. We averaged their scores without using test labels. The 15 bats on the test rosters were absent from both training rosters. Some calls lacked an identified speaker."],["הפרדנו בין ההקלטות","אימנו כל מודל בנפרד על קבוצה 16 ועל קבוצה 17. חישבנו ממוצע של הציונים שלו בלי להשתמש בתוויות המבחן. אף אחד מ־15 העטלפים ברשימות המבחן לא הופיע ברשימות האימון. בחלק מהקריאות זהות הקורא אינה ידועה."]],[["Keep the clock hidden","After seven days of unlabeled calibration we replayed the calls in order. Both versions updated the sound reference using only earlier calls. They could use elapsed time between calls but never the date or hour."],["הסתרנו את השעון","אחרי שבעה ימי כיול ללא תוויות השמענו את הקריאות לפי הסדר. שתי הגרסאות עדכנו את טווחי הצליל לפי קריאות קודמות בלבד. המודל קיבל את משך ההפסקות בין קריאות, בלי תאריך או שעה."]],[["Check the full archive","We tested the archive model on exactly the same calls after the first week. It could also hear later calls. This gives a separate estimate for researchers analyzing completed recordings."],["בדקנו גם את הארכיון המלא","מודל הארכיון נבחן על אותן קריאות אחרי השבוע הראשון. הוא נעזר גם בקריאות מאוחרות יותר. כך בדקנו גם מה אפשר לזהות בניתוח ההקלטות לאחר מעשה."]]].map(([en,he],i)=>{
  const [h,p]=tr(en,he)
  return '<div><b>0'+(i+1)+'</b><h3>'+h+'</h3><p>'+p+'</p></div>'
 }).join('')
 get('limit').innerHTML='<h3>'+tr('What did we learn?','מה למדנו?')+'</h3><div>'+tr(...[["With only earlier calls for context, mean recall rose by 2.42 percentage points. Group 1 reached 46.42%. Group 2 reached 34.10%, barely above the 33.33% score for always choosing a single observed context.","Feeding accounted for the gain. BatChat recognized 199 of 928 feeding calls, up from 58. It recognized 69 mating protests, down from 93, and 1,000 sleep interactions, down from 1,046. The full archive model reached 40.71% but detected only 958 sleep interactions, with 953 false alerts.","The summer groups included adults and pups, while the training groups consisted of bats born in the experiment. Season, age mix and recording conditions changed together. Two test colonies in one lab are too few to establish how the model performs across colonies in general."],["כשהמודלים נעזרו רק בקריאות קודמות, שיעור הזיהוי הממוצע עלה ב־2.42 נקודות אחוז. בקבוצה 1 הגענו ל־46.42%. בקבוצה 2 הגענו ל־34.10%, מעט מעל 33.33% שאפשר להשיג מבחירה קבועה באחד המצבים שנצפו.","עיקר השיפור היה בזיהוי אכילה. המודל זיהה 199 מתוך 928 קריאות אכילה, לעומת 58 בעבר. מספר הזיהויים הנכונים של מחאה בעת הזדווגות ירד מ־93 ל־69, ושל אינטראקציות בקבוצת השינה מ־1,046 ל־1,000. מודל הארכיון המלא הגיע ל־40.71%, אבל זיהה רק 958 קריאות שינה ונתן 953 התרעות שווא.","במושבות הקיץ חיו בוגרים וגורים יחד. בקבוצות האימון היו רק עטלפים שנולדו בניסוי. העונה, הרכב הגילים ותנאי ההקלטה השתנו יחד. שתי מושבות מבחן ממעבדה אחת אינן מספיקות לקביעה שהמודל יצליח גם במושבות אחרות."]]).map(p=>'<p>'+p+'</p>').join('')+'</div>'

 const omit=[2.11030909034019,2.189666088169745,2.449957218649085,2.1241396064169527,2.6165780350562495,2.236546963017383,3.0100198311535653,1.8201416255127278,2.5351793794911703,2.535734095694525,2.8977956238352975,2.4249975184045147,2.4276082512969754]
 const signed=x=>ltr((x>0?'+':x<0?'−':'')+Math.abs(x).toFixed(2))
 const lo=signed(Math.min(...omit)),hi=signed(Math.max(...omit))
 get('week-title').textContent=tr('How much does one week matter?', 'עד כמה שבוע אחד משפיע על התוצאה?')
 get('omit').innerHTML=tr('We left out the same calendar week in both groups and recalculated mean recall for v38 minus v37, using only the models with earlier calls. Across '+omit.length+' omissions the difference ranged from '+lo+' to '+hi+' percentage points. Positive values favor v38. This checks sensitivity to the recordings included in the test.',
  'בכל פעם השמטנו שבוע אחד משתי הקבוצות וחישבנו מחדש את ההפרש בשיעור הזיהוי הממוצע בין גרסה 38 לגרסה 37. בדקנו את המודלים שהשתמשו בקריאות קודמות בלבד. ב־'+omit.length+' החישובים ההפרש נע בין '+lo+' ל־'+hi+' נקודות אחוז. ערכים חיוביים מצביעים על יתרון לגרסה 38. כך בדקנו עד כמה בחירת ההקלטות משפיעה על התוצאה.')
 const film=get('film'),dialog=get('cinema')
 const track=film.querySelector('track[srclang="'+(I18N.he?'he':'en')+'"]')
 track.default=true
 function openMovie(play){
  stop()
  if(!dialog.open)dialog.showModal()
  if(!film.getAttribute('src'))film.src='transfer-v39.mp4?v=3900000001'
  if(track.track)track.track.mode='showing'
  if(play)film.play().catch(()=>{})
 }
 get('watch').onclick=()=>openMovie(true)
 get('close').onclick=()=>dialog.close()
 dialog.onclose=()=>{
  film.pause()
  if(location.hash==='#v39-cinema')history.replaceState(null,'',location.pathname+location.search)
 }
 film.onerror=()=>{get('film-error').hidden=false}
 // A shared link opens the captioned player on its poster. Sound starts on a tap.
 const fromLink=()=>{if(location.hash==='#v39-cinema')openMovie(false)}
 window.addEventListener('hashchange',fromLink)
 fromLink()
})()
