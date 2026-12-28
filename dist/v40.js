// Static summaries from data/v40/results.json. Each row is an observed context.
'use strict'
;(()=>{
 const reports={"1":{"E":{"matrix":[[82,40,7,264],[6,33,3,60],[0,0,0,0],[30,2,5,228]],"ba":0.46418605658212203},"A":{"matrix":[[115,104,54,120],[13,72,5,12],[0,0,0,0],[37,25,47,156]],"ba":0.5290608211213815},"sound":{"matrix":[[109,116,90,78],[19,70,9,4],[0,0,0,0],[35,40,37,153]],"ba":0.5136622299791297},"activity":{"matrix":[[88,110,88,107],[5,37,7,53],[0,0,0,0],[87,15,24,139]],"ba":0.37039732499654043},"A10":{"matrix":[[133,99,78,83],[13,78,2,9],[0,0,0,0],[28,20,31,186]],"ba":0.6016716888877592},"B":{"matrix":[[53,76,39,225],[9,86,1,6],[0,0,0,0],[25,17,25,198]],"ba":0.5750557057044335},"C":{"matrix":[[67,81,53,192],[6,82,3,11],[0,0,0,0],[32,7,30,196]],"ba":0.5713425568988938},"C10":{"matrix":[[76,84,59,174],[8,89,1,4],[0,0,0,0],[24,9,23,209]],"ba":0.6182041629364791}},"2":{"E":{"matrix":[[117,48,38,332],[8,36,14,267],[0,0,0,0],[231,79,31,772]],"ba":0.3410272213728394},"A":{"matrix":[[144,120,133,138],[26,127,59,113],[0,0,0,0],[273,269,172,399]],"ba":0.3394728917705465},"sound":{"matrix":[[151,96,177,111],[32,117,86,90],[0,0,0,0],[287,307,158,361]],"ba":0.3221971993405603},"activity":{"matrix":[[113,109,202,111],[15,69,139,102],[0,0,0,0],[209,115,193,596]],"ba":0.3196707710479532},"A10":{"matrix":[[143,110,190,92],[41,149,43,92],[0,0,0,0],[229,199,153,532]],"ba":0.4012462264904515},"B":{"matrix":[[139,97,99,200],[16,182,30,97],[0,0,0,0],[184,127,76,726]],"ba":0.4907013964111478},"C":{"matrix":[[142,96,105,192],[11,166,32,116],[0,0,0,0],[244,154,75,640]],"ba":0.4504040844439363},"C10":{"matrix":[[154,81,141,159],[13,179,27,106],[0,0,0,0],[214,135,66,698]],"ba":0.48858452349194725}}}
 const get=id=>document.getElementById('v40-'+id)
 const tr=(en,he)=>I18N.he?he:en
 const sum=a=>a.reduce((x,y)=>x+y,0)
 const fmt=x=>x.toLocaleString('en-US')
 const ltr=x=>'<bdi dir="ltr">'+x+'</bdi>'
 const pct=x=>(x*100).toFixed(2)+'%'
 const names={
  C10:tr('Combined','שילוב המודלים'),E:tr('Previous model','המודל הקודם'),A:tr('Local context','הקשר מקומי'),
  A10:tr('Context with group 10','הקשר עם קבוצה 10'),B:tr('Frequency bands','פסי תדר'),
  C:tr('First combination','שילוב ראשון'),sound:tr('Sound only','צליל בלבד'),activity:tr('Activity only','פעילות בלבד')}
 const describe={
 C10:tr('Our best overall result. We combined the context model trained on three colonies with the frequency model, giving both equal weight on a log scale.',
 'התוצאה הגבוהה ביותר בממוצע. שילבנו את מודל ההקשר שאומן על שלוש מושבות עם מודל התדרים. נתנו לשני המודלים משקל שווה בסולם לוגריתמי.'),
 E:tr('The reference from v39 combines a sequence model and a Transformer with a network that double-checks feeding and sleep.',
 'מודל הייחוס מבדיקת גרסה 39 משלב מודל רצף ורשת Transformer עם רשת שבודקת שוב אם קריאת שינה היא בעצם קריאת אכילה.'),
 A:tr('The primary comparison. The model learns from groups 16 and 17 and compares the current sound with nearby calls and recent activity.',
 'ההשוואה הראשית. המודל לומד מקבוצות 16 ו־17 ומשווה את הצליל הנוכחי לקריאות סמוכות ולרמת הפעילות שקדמה לו.'),
 A10:tr('We added a third fit of the context model using training group 10 and averaged the probabilities from the three groups.',
 'אימנו עותק נוסף של מודל ההקשר על קבוצה 10 וחישבנו את ממוצע ההסתברויות של שלושת העותקים.'),
 B:tr('This model measures energy across frequencies, syllable lengths and changes over the last 4 and 24 calls. It trains on groups 10, 16 and 17.',
 'המודל מודד את עוצמת הצליל בתדרים שונים, את אורכי ההברות ואת השינויים ב־4 וב־24 הקריאות האחרונות. הוא אומן על קבוצות 10, 16 ו־17.'),
 C:tr('Here the frequency model learned from all three groups. The context model learned from groups 16 and 17 alone.',
 'בשילוב הזה מודל התדרים למד משלוש הקבוצות, ומודל ההקשר למד מקבוצות 16 ו־17 בלבד.'),
 sound:tr('This control classifies a call by its own sound, with calibration based on earlier recordings. It learned from groups 16 and 17.',
 'בדיקת בקרה שמסווגת את הקריאה לפי הצליל שלה בלבד, בכיול לפי הקלטות קודמות. המודל למד מקבוצות 16 ו־17.'),
 activity:tr('This control uses counts of earlier calls and elapsed time between them. It learned from groups 16 and 17 without acoustic features.',
 'בדיקת בקרה שמשתמשת בספירת קריאות קודמות ובמרווחי הזמן ביניהן. המודל למד מקבוצות 16 ו־17 בלי מאפייני צליל.')}
 const labels=[tr('Feeding','אכילה'),tr('Mating protest','מחאה בעת הזדווגות'),null,tr('Sleep cluster','קבוצת שינה')]
 let group='all',key='C10'
 const keys=['C10','E','A','A10','B','C','sound','activity']
 const ids=['all','1','2']
 function scores(k){
  const parts=(group==='all'?['1','2']:[group]).map(g=>reports[g][k])
  const m=parts[0].matrix.map((row,i)=>row.map((_,j)=>sum(parts.map(x=>x.matrix[i][j]))))
  return {m,ba:sum(parts.map(x=>x.ba))/parts.length,total:sum(m.map(sum)),correct:sum(m.map((row,i)=>row[i]))}
 }
 function setup(where,k){
  const b=document.createElement('button')
  b.id='v40-'+where+'-'+k
  b.type='button'
  b.onclick=()=>{if(where==='groups')group=k;else key=k;render()}
  get(where).appendChild(b)
  return b
 }
 for(const g of ids)setup('groups',g).textContent=g==='all'?tr('Both','שתיהן'):tr('Colony ','מושבה ')+g
 for(const k of keys)setup('models',k)
 function render(){
  const old=scores('E'),x=scores(key)
  for(const g of ids)get('groups-'+g).setAttribute('aria-pressed',g===group)
  for(const k of keys){
   const b=get('models-'+k),score=scores(k).ba,diff=(score-old.ba)*100
   b.setAttribute('aria-pressed',k===key)
   b.innerHTML='<span>'+names[k]+'</span><b dir="ltr">'+pct(score)+'</b><small class="'+(diff>0?'positive':diff<0?'negative':'')+'" dir="ltr">'+(k==='E'?'—':(diff>0?'+':'−')+Math.abs(diff).toFixed(2))+'</small>'
  }
  get('picked').innerHTML=names[key]+(key==='E'?' · '+ltr('v39'):['activity','sound'].includes(key)?'':' · '+ltr(key))
  get('explain').textContent=describe[key]
  get('bars').innerHTML=[0,1,3].map(i=>{
   const row=x.m[i],total=sum(row),rate=row[i]/total
   return '<div data-context="'+i+'"><span>'+labels[i]+'</span><small>'+ltr(fmt(row[i])+' / '+fmt(total))+'</small><b dir="ltr">'+pct(rate)+'</b><i aria-hidden="true"><u style="width:'+pct(rate)+'"></u><em style="inset-inline-start:'+pct(old.m[i][i]/total)+'"></em></i></div>'
  }).join('')+'<p>'+tr('White markers show the previous model. Counts and bars pool calls in the selected colonies.','הסימן הלבן מציין את ביצועי המודל הקודם. הפסים והספירות מסכמים את הקריאות במושבות שנבחרו.')+'</p>'
  get('sleep').innerHTML=[x.m[3][3],sum(x.m.slice(0,3).map(r=>r[3]))].map((n,i)=>'<div><strong>'+ltr(fmt(n))+'</strong><span>'+[tr('Sleep hits','זיהויי שינה נכונים'),tr('False sleep alerts','התרעות שווא על שינה')][i]+'</span></div>').join('')
  get('count').innerHTML=tr(ltr(fmt(x.correct))+' of '+ltr(fmt(x.total))+' calls classified correctly.',ltr(fmt(x.correct))+' מתוך '+ltr(fmt(x.total))+' קריאות סווגו נכון.')
 }
 render()
 if(I18N.he){
  document.title='BatChat · צליל וקצב'
  get('title').innerHTML='צליל <em>וקצב.</em>'
  get('film-title').textContent='צליל וקצב'
  get('intro').textContent='בדקנו שוב את אותן 2,733 קריאות. השילוב המוביל, שלמד גם ממושבה שלישית, זיהה 268 קריאות מחאה בעת הזדווגות לעומת 69 בעבר. הוא הפחית 480 התרעות שווא על שינה, אך החמיץ עוד 93 קריאות מקבוצת השינה.'
  get('scoreTitle').textContent='שיעור זיהוי ממוצע בשלושה מצבים'
  get('gain').textContent='2,733 קריאות · 40.26% בגרסה 39'
  get('jump').textContent='איך אימנו את המודלים? ↓'
 }
 get('k1').textContent=tr('01   /   MODEL COMPARISON','01   /   השוואת המודלים')
 get('results').innerHTML=tr('Where did we <em>improve?</em>','איפה <em>השתפרנו?</em>')
 get('where').textContent=tr('Select a colony and a model to see which calls it recognized. The combined model rose from the previous score of 40.26% to 55.34%. The frequency model alone led in colony 2 with 49.07%.','בחרו מושבה ומודל כדי לראות אילו קריאות זוהו. המודל המשולב העלה את הציון הממוצע מ־40.26% ל־55.34%. במושבה 2 דווקא מודל התדרים לבדו הוביל עם 49.07%.')
 get('models').setAttribute('aria-label',tr('Model comparison','השוואת מודלים'))
 get('groups').setAttribute('aria-label',tr('Choose colony','בחירת מושבה'))
 get('head').innerHTML=[tr('Model','מודל'),tr('Recall','זיהוי'),tr('Change','שינוי')].map(v=>'<span>'+v+'</span>').join('')
 get('note').textContent=tr('Change in percentage points from the previous model. We average recall across the three observed contexts and then weight the colonies equally.','השינוי מוצג בנקודות אחוז לעומת המודל הקודם. חישבנו ממוצע של שיעורי הזיהוי בשלושת המצבים שנצפו, ואז נתנו משקל שווה לשתי המושבות.')
 get('definition').textContent=tr('All four predictions remained possible. Neither colony had labeled threat displays, so every such prediction counted as an error. “Sleep” means an interaction among resting bats.','המודל עדיין יכול לבחור בין ארבע תשובות. בשתי המושבות לא היו דוגמאות שתויגו כתצוגת איום, ולכן כל חיזוי כזה נחשב לטעות. ״שינה״ מציינת אינטראקציה בין עטלפים במנוחה.')
 get('k2').textContent=tr('02   /   STUDY DESIGN','02   /   איך בדקנו')
 get('method').innerHTML=tr('Listening to <em>earlier calls.</em>','מקשיבים <em>לקריאות קודמות.</em>')
 get('context').textContent=tr('Previously, 596 of 928 feeding calls were mistaken for sleep. That fell to 333. Only 230 feeding calls were correctly identified. The largest gain came from recognizing mating protests.','בעבר 596 מתוך 928 קריאות אכילה סווגו בטעות כקריאות שינה. המספר ירד ל־333, אבל רק 230 קריאות אכילה זוהו נכון. השיפור הגדול ביותר היה בזיהוי מחאה בעת הזדווגות.')
 get('steps').innerHTML=[
 [tr('Choose settings','בחירת ההגדרות'),tr('We trained on group 16 and validated on 17, then reversed their roles. We used these scores to decide how to combine sound with recent calling activity.','אימנו על קבוצה 16 ובדקנו על 17 ואז החלפנו ביניהן. לפי התוצאות בחרנו איך לשלב את הצליל עם קצב הקריאות בסביבתו.')],
 [tr('Add a third group','הוספת קבוצה שלישית'),tr('We added group 10 and combined two approaches. One tracks changes in sound over windows from 45 seconds to an hour. The other compares energy across frequencies.','הוספנו את קבוצה 10 ושילבנו שתי שיטות. הראשונה עוקבת אחר שינויי צליל בחלונות של 45 שניות עד שעה. השנייה משווה בין עוצמות הצליל בתדרים שונים.')],
 [tr('Replay in order','בדיקה לפי הסדר'),tr('We calibrated on seven days of unlabeled recordings from each summer colony, then scored 760 calls in colony 1 and 1,973 in colony 2. We used only current and earlier sounds and relative gaps, without the hour, identity or channel.','כיילנו לפי שבעה ימי הקלטות ללא תוויות מכל מושבת קיץ. בדקנו 760 קריאות במושבה 1 ו־1,973 במושבה 2. השתמשנו בצליל הנוכחי, בקריאות קודמות ובמרווחים ביניהן, בלי שעת היום, זהות או ערוץ הקלטה.')]]
 .map(([h,t],i)=>'<div><b>0'+(i+1)+'</b><h3>'+h+'</h3><p>'+t+'</p></div>').join('')
 get('limit').innerHTML='<h3>'+tr('How far does this go?','מה אפשר להסיק?')+'</h3><div><p>'+tr('The primary model using only groups 16 and 17 reached 43.43%, with a small decline in colony 2. The 55.34% result is the highest of several comparisons on the same two summer colonies we examined in v39. We never trained on their answers.','המודל הראשי שאומן על קבוצות 16 ו־17 בלבד הגיע ל־43.43%, עם ירידה קלה במושבה 2. התוצאה 55.34% היא הגבוהה מבין כמה השוואות על אותן שתי מושבות קיץ שבדקנו בגרסה 39. התוויות שלהן לא שימשו לאימון.')+'</p><p>'+tr('When we omitted one of 13 weeks at a time, the gain ranged from 13.68 to 15.90 points. This checks sensitivity to the weeks included. Two colonies are insufficient to establish statistical significance across colonies.','כשהשמטנו בכל פעם שבוע אחד מתוך 13, השיפור נע בין 13.68 ל־15.90 נקודות אחוז. כך בדקנו עד כמה התוצאה תלויה בשבועות שנכללו בציון. שתי מושבות אינן מספיקות כדי לקבוע מובהקות סטטיסטית באוכלוסייה.')+'</p></div>'
 const film=get('film'),dialog=get('cinema')
 const track=film.querySelector('track[srclang="'+(I18N.he?'he':'en')+'"]')
 track.default=true
 function openMovie(play){
  stop()
  if(!dialog.open)dialog.showModal()
  if(!film.getAttribute('src'))film.src='update-v40.mp4?v=4000000001'
  if(track.track)track.track.mode='showing'
  if(play)film.play().catch(()=>{})
 }
 get('watch').onclick=()=>openMovie(true)
 get('close').onclick=()=>dialog.close()
 dialog.onclose=()=>{
  film.pause()
  if(location.hash==='#v40-cinema')history.replaceState(null,'',location.pathname+location.search)
 }
 film.onerror=()=>{get('film-error').hidden=false}
 // A shared link opens the captioned player on its poster. Sound starts on a tap.
 const fromLink=()=>{if(location.hash==='#v40-cinema')openMovie(false)}
 window.addEventListener('hashchange',fromLink)
 fromLink()
})()
