// Four by four confusion matrices from data/v37/results.json.
// The diagram shows conceptual input windows only.
'use strict'
;(()=>{
 const data={"16":{"mtx":{"offline":[[269,8,10,24],[18,68,9,37],[3,0,18,4],[322,447,389,3101]],"frozen":[[262,8,14,27],[17,65,11,39],[1,0,17,7],[376,456,383,3044]],"past":[[267,5,11,28],[18,66,11,37],[1,0,18,6],[359,455,369,3076]],"mlp":[[252,14,15,30],[12,63,18,39],[2,0,15,8],[391,466,314,3088]],"full":[[250,17,14,30],[14,61,20,37],[1,0,13,11],[453,522,469,2815]],"v33":[[228,59,13,11],[65,54,7,6],[7,7,7,4],[1445,1858,529,427]],"clock":[[285,0,10,16],[21,63,11,37],[2,0,20,3],[216,503,437,3103]]}},"17":{"mtx":{"offline":[[231,16,28,16],[25,296,6,198],[2,6,19,23],[359,845,317,4982]],"frozen":[[224,14,16,37],[26,295,7,197],[3,8,17,22],[373,919,315,4896]],"past":[[221,14,16,40],[30,302,7,186],[5,9,15,21],[402,949,322,4830]],"mlp":[[217,14,14,46],[39,281,7,198],[4,9,14,23],[465,1087,274,4677]],"full":[[214,9,23,45],[49,286,17,173],[6,9,16,19],[531,1102,654,4216]],"v33":[[127,80,18,66],[121,150,87,167],[8,21,12,9],[883,1415,978,3227]],"clock":[[236,16,25,14],[12,336,6,171],[3,10,17,20],[195,1042,339,4927]]}}}
 const get=id=>document.getElementById('v37-'+id)
 const tr=(en,he)=>I18N.he?he:en
 const number=n=>'<bdi dir="ltr">'+n+'</bdi>'
 const num=n=>n.toLocaleString('en-US')
 const sum=xs=>xs.reduce((v,x)=>v+x,0)
 const percent=v=>v.toFixed(2)+'%'
 const ba=m=>25*sum(m.map((r,i)=>r[i]/sum(r)))
 const falseSleep=m=>sum(m.slice(0,3).map(r=>r[3]))
 const label=['Feeding','Mating protest','Perch display','Sleep cluster'].map(I18N.t)
 const names={
  offline:tr('Archive · Before and after','ארכיון · לפני ואחרי'),
  frozen:tr('Earlier calls · Fixed model','קריאות קודמות · מודל קבוע'),
  past:tr('Earlier calls · Best average','קריאות קודמות · ממוצע מוביל'),
  mlp:tr('Neural network · MLP','רשת נוירונים · MLP'),
  full:tr('v36 · Earlier calls and gaps','גרסה 36 · קריאות ומרווחים'),
  v33:tr('v33 · Original encoder','גרסה 33 · המקודד המקורי'),
  clock:tr('With the hour of day','עם שעת ההקלטה')
 }
 const info={
  offline:tr('This model uses later recordings as well as earlier ones, so it can only score a completed archive. Both directions use the same settings.','המודל נעזר גם בהקלטות מאוחרות יותר, ולכן מתאים רק לניתוח בדיעבד. הגדרות המודל זהות בשני כיווני הבדיקה.'),
  frozen:tr('We fixed this model before testing it with one week of calibration and on calls where the speaker was unclear. It uses earlier calls only for context.','קבענו מראש את המודל לבדיקת הכיול בשבוע הראשון ולבדיקה בקריאות שבהן זהות הקורא אינה ברורה. ההקשר שלו כולל קריאות קודמות בלבד.'),
  past:tr('This setting had the highest mean across the two groups among models using earlier calls without the hour. It changes the regularization and the weight given to the sequence.','בין המודלים שנעזרו רק בעבר וללא שעת ההקלטה, ההגדרה הזו השיגה את הממוצע הגבוה ביותר בשתי הקבוצות. שינינו את עוצמת הרגולריזציה ואת משקל הרצף.'),
  mlp:tr('A neural network learns corrections to the initial scores. We mixed two training runs with a model that uses the last 4 and 24 calls, then accounted for transitions between contexts.','רשת נוירונים לומדת לתקן את הציונים הראשוניים. שילבנו שתי ריצות אימון עם מודל שנעזר ב־4 וב־24 הקריאות האחרונות, ואז הבאנו בחשבון מעברים בין מצבים.'),
  full:tr('Our reference uses the earlier calls in the four-context benchmark and their spacing. Its acoustic calibration uses all unlabeled recordings in the test group.','מודל הייחוס נעזר בקריאות הקודמות מתוך ארבעת המצבים ובמרווחים ביניהן. הכיול האקוסטי משתמש בכל הקלטות קבוצת המבחן ללא התוויות.'),
  v33:tr('The earlier encoder classified individual calls. Its poor recognition of interactions in the sleeping cluster motivated this study.','המקודד המקורי סיווג כל קריאה בנפרד. הקושי שלו לזהות מפגשים בקבוצת השינה הוביל לניסוי הנוכחי.'),
  clock:tr('This separate model uses earlier activity and the hour of day. A feeding schedule shared by both colonies can help it score well.','המודל הנפרד הזה משתמש בפעילות הקודמת ובשעת ההקלטה. לוח האכלה משותף לשתי המושבות עשוי לשפר את התוצאה.')
 }
 if(I18N.he){
  document.title='BatChat · הקצב של המושבה'
  get('title').innerHTML='הקצב <em>של המושבה.</em>'
  get('intro').textContent='בניסוי ראשוני על הארכיון המלא זיהינו 3,101 מתוך 4,259 קריאות בקבוצת השינה של קבוצה 16. המודל נעזר בקריאות קודמות ומאוחרות בלי לדעת מה השעה.'
  get('gain').textContent='כיול על כל הארכיון · 61.17% בגרסה 36'
  get('compare').innerHTML='מה משתנה <em>כשמוסיפים הקשר?</em>'
  get('method').innerHTML='אילו רמזים <em>עוזרים גם במושבה אחרת?</em>'
  get('jump').textContent='בדיקה נפרדת על עוד 14,186 קריאות ↓'
  get('film-title').textContent='הקצב של המושבה'
 }
 get('choose').textContent=tr('Select a model to see how its predictions differ from v36.','בחרו מודל כדי להשוות את התחזיות שלו לגרסה 36.')
 let group=16,key='offline'
 const btn={}
 for(const id of Object.keys(names)){
  const b=document.createElement('button')
  b.type='button'
  b.className='v36-model'
  b.dataset.arm=id
  b.setAttribute('aria-controls','v37-detail')
  b.innerHTML='<span class="v36-label"><span>'+names[id]+'</span><bdi dir="ltr"></bdi></span><span class="v36-rail"><i></i></span>'
  b.onclick=()=>{key=id;render()}
  get('models').appendChild(b)
  btn[id]=b
 }
 function render(){
  for(const g of [16,17])get(g).setAttribute('aria-pressed',String(g===group))
  const {mtx}=data[group]
  for(const [k,b] of Object.entries(btn)){
   b.setAttribute('aria-pressed',String(key===k))
   const score=percent(ba(mtx[k]))
   b.querySelector('bdi').textContent=score
   b.querySelector('i').style.width=score
  }
  const m=mtx[key],v=mtx.full
  const total=num(sum(m.map(sum)))
  get('cohort').textContent=tr(
   'We trained on group '+(33-group)+' and tested on '+total+' calls from group '+group+'. The two groups share no bats. We used both groups to choose settings, so these scores are exploratory.',
   'אימנו את המודל על קבוצה '+(33-group)+' ובדקנו אותו על '+total+' קריאות מקבוצה '+group+'. אין עטלפים משותפים לשתי הקבוצות. השתמשנו בשתיהן לבחירת ההגדרות, ולכן אלה תוצאות ראשוניות.')
  const delta=ba(m)-ba(v)
  get('delta').innerHTML='<div>'+names[key]+'</div><strong>'+number((delta>0?'+':'')+delta.toFixed(2))+' <small>'+tr('points vs. v36','נקודות אחוז לעומת גרסה 36')+'</small></strong>'
  const cell=(a,i)=>'<td>'+number(num(a[i][i])+' / '+num(sum(a[i])))+number((100*a[i][i]/sum(a[i])).toFixed(1)+'%')+'</td>'
  get('classes').innerHTML='<table><thead><tr><th>'+tr('Detected','זוהו')+'</th><th>'+tr('Selected','המודל שנבחר')+'</th><th>v36</th></tr></thead><tbody>'+label.map((l,i)=>'<tr><th scope="row">'+l+'</th>'+cell(m,i)+cell(v,i)+'</tr>').join('')+'</tbody></table>'
  get('alarms').innerHTML=tr('False sleep-cluster alerts','זיהויי שווא של מפגשים בקבוצת השינה')+' &nbsp; <strong>'+falseSleep(m)+'</strong> '+tr('vs.','לעומת')+' '+falseSleep(v)+' '+tr('in v36.','בגרסה 36.')
  get('info').textContent=info[key]
  const previous=key!=='v33', later=key==='offline'
  const clue=later?tr('The archive model reads in both directions.','מודל הארכיון קורא את הרצף בשני הכיוונים.'):
    previous?tr('This model takes context from earlier calls only.','המודל הזה מקבל את ההקשר מקריאות קודמות בלבד.'):
    tr('The original encoder examines just the current call.','המקודד המקורי בוחן רק את הקריאה הנוכחית.')
  const diagram='<div class="v37-strip" dir="ltr" aria-hidden="true"><div class="'+(previous?'active':'')+'"></div><b></b><div class="'+(later?'active':'')+'"></div></div>'
  const axis='<div class="v37-axis" dir="ltr"><span>'+tr('Earlier calls','קריאות קודמות')+'</span><span>'+tr('Current call','קריאה נוכחית')+'</span><span>'+tr('Later calls','קריאות מאוחרות')+'</span></div>'
  get('archive').innerHTML='<div><div class="kicker">'+tr('ILLUSTRATION · INPUT WINDOW','המחשה · חלון ההקשר')+'</div><p>'+clue+'</p><span>'+tr('Highlighted sections show which calls provide context.','האזורים המוארים מציינים אילו קריאות מספקות הקשר.')+'</span></div><div>'+diagram+axis+'</div>' 
 }
 for(const g of [16,17])get(g).onclick=()=>{group=g;render()}
 render()
 const steps=[
  [tr('Learn the sound','לומדים את הצליל'),tr('We hid parts of each recording and trained a network to predict the missing sound. A second method found acoustic patterns that persist across neighboring calls.','הסתרנו מקטעים מהקלטות ואימנו רשת לחזות את הצליל החסר. שיטה נוספת איתרה דפוסי קול שחוזרים בקריאות סמוכות.')],
  [tr('Measure the gaps','מודדים את ההפסקות'),tr('We counted bursts and gaps in the archive, including clips where the speaker was unclear. Only relative intervals enter the main models. The archive does not capture every sound.','ספרנו קריאות ברצף ומדדנו הפסקות בארכיון, גם כשהיה קשה לזהות מי קרא. המודלים המרכזיים משתמשים במרווחי הזמן בלבד. הארכיון מכסה חלק מהקולות במושבה.')],
  [tr('Compare the models','משווים בין המודלים'),tr('We tested four neural architectures. The strongest archive result combined acoustic features, activity on both sides of each call and transitions learned from the training colony.','בדקנו ארבעה מבנים של רשתות נוירונים. התוצאה המובילה בניתוח הארכיון שילבה מאפייני קול, פעילות לפני ואחרי הקריאה ומעברים בין מצבים שלמדנו במושבת האימון.')]
 ]
 get('steps').innerHTML=steps.map(([title,copy],i)=>'<div><b>0'+(i+1)+'</b><h3>'+title+'</h3><p>'+copy+'</p></div>').join('')
 function row(title,copy){return '<h3>'+title+'</h3><div>'+copy.map(c=>'<p>'+c+'</p>').join('')+'</div>'}
 get('caveat').innerHTML=[
  tr('The main scores use both complete, unlabeled collections for calibration. In group 16, only 25 calls were perch displays. Getting one more right shifts balanced accuracy by a full point.','הכיול בהשוואה הראשית נעזר בכל ההקלטות בשתי הקבוצות ללא תוויות. בקבוצה 16 תועדו רק 25 קריאות איום. כל זיהוי נכון נוסף שלהן מעלה את הדיוק המאוזן בנקודת אחוז שלמה.'),
  tr('The archive model found more sleep-cluster calls than v36 for all ten callers. After accounting for the 3,542 settings we tried, the advantage in balanced accuracy was not statistically significant in a paired check by week (adjusted p = 0.994).',
     'מודל הארכיון זיהה יותר קריאות בקבוצת השינה מגרסה 36 אצל כל עשרת העטלפים. אחרי תיקון ל־3,542 ההגדרות שניסינו, היתרון בדיוק המאוזן לא היה מובהק בבדיקה מזווגת לפי שבועות (<bdi dir="ltr">p = 0.994</bdi> אחרי תיקון).'),
 ].map(p=>'<p>'+p+'</p>').join('')
 get('kicker').textContent=tr('02   /   SEPARATE TEST','02   /   בדיקה נפרדת')
 get('check').innerHTML=tr('Does the gain hold <em>on other calls?</em>','האם השיפור נשמר <em>בקריאות אחרות?</em>')
 get('about').textContent=tr('We fixed four models before scoring 14,186 additional recordings from the same two groups. Observers knew the context but could not tell which bat called. All four models used the same representation of sound (MFCCs). These scores belong to a separate test.',
 'קבענו את ארבעת המודלים לפני בדיקת 14,186 הקלטות נוספות מאותן שתי קבוצות. החוקרים זיהו את ההקשר אבל לא יכלו לקבוע איזה עטלף קרא. כל המודלים בבדיקה הנפרדת השתמשו באותו ייצוג של הצליל (MFCC).')
 const scores={"A":[38.23391343133059,34.395954819619135,36.31493412547486],"B":[44.164811812317716,39.975615691086816,42.07021375170227],"C":[44.5026283005011,39.62866418854714,42.065646244524125],"D":[47.83521573947132,44.905183534797665,46.3701996371345]}
 const names2={A:tr('Single call','קריאה בודדת'),B:tr('Sequence','רצף קריאות'),C:tr('Neural network','רשת נוירונים'),D:tr('Earlier activity','פעילות קודמת')}
 const cols=[tr('Model','מודל'),tr('Group 16','קבוצה 16'),tr('Group 17','קבוצה 17'),tr('Mean','ממוצע')]
 get('table').innerHTML='<table><caption>'+tr('Balanced accuracy · Same recordings for each model','דיוק מאוזן · כל המודלים נבדקו על אותן הקלטות')+'</caption><thead><tr>'+cols.map(c=>'<th scope="col">'+c+'</th>').join('')+'</tr></thead><tbody>'+Object.keys(names2).map(k=>'<tr data-test="'+k+'"><th scope="row">'+names2[k]+'</th>'+scores[k].map(value=>'<td>'+number(percent(value))+'</td>').join('')+'</tr>').join('')+'</tbody></table>'
 get('paired').innerHTML='<strong>'+number('+4.30')+'</strong><b>'+tr('points over the sequence model','נקודות אחוז מעל מודל הרצף')+'</b><p>'+tr('The model with earlier activity improved mean balanced accuracy from 42.07% to 46.37%. The neural variant and the sequence model both scored 42.07% after rounding.','המודל שהתחשב בפעילות הקודמת העלה את הדיוק המאוזן הממוצע מ־42.07% ל־46.37%. הגרסה עם רשת הנוירונים ומודל הרצף הגיעו שניהם ל־42.07% אחרי עיגול.')+'</p>'
 get('paired').innerHTML+='<div class="v37-p">'+tr('Holm-adjusted','אחרי תיקון הולם')+' · '+number('p = 0.0075')+'</div>'
 get('interpret').innerHTML=tr('The activity model detected <strong>1,013 more sleep-cluster calls</strong> than the sequence model and made 311 more false alerts. The two groups included the same animals as before. We still need independent colonies to test generalization.',
 'בהשוואה למודל הרצף, מודל הפעילות זיהה <strong>עוד 1,013 קריאות בקבוצת השינה</strong> והוסיף 311 התרעות שווא. אלה אותם עטלפים מהניסוי הקודם. כדי לבדוק הכללה עדיין צריך לבחון את המודל במושבות עצמאיות.')
 get('interpret').insertAdjacentHTML('beforebegin','<p id="v37-contrast">'+tr(
  'The sequence model summarized the preceding 4 and 24 calls. The activity model also measured how closely recordings clustered, added rhythm and spectral features, changed the regularization and used a filter for transitions between contexts. We tested those changes together.',
  'מודל הרצף סיכם את 4 ואת 24 הקריאות הקודמות. במודל הפעילות הוספנו מדדים של צפיפות ההקלטות, קצב ושינויים בצליל, שינינו את עוצמת הרגולריזציה והוספנו מסנן שמתחשב במעברים בין מצבים. בדקנו את כל השינויים יחד.'
 )+'</p>')
 get('evidence').innerHTML=row(tr('How strong is the evidence?','עד כמה הראיות חזקות?'),[
  tr('In the separate test, 17 of 21 weeks contributed positively to the gain of 4.30 points. We tested every way of flipping the signs of the weekly differences, keeping both groups together. After Holm correction for four comparisons, the exact two-sided test gave <strong>p = 0.0075</strong>. Using two-week blocks gave p = 0.0146 after correction.',
   'בבדיקה הנפרדת, 17 מתוך 21 שבועות תרמו לשיפור של 4.30 נקודות אחוז. בדקנו את כל הצירופים האפשריים של היפוך סימני ההפרשים השבועיים, בשתי הקבוצות יחד. במבחן הדו־צדדי התקבלה תוצאה מובהקת של <strong><bdi dir="ltr">p = 0.0075</bdi></strong> אחרי תיקון הולם לארבע השוואות. בחלוקה לתקופות של שבועיים התקבל <bdi dir="ltr">p = 0.0146</bdi> אחרי תיקון.'),
  tr('This test measures consistency over time in these groups. The same bats appear across weeks, which can make the weeks dependent. These p-values apply only to the separate test with earlier activity.',
   'הבדיקה מודדת עקביות לאורך זמן בקבוצות האלה. אותם עטלפים מופיעים בשבועות שונים, ולכן ייתכן שהשבועות תלויים זה בזה. ערכי המובהקות כאן מתייחסים רק לבדיקה הנפרדת של מודל הפעילות הקודמת.')
 ])
 get('week').innerHTML=row(tr('What if we have just one week?','מה קורה אחרי שבוע אחד של כיול?'),[
  tr('We pretrained on the source alone, then calibrated the fixed earlier-call model on 32 unlabeled calls in group 16 and 95 in group 17. On later calls, balanced accuracy rose from 48.89% to 57.94% in group 16 and from 56.28% to 59.98% in group 17 compared with v36.','ביצענו אימון מקדים רק במושבת האימון. כיילנו את המודל הקבוע שנעזר בקריאות קודמות על 32 קריאות ללא תוויות בקבוצה 16 ועל 95 בקבוצה 17. בקריאות הבאות עלה הדיוק המאוזן לעומת גרסה 36 מ־48.89% ל־57.94% בקבוצה 16 ומ־56.28% ל־59.98% בקבוצה 17.'),
  tr('In group 16 the model recognized 450 more sleep-cluster calls but raised 57 more false alerts. It detected 15 of the 25 perch displays, up from one, while missing more feeding and mating-protest calls.','בקבוצה 16 זיהינו עוד 450 קריאות בקבוצת השינה במחיר של 57 זיהויי שווא נוספים. זיהינו 15 מתוך 25 קריאות האיום לעומת אחת בעבר, והחמצנו יותר קריאות אכילה ומחאה על הזדווגות.')
 ])
 const film=get('film'),dialog=get('cinema')
 const track=film.querySelector('track[srclang="'+(I18N.he?'he':'en')+'"]')
 track.default=true
 get('watch').onclick=()=>{
  stop()
  dialog.showModal()
  if(!film.getAttribute('src'))film.src='transfer-v37.mp4?v=3700000001'
  if(track.track)track.track.mode='showing'
  film.play().catch(()=>{})
 }
 get('close').onclick=()=>dialog.close()
 dialog.onclose=()=>film.pause()
 film.onerror=()=>{get('film-error').hidden=false}
})()
