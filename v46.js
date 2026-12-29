// Only aggregate counts are embedded. See data/v46/v46.json and tests/offline.mjs.
'use strict'
;(()=>{
 const counts={"cuts":[0,0.5,0.6,0.7,0.75,0.8,0.85,0.9,0.95,0.99],"classes":["feeding","protest","threat","sleep"],"target":{"all":{"total":2733,"answered":[2733,2606,2447,2257,2135,2021,1835,1579,1143,300],"correct":[2383,2330,2240,2102,2003,1921,1765,1533,1129,300],"balanced":[0.8641797932273775,0.8840630589265959,0.9002862767214923,0.9127409330877388,0.9170624986915756,0.9324067663642577,0.949080799505747,0.9651955425412354,0.9834565261942023,null],"acceptedClasses":[[928,427,0,1378],[894,397,0,1315],[855,356,0,1236],[809,309,0,1139],[784,277,0,1074],[762,249,0,1010],[738,207,0,890],[698,156,0,725],[614,78,0,451],[237,2,0,61]],"matrix":[[842,23,10,53],[27,308,1,91],[0,0,0,0],[57,72,16,1233]],"fixed":37,"lost":33},"g1":{"total":760,"answered":[760,744,721,698,678,653,615,552,437,144],"correct":[726,718,701,684,667,645,610,550,436,144],"balanced":[0.9214986834908719,0.93535390847308,0.9421164485401792,0.9487614700708411,0.9524227601488356,0.9642101117510954,0.977419147017137,0.9958847736625515,0.9965277777777778,null],"acceptedClasses":[[393,102,0,265],[391,95,0,258],[387,83,0,251],[380,72,0,246],[373,67,0,238],[370,61,0,222],[364,52,0,199],[352,38,0,162],[326,15,0,96],[138,0,0,6]],"matrix":[[387,3,0,3],[11,83,0,8],[0,0,0,0],[6,1,2,256]],"fixed":3,"lost":4},"g2":{"total":1973,"answered":[1973,1862,1726,1559,1457,1368,1220,1027,706,156],"correct":[1657,1612,1539,1418,1336,1276,1155,983,693,156],"balanced":[0.806860902963883,0.8327722093801116,0.8584561049028053,0.8767203961046364,0.8817022372343156,0.90060342097742,0.9207424519943571,0.9345063114199191,0.9703852746106266,1.0],"acceptedClasses":[[535,325,0,1113],[503,302,0,1057],[468,273,0,985],[429,237,0,893],[411,210,0,836],[392,188,0,788],[374,155,0,691],[346,118,0,563],[288,63,0,355],[99,2,0,55]],"matrix":[[455,20,10,50],[16,225,1,83],[0,0,0,0],[51,71,14,977]],"fixed":34,"lost":29}},"no9":{"all":{"total":2733,"answered":[2733,2596,2421,2230,2118,1977,1796,1548,1094,251],"correct":[2324,2245,2145,2024,1950,1836,1684,1475,1062,251],"balanced":[0.844828644475251,0.8538839925999278,0.8699887321377789,0.8905321398602338,0.899200428626441,0.9104729104649465,0.916941207260875,0.9244792238876243,0.9583265537912795,null],"acceptedClasses":[[928,427,0,1378],[892,398,0,1306],[849,340,0,1232],[792,285,0,1153],[762,263,0,1093],[731,226,0,1020],[681,191,0,924],[620,142,0,786],[504,62,0,528],[179,1,0,71]],"matrix":[[833,21,14,60],[40,292,1,94],[0,0,0,0],[72,97,10,1199]],"fixed":46,"lost":27},"g1":{"total":760,"answered":[760,739,709,671,645,613,575,504,334,95],"correct":[724,707,687,657,633,605,569,499,334,95],"balanced":[0.9125429383429401,0.9141881620731095,0.9287439484787919,0.944112018012124,0.9461624821392122,0.9591919543228125,0.9671023965141612,0.9576802507836991,1.0,null],"acceptedClasses":[[393,102,0,265],[389,95,0,255],[380,79,0,250],[367,65,0,239],[355,60,0,230],[343,53,0,217],[326,45,0,204],[297,33,0,174],[219,10,0,105],[83,0,0,12]],"matrix":[[388,2,0,3],[11,80,0,11],[0,0,0,0],[5,1,3,256]],"fixed":10,"lost":1},"g2":{"total":1973,"answered":[1973,1857,1712,1559,1473,1364,1221,1044,760,156],"correct":[1600,1538,1458,1367,1317,1231,1115,976,728,156],"balanced":[0.7771143506075617,0.7935798231267458,0.811233515796766,0.8369522617083436,0.8522383751136698,0.8617538666070804,0.866780018007589,0.8912781969915494,0.9166531075825589,1.0],"acceptedClasses":[[535,325,0,1113],[503,303,0,1051],[469,261,0,982],[425,220,0,914],[407,203,0,863],[388,173,0,803],[355,146,0,720],[323,109,0,612],[285,52,0,423],[96,1,0,59]],"matrix":[[445,19,14,57],[29,212,1,83],[0,0,0,0],[67,96,7,943]],"fixed":36,"lost":26}}}
 const get=id=>document.getElementById('v46-'+id)
 const tr=(en,he)=>I18N.he?he:en
 const put=(id,en,he)=>{get(id).innerHTML=tr(en,he)}
 const fmt=x=>x.toLocaleString('en-US')
 const pct=x=>(100*x).toFixed(2)+'%'
 const ltr=x=>'<bdi dir="ltr">'+x+'</bdi>'
 const n=x=>ltr(fmt(x))
 const ratio=(x,y)=>ltr(fmt(x)+' / '+fmt(y))
 const rate=x=>ltr(pct(x))
 const sum=xs=>xs.reduce((a,b)=>a+b,0)
 if(I18N.he){
  document.title='BatChat · מודל אחד, שתי מושבות'
  get('title').innerHTML='מודל אחד, <em>שתי מושבות.</em>'
  get('intro').innerHTML='האם מודל שלמד לזהות את ההקשר של קריאה במושבה אחת יצליח גם באחרת? בעזרת הצליל והמרווחים בין הקריאות, בלי שעת היום, הגיע T2 לדיוק של '+rate(726/760)+' במושבה 1 ושל '+rate(1657/1973)+' במושבה 2.'
  get('scoreTitle').textContent='דיוק על כלל הקריאות'
  get('gain').textContent='2,383 מתוך 2,733 קריאות סווגו נכון'
  get('jump').textContent='איך המודלים עובדים יחד? ↓'
  get('research').textContent='לחוקרים ולחוקרות ←'
  get('k4').textContent='04   /   שיתוף פעולה מחקרי'
  get('collab').innerHTML='האם קריאות קודמות עוזרות לזהות את ההקשר <em>במושבה חדשה?</em>'
  get('sequence').textContent='נבדוק את אותן קריאות פעמיים. תחילה נשתמש רק בצליל של כל קריאה. אחר כך נוסיף עד 48 קריאות קודמות ואת מרווחי הזמן ביניהן, בלי זהות העטלף ובלי שעת היום. שגרת ההאכלה עשויה להסביר שיפור לכאורה.'
  get('need').textContent='אילו נתונים נחוצים?'
  get('samples').textContent='כדאי לבדוק אם הקלטות ממושבות מגוונות עם תיוג לפי וידאו ישפרו את האימון. נשמור מושבה נוספת בנפרד ונחשוף את התוויות שלה רק אחרי קיבוע התחזיות. צוות המחקר יוכל להריץ את הבדיקה במקום ולשתף נתונים מסכמים בלבד.'
  get('proposal').textContent='האם עריכת המשקולות עזרה?'
  get('hypothesis').innerHTML='אימנו רשת קשב קטנה על ציוני מודלים שנשמרו בניסויים קודמים. עריכה ישירה תיקנה שבע טעויות והוסיפה שמונה. הדיוק ירד מ־'+ltr('84.89%')+' ל־'+ltr('84.85%')+'. השארנו את '+ltr('T2')+' כמודל הייחוס.'
  get('brief').textContent='לבדיקת קריאות, להרצת הניסוי ולתוצאות המחקר באנגלית ←'
  get('data').textContent='תוצאות ושיטות'
  get('code').textContent='קוד הניתוח'
  get('previous').textContent='השוואה למאמר המקורי'
  get('film-title').textContent=document.title
  get('audio').textContent='קריינות ממוחשבת ותרשימים באנגלית'
  get('cc-label').textContent='כתוביות'
  get('off').textContent='ללא'
  get('download').innerHTML=ltr('MP4')+' עם כתוביות בעברית'
  get('close').textContent='סגירה'
  get('film-error').textContent='הנגן אינו זמין. אפשר להוריד את הסרט ולצפות בו במכשיר.'
 }
 put('k1','01   /   THE 95% TEST','01   /   היעד של 95%')
 put('question','What if the model can <em>skip a call?</em>','מה קורה כשהמודל <em>מוותר על תשובה?</em>')
 put('lead','T2 reached <strong>95.05% accuracy on the calls it answered</strong> when we required a score of at least 0.80. It left 712 calls unanswered. Move the threshold to see which calls drop out.',
 'בסף של 0.80 הגיע מודל T2 ל־<strong>'+rate(1921/2021)+' דיוק בקריאות שקיבלו תשובה</strong>. הוא השאיר 712 קריאות ללא מענה. הזיזו את המחוון כדי לראות אילו קריאות נשארות בחוץ.')
 put('a','Accuracy on answers','דיוק בתשובות')
 put('c','Share answered','שיעור המענה')
 put('label','Minimum score','סף למתן תשובה')
 put('all','Every call','כל הקריאות')
 put('few','Highest scores only','הציונים הגבוהים ביותר')
 put('reset','Answer all','מענה לכולן')
 put('example','Try 0.80','סף 0.80')
 put('which','Share answered by context','שיעור המענה לפי הקשר')
 put('warning','The model answers when its highest score reaches the threshold. Scores are uncalibrated. The cuts at 0.70, 0.80, 0.90 and 0.95 were planned. Other positive cuts are exploratory. High accuracy on a small subset may omit entire contexts.',
 'המודל עונה כשהציון הגבוה ביותר עובר את הסף או שווה לו. הציון אינו הסתברות מכוילת. הספים 0.70, 0.80, 0.90 ו־0.95 נקבעו מראש. הספים החיוביים האחרים נבדקו בהמשך. בסף גבוה עלולות להישאר בחוץ כל הקריאות מסוג מסוים.')
 const groups={all:tr('Both colonies','שתי המושבות'),g1:tr('Colony 1','מושבה 1'),g2:tr('Colony 2','מושבה 2')}
 const training={target:tr('Main training','אימון ראשי'),no9:tr('Without group 9','ללא קבוצה 9')}
 const labels=tr(['Feeding','Protest','Threat','Sleep cluster'],['אכילה','מחאה','איום','קבוצת שינה'])
 const legend=tr(['correct','wrong','unanswered'],['נכונות','שגויות','ללא מענה'])
 let group='all',mode='target'
 function controls(id,label,options,select){
  const box=get(id)
  box.setAttribute('aria-label',label)
  for(const [key,text] of Object.entries(options)){
   const b=document.createElement('button')
   b.type='button'
   b.id='v46-'+id+'-'+key
   b.innerHTML=text
   b.onclick=()=>select(key)
   box.appendChild(b)
  }
 }
 function highlight(id,key){
  for(const b of get(id).children)b.setAttribute('aria-pressed',String(b===get(id+'-'+key)))
 }
 const slider=get('cut')
 function dial(){
  const i=+slider.value, row=counts[mode][group]
  const total=row.total, a=row.answered[i], hits=row.correct[i]
  const cut=counts.cuts[i].toFixed(2)
  slider.setAttribute('aria-valuetext',cut)
  get('value').textContent=cut
  get('acc').textContent=pct(hits/a)
  get('cov').textContent=pct(a/total)
  get('reset').setAttribute('aria-pressed',String(i===0))
  get('example').setAttribute('aria-pressed',String(counts.cuts[i]===.80))
  get('key').innerHTML=[hits,a-hits,total-a].map((v,k)=>{
   get('track').children[k].style.width=pct(v/total)
   return '<span>'+n(v)+' '+legend[k]+'</span>'
  }).join('')
  put('text',n(hits)+' correct out of '+n(a)+' answers. Counting skips as misses gives <strong>'+rate(hits/total)+'</strong> across all '+n(total)+' calls.',
   n(hits)+' תשובות נכונות מתוך '+n(a)+' תשובות. מתוך כל '+n(total)+' הקריאות, <strong>'+rate(hits/total)+'</strong> קיבלו תשובה נכונה.')
  get('bars').innerHTML=[0,1,3].map(j=>{
   const count=row.acceptedClasses[i][j], base=sum(row.matrix[j])
   return '<div><div class="v46-line"><span>'+labels[j]+'</span>'+ratio(count,base)+'</div><div class="v46-track"><i style="width:'+pct(count/base)+'"></i></div>'+rate(count/base)+'</div>'
  }).join('')
 }
 function select(){
  highlight('groups',group)
  highlight('training',mode)
  dial()
  const m=counts[mode][group].matrix
  const total=counts[mode][group].total,correct=counts[mode][group].correct[0]
  const key=groups[group]+' · '+training[mode]
  put('show','All calls before filtering · '+key+' · '+rate(correct/total),'כל הקריאות לפני סינון · '+key+' · '+rate(correct/total))
  get('matrix').innerHTML='<table><caption>'+tr('Rows show the observed context. Columns show the prediction.','השורות מציגות את ההקשר שנצפה. העמודות מציגות את תחזית המודל.')+'</caption><thead><tr><th scope="col">'+tr('Observed','נצפה')+'</th>'+labels.map(x=>'<th scope="col">'+x+'</th>').join('')+'</tr></thead><tbody>'+
   [0,1,3].map(j=>'<tr><th scope="row">'+labels[j]+'</th>'+m[j].map((x,k)=>'<td>'+(k===j?'<strong>'+n(x)+'</strong>':n(x))+'</td>').join('')+'</tr>').join('')+'</tbody></table>'
  const confused=m[1][3]+m[3][1]
  put('misread','T2 confused mating protests and sleep-cluster interactions in '+n(confused)+' of '+n(total-correct)+' errors. No threats were labeled. All '+n(sum(m.map(r=>r[2])))+' threat predictions counted as errors.',
   'ב־'+n(confused)+' מתוך '+n(total-correct)+' טעויות המודל בלבל בין מחאה בהקשר הזדווגות לבין מפגש בקבוצת שינה. אף קריאה לא תויגה כאיום. כל '+n(sum(m.map(r=>r[2])))+' תחזיות האיום נספרו כטעויות.')
 }
 controls('groups',tr('Test colonies','מושבות לבדיקה'),groups,k=>{group=k;select()})
 controls('training',tr('Training set','קבוצות אימון'),training,k=>{mode=k;select()})
 slider.oninput=dial
 get('reset').onclick=()=>{slider.value=0;dial()}
 get('example').onclick=()=>{slider.value=counts.cuts.indexOf(.80);dial()}
 select()
 put('k2','02   /   INSIDE T2','02   /   בתוך מודל T2')
 put('inside','One call, <em>three sources of evidence.</em>','קריאה אחת, <em>שלושה מקורות מידע.</em>')
 put('method','We trained a transfer layer on labeled calls from one summer colony and tested it on the other, then switched roles. The first week in each colony supplied unlabeled calibration data. Select a path to trace its contribution.',
 'אימנו שכבת העברה על קריאות מתויגות ממושבת קיץ אחת ובדקנו אותה בשנייה. אחר כך החלפנו תפקידים. השבוע הראשון בכל מושבה שימש לכיול ללא תוויות. בחרו רכיב כדי לראות איך הוא תורם להחלטה.')
 const branches={
  trees:[42,tr('Trees and regression','עצים ורגרסיה'),tr('Has activity just changed?','האם דפוס הפעילות השתנה?'),tr('A new ensemble compares sound scores with recent activity. It counts earlier recordings over windows from 10 seconds to 12 hours and measures pauses in a burst. Logistic regression and three tree models combine these clues.','הרכיב החדש משווה בין ציוני הצליל לפעילות האחרונה. הוא סופר התחלות של הקלטות קודמות בחלונות שבין עשר שניות ל־12 שעות ובודק הפסקות ברצף. רגרסיה לוגיסטית ושלושה מודלים של עצי החלטה מחברים את המידע.')],
  R2:[32,tr('R2 · Sequence network','R2 · רשת רצף'),tr('Which calls sound related?','אילו קריאות קשורות זו לזו?'),tr('A small neural network compares the current call with up to 48 earlier ones. Three attention heads weigh similarity and elapsed time at different scales. The network first scores feeding, then separates mating protest from interaction in a sleeping cluster.','רשת נוירונים קטנה משווה את הקריאה לעד 48 קריאות קודמות. שלושה ראשי קשב משקללים דמיון ואת הזמן שחלף בטווחים שונים. הרשת מעריכה תחילה אם מדובר באכילה, ואז מבחינה בין מחאה בהקשר הזדווגות למפגש בקבוצת שינה.')],
  H2:[26,tr('H2 · Activity history','H2 · היסטוריית פעילות'),tr('What was happening before?','מה התרחש קודם?'),tr('Even recordings without behavior labels can help. H2 uses previous recording starts and summaries of segments that already ended. A long pause followed by a burst of calls gives different evidence from a steady stream.','גם הקלטות בלי תווית התנהגות יכולות לעזור. H2 נעזר בזמני ההתחלה היחסיים של הקלטות קודמות ובסיכומי מקטעים שכבר הסתיימו. הפסקה ארוכה שאחריה פרץ קריאות מספקת מידע שונה מרצף בקצב קבוע.')]
 }
 function path(key){
  highlight('paths',key)
  const [weight,name,title,info]=branches[key]
  get('detail').innerHTML='<h3>'+title+'</h3><p>'+info+'</p>'
  document.querySelectorAll('.v46-feed path').forEach((p,i)=>p.classList.toggle('selected',Object.keys(branches)[i]===key))
 }
 controls('paths',tr('Explore a component','בחירת רכיב'),Object.fromEntries(Object.entries(branches).map(([k,[weight,name]])=>[k,'<bdi dir="ltr">'+weight+'%</bdi><span>'+name+'</span>'])),path)
 path('R2')
 put('mix','T2 blends log scores for three contexts using these weights. The baseline threat score stays in the four-way decision. The model uses pre-cut clips and earlier events, with no time of day, microphone ID or bat identity. Gaps can still reflect feeding schedules.',
 'המשקלים חלים על הלוגריתמים של ציוני שלושת ההקשרים. ציון האיום ממודל הבסיס נשמר כאפשרות רביעית. המודל נעזר במקטעים שהוכנו מראש ובאירועים קודמים, בלי שעת היום, מזהה המיקרופון או זהות העטלף. המרווחים עדיין עשויים לשקף את שגרת ההאכלה.')
 put('k3','03   /   ALL CALLS · MAIN TRAINING','03   /   כל הקריאות · אימון ראשי')
 put('results','Four more calls <em>classified correctly.</em>','עוד ארבע קריאות <em>סווגו נכון.</em>')
 put('delta','<p>We tested ten new variants. The planned combination J got 86.79% right. T2 led on accuracy, correcting 37 of H2’s mistakes and introducing 33 new ones. That added five correct answers in colony 2 and cost one in colony 1.</p><p>R2 still leads on mean recall. It gives more weight to recognizing rare contexts than overall accuracy does.</p><p>For the main run we removed encounters with known shared bats from group 9. Excluding the entire group from training brought T2 down to <strong>85.03%</strong>.</p>',
 '<p>בדקנו עשר חלופות חדשות. השילוב הראשי שתכננו, J, הגיע ל־86.79% דיוק. T2 הוביל בדיוק הכולל. הוא תיקן 37 טעויות של H2 והוסיף 33 טעויות חדשות. במושבה 2 המודל זיהה נכון חמש קריאות נוספות, ובמושבה 1 זיהה קריאה אחת פחות.</p><p>R2 עדיין מוביל בשיעור הזיהוי המאוזן. במדד הזה יש לזיהוי של מצבים נדירים יותר משקל מאשר בדיוק הכולל.</p><p>באימון הראשי הסרנו מקבוצה 9 מפגשים שבהם זיהינו עטלפים משותפים. כשהסרנו את כל הקבוצה מהאימון ירד הדיוק של T2 ל־<strong>85.03%</strong>.</p>')
 const board=[["H2", 2379, 0.85816626706303], ["R2", 2352, 0.8768054156240763], ["J", 2372, 0.8634094042889087], ["T2", 2383, 0.8641797932273775]]
 get('table').innerHTML='<thead><tr>'+tr(['Model','Correct','Accuracy','Mean recall'],['מודל','נכונות','דיוק','זיהוי מאוזן']).map(x=>'<th scope="col">'+x+'</th>').join('')+'</tr></thead><tbody>'+board.map(([key,hits,balanced])=>{
  const cell=(x,mark)=>'<td>'+(mark?'<strong>'+rate(x)+'</strong>':rate(x))+'</td>'
  return '<tr data-model="'+key+'"><th scope="row">'+ltr(key)+'</th><td>'+n(hits)+'</td>'+cell(hits/2733,key==='T2')+cell(balanced,key==='R2')+'</tr>'
 }).join('')+'</tbody>'
 put('scoring','Accuracy gives each call equal weight. Mean recall averages recognition rates for feeding, mating protest and sleep-cluster interaction within each colony, then gives both colonies equal weight.',
 'בדיוק הכולל לכל קריאה משקל שווה. בזיהוי המאוזן מחשבים בכל מושבה את ממוצע שיעורי הזיהוי של אכילה, מחאה ומפגש בקבוצת שינה. אחר כך נותנים לשתי המושבות משקל שווה.')
 put('errors','<h3>Where did all 31 methods fail?</h3><p>All 31 missed the same 197 calls. Of those, 183 came from colony 2. Choosing the best existing answer for each call, even with the labels in hand, could reach only 92.79%. A model that makes a new decision can go further.</p><p>The gain over H2 was not statistically significant (two-sided colony sign-flip test, p = 1.00). We used both colonies during development. Testing on independent colonies is still ahead.</p><p>Earlier studies used different training data. Unlike v43, this test uses labels from one summer colony to classify the other. The original group 16 sleep test used a different split. Group 16 now contributes training calls.</p>',
 '<h3>איפה טעו כל 31 השיטות?</h3><p>כל השיטות החמיצו את אותן 197 קריאות, מהן 183 במושבה 2. אפילו אם היינו יודעים מהי התשובה הנכונה לכל קריאה, בחירה מתוך התשובות הקיימות הייתה מגיעה לכל היותר ל־92.79%. מודל שמסיק תשובה חדשה יכול לעבור את הגבול הזה.</p><p>השיפור לעומת H2 אינו מובהק סטטיסטית במבחן דו־צדדי של החלפת סימנים ברמת המושבה ('+ltr('p = 1.00')+'). שתי המושבות שימשו אותנו גם בפיתוח. עדיין נדרשת בדיקה במושבות עצמאיות.</p><p>מאז גרסה 43 השתנה האימון. כעת נעזרים בתוויות של מושבת קיץ אחת כדי לסווג את הקריאות של השנייה. גם מבחן השינה המקורי בקבוצה 16 השתמש בחלוקה אחרת. היום קריאות מקבוצה 16 משמשות לאימון.</p>')
 const film=get('film'),dialog=get('cinema')
 const tracks=[...film.querySelectorAll('track')].map(t=>t.track).filter(Boolean)
 const cc=get('cc'),strip=get('subtitles'),line=get('caption')
 // Hebrew subtitles are the default in both page languages. Keep the plots
 // unobstructed in the dialog and hand the same track to the fullscreen player.
 let choice=film.querySelector('track[default]').track
 function caption(){
  strip.hidden=choice?.mode!=='hidden'||film.ended
  if(strip.hidden){line.textContent='';return}
  const cues=choice.activeCues
  line.textContent=cues?.length?cues[0].text.replace(/\n/g,' '):''
  line.lang=choice.language
  line.dir=choice.language==='he'?'rtl':'ltr'
 }
 const native=()=>document.fullscreenElement===film||film.webkitDisplayingFullscreen
 function setMode(){
  for(const t of tracks){
   const mode=t===choice?(native()?'showing':'hidden'):'disabled'
   if(t.mode!==mode)t.mode=mode
  }
  caption()
 }
 for(const t of tracks)t.oncuechange=caption
 film.textTracks?.addEventListener?.('change',()=>{
  const selected=tracks.find(x=>x.mode==='showing')
  if(selected){
   choice=selected
   cc.value=choice.language
   setMode()
  }else if(choice?.mode==='disabled'&&film.readyState>0){
   choice=null
   cc.value=''
   caption()
  }
 })
 cc.onchange=()=>{
  choice=tracks.find(t=>t.language===cc.value)
  setMode()
 }
 film.addEventListener('ended',caption)
 film.addEventListener('playing',setMode)
 film.addEventListener('loadedmetadata',setMode)
 document.addEventListener('fullscreenchange',setMode)
 film.addEventListener('webkitbeginfullscreen',setMode)
 film.addEventListener('webkitendfullscreen',setMode)
 let previous=''
 function watch(play){
  if(document.getElementById('lab')) stop()
  if(!dialog.open){
   previous=location.hash==='#v46-cinema'?'':location.hash
   dialog.showModal()
  }
  if(!film.getAttribute('src'))film.src='batchat-v46.mp4?v=4600000002'
  setMode()
  if(play)film.play().catch(()=>{})
 }
 get('watch').onclick=()=>watch(true)
 get('close').onclick=()=>dialog.close()
 dialog.onclose=()=>{
  film.pause()
  if(location.hash==='#v46-cinema')history.replaceState(null,'',location.pathname+location.search+previous)
 }
 film.onerror=()=>{get('film-error').hidden=false}
 const share=()=>{if(location.hash==='#v46-cinema')watch(false)}
 window.addEventListener('hashchange',share)
 share()
})()
