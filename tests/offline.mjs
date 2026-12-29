// Test offline integration with a DOM fixture. No external network requests.
import {JSDOM, VirtualConsole} from 'jsdom'
import assert from 'node:assert/strict'
import fs from 'node:fs'
// The standalone research page embeds only the current film and no lab data.
function checkStudy(){
 let page=fs.readFileSync('release/BatChat.html','utf8')
 assert.doesNotMatch(page,/window\.BAT_PACK|<script src=|<link rel="stylesheet"/)
 for(const [uri,path] of [
  ['video/mp4','batchat-v46.mp4'],['image/jpeg','assets/batchat-v46-poster.jpg'],
  ['image/png','assets/egypt.png'],['text/vtt','batchat-v46.en.vtt'],['text/vtt','batchat-v46.he.vtt']
 ]){
  const encoded='data:'+uri+';base64,'+fs.readFileSync('dist/'+path).toString('base64')
  assert.ok(page.includes(encoded),path)
  page=page.replaceAll(encoded,encoded.slice(0,48))
 }
 for(const file of ['batchat-v46-en-he.mp4','research/index.html','research/review.html']){
  assert.ok(fs.readFileSync('release/'+file).equals(fs.readFileSync('dist/'+file)),file)
 }
 for(const lang of ['en','he']){
  const errors=[]
  const virtualConsole=new VirtualConsole()
  virtualConsole.on('jsdomError',err=>errors.push(err.message))
  const site=new JSDOM(page,{runScripts:'dangerously',url:'file:///BatChat.html?lang='+lang,virtualConsole})
  const d=site.window.document
  assert.deepEqual(errors,[])
  assert.equal(d.documentElement.lang,lang)
  assert.equal(d.querySelectorAll('video').length,1)
  assert.equal(d.querySelector('#v46-film').lang,'en')
  assert.equal(d.querySelector('#v46-film track[default]').srclang,'he')
  assert.equal(d.querySelector('#v46-cc').value,'he')
  assert.equal(d.querySelector('#v46-acc').textContent,'95.05%')
  d.querySelector('#v46-reset').click()
  assert.equal(d.querySelector('#v46-acc').textContent,'87.19%')
  assert.equal(d.querySelector('#v46-research').getAttribute('href'),'research/index.html')
  assert.equal(d.querySelector('#review-link').getAttribute('href'),'research/review.html')
  assert.equal(d.querySelector('#classify,#lab,#v43'),null)
  assert.deepEqual(errors,[])
  site.window.close()
 }
 console.log('Standalone research page and film verified in English and Hebrew')
}
checkStudy()

// Verify all video bytes before parsing the UI. Parsing the large base64
// attributes twice otherwise exhausts the default Node heap on some hosts.
function fixture(){
 let page=fs.readFileSync('tests/.legacy-bundle.html','utf8')
 const clips={'film':'batchat','v34-film':'context-v34','v35-film':'context-v35','v36-film':'sequence-v36','v37-film':'transfer-v37','v38-film':'context-v38','v39-film':'transfer-v39','v40-film':'update-v40','v41-film':'transfer-v41','v42-film':'circuit-v42','v43-film':'routing-v43','v46-film':'batchat-v46'}
 for (const [id,stem] of Object.entries(clips)){
  const start='<video id="'+id+'" src="data:video/mp4;base64,'
  const at=page.indexOf(start)
  assert.ok(at>=0,id)
  const first=at+start.length
  const last=page.indexOf('"',first)
  assert.ok(last>first)
  assert.ok(Buffer.from(page.slice(first,last),'base64').equals(fs.readFileSync('dist/'+stem+'.mp4')),id)
  page=page.slice(0,first+32)+page.slice(last)
 }
 return page
}
const html=fixture()
const errors=[]
const v=new VirtualConsole()
v.on('jsdomError',err=>errors.push(err.message))
const dom=new JSDOM(html,{runScripts:'dangerously',pretendToBeVisual:true,virtualConsole:v,beforeParse(w){
 w.WebAssembly=WebAssembly
 const ctx=new Proxy({},{get:()=>()=>ctx})
 w.HTMLCanvasElement.prototype.getContext=()=>ctx
 w.HTMLElement.prototype.scrollIntoView=()=>{}
 w.HTMLMediaElement.prototype.pause=()=>{}
}})
const d=dom.window.document,el=id=>d.getElementById(id)
for(let i=0;i<100&&el('play').disabled;i++)await new Promise(resolve=>setTimeout(resolve,30))
assert.deepEqual(errors,[])
assert.equal(el('engine').textContent,'Rust · WebAssembly')
assert.equal(el('count').textContent,'Reply · 9 syllables')
el('preset').children[1].click()
assert.equal(el('count').textContent,'Reply · 17 syllables')
el('delay').value=201
el('delay').dispatchEvent(new dom.window.Event('input'))
assert.equal(el('delayVal').textContent,'201 ms')
el('sample').click()
assert.equal(el('result').hidden,false)
assert.ok(el('scanText').textContent.includes('150 windows'))
el('context').children[1].click()
assert.ok(el('forecast').textContent.includes('0.9%'))
el('reset').click()
assert.equal(el('delayVal').textContent,'178 ms')
assert.ok(el('film').getAttribute('src').startsWith('data:video/mp4'))
assert.equal(el('identity').options.length,74)
assert.equal(el('fly').disabled,false)
assert.equal(el('behaviors').children.length,4)
assert.match(el('benchmark').textContent,/0\.2270/)
el('guess').querySelector('button').click()
assert.equal(el('reveal').hidden,false)
assert.equal(el('afterTrial').hidden,false)
assert.equal(el('jumpMenu').options.length,12)
assert.equal(el('profileBat').options.length,74)
assert.equal(el('clSamples').children.length,8)
assert.equal(el('clRows').children.length,3)
assert.equal(el('fourScores').children.length,5)
assert.equal(el('colonyScores').children.length,6)
assert.equal(el('colonyContexts').children.length,4)
assert.equal(el('colonyScale').children.length,6)
assert.equal(el('colonyScores').children[2].cells[1].textContent,'38.1%')
assert.equal(el('colonyScores').children[2].cells[2].textContent,'36.5%')
assert.equal(el('fourScores').children[3].cells[2].textContent,'52.3%')
assert.equal(el('clFeed').textContent,'Feeding 97%')
el('clNext').click()
el('clNext').click()
assert.equal(el('clTitle').textContent,'Sleep cluster')
el('clReveal').click()
assert.equal(el('clObservation').textContent,'Observed setting · Feeding')
el('clSamples').firstChild.click()
assert.equal(el('clObservation').hidden,true)
assert.equal(el('turnFile').options.length,6)
assert.equal(el('chapters').children.length,13)
assert.ok(el('pairMetrics').textContent.includes('117'))
assert.ok(el('generatorTest').textContent.includes('179'))
el('amount').value=7
el('amount').dispatchEvent(new dom.window.Event('input'))
assert.equal(el('delta').textContent,'+7 kHz')
el('turnRight').click()
assert.equal(el('heading').textContent,'15°')
el('forward').click()
assert.match(el('progress').textContent,/23\.0/)
el('restart').click()
assert.equal(el('heading').textContent,'0°')
for(const movie of ['film','v34-film','v35-film','v36-film','v37-film','v38-film','v39-film','v40-film','v41-film','v42-film','v43-film','v46-film']){
 const player=el(movie)
 assert.ok(player.getAttribute('src').startsWith('data:video/mp4'))
 assert.ok(player.getAttribute('poster').startsWith('data:image/jpeg'))
 const captions=[...player.querySelectorAll('track')]
 assert.deepEqual(captions.map(t=>t.srclang),['en','he'])
 assert.ok(captions.every(t=>t.src.startsWith('data:text/vtt')))
}
assert.equal(el('v34-film').querySelector('track[default]').srclang,'en')
assert.equal(el('v34-settings').children.length,4)
assert.equal(el('v34-call').getAttribute('aria-pressed'),'true')
assert.equal(el('v34-settings').lastChild.getAttribute('aria-pressed'),'true')
assert.match(el('v34-matrix').textContent,/881 \/ 1,324/)
el('v34-caller').click()
assert.equal(el('v34-call').getAttribute('aria-pressed'),'false')
assert.equal(el('v34-caller').getAttribute('aria-pressed'),'true')
assert.match(el('v34-matrix').textContent,/888 \/ 1,324/)
el('v34-settings').firstChild.click()
assert.match(el('v34-matrix').textContent,/138 \/ 256/)
assert.equal(el('v34-settings').firstChild.getAttribute('aria-pressed'),'true')
assert.equal(el('v34-settings').lastChild.getAttribute('aria-pressed'),'false')
assert.match(el('v34-transfer-scores').textContent,/1,092 \/ 4,259/)
// Audit both test colonies against the aggregate publication, including cross-role controls.
const v35Results=JSON.parse(fs.readFileSync('data/v35/summary.json'))
const v35=id=>el('v35-'+id)
const balanced=(hits,total)=>hits.reduce((a,n,i)=>a+25*n/total[i],0)
const showBA=(hits,total)=>balanced(hits,total).toFixed(2)+'%'
const formatCount=n=>n.toLocaleString('en-US')
assert.equal(v35('film').querySelector('track[default]').srclang,'en')
assert.equal(v35('16').getAttribute('aria-pressed'),'true')
assert.equal(v35('base').value,'v33')
assert.equal(v35('score').textContent,showBA(v35Results['16'].combined,v35Results['16'].total))
assert.ok(v35('intro').textContent.includes(formatCount(v35Results['16'].combined[3])))
for(const [idx,group] of ['16','17'].entries()){
 v35(group).click()
 const entry=v35Results[group]
 const {total,combined,fp}=entry
 assert.equal(v35(group).getAttribute('aria-pressed'),'true')
 assert.equal(v35(idx?'16':'17').getAttribute('aria-pressed'),'false')
 assert.ok(v35('cohort').textContent.includes(formatCount(total.reduce((a,b)=>a+b))))
 for(const key of ['v33','sound','clock','source','shifted','always','hierarchy','timedHierarchy']){
  v35('base').value=key
  v35('base').dispatchEvent(new dom.window.Event('change'))
  const alternatives={
   always:[0,0,0,total[3]],
   hierarchy:idx?[203,107,5,3977]:[222,78,3,1092],
   timedHierarchy:idx?[244,127,20,4428]:[289,76,6,1499]
  }
  const ref=alternatives[key]||entry[key]
  for(const [row,name] of [[combined,'main'],[ref,'ref']]){
   assert.equal(v35('head').querySelector('.v35-'+name+' strong').textContent,showBA(row,total))
   for(let j=0;j<4;j++){
    const label=v35('bars').querySelector('[data-observed="'+j+'"] .v35-'+name+' .v35-tally')
    assert.equal(label.firstChild.textContent,formatCount(row[j])+' / '+formatCount(total[j]))
    assert.equal(label.lastChild.textContent,(100*row[j]/total[j]).toFixed(1)+'%')
   }
  }
  if(fp[key]!=null)assert.ok(v35('insight').textContent.includes(formatCount(fp[key])))
  assert.ok(v35('insight').textContent.includes(formatCount(fp.combined)))
 }
 for(const key of ['sound','clock','combined']){
  const score=v35('controls').querySelectorAll('[data-model="'+key+'"] .v35-tally bdi')[idx]
  assert.equal(score.textContent,showBA(entry[key],total))
 }
}
for(const [button,key] of [['shift','shifted'],['real','combined']]){
 v35(button).click()
 assert.equal(v35(button).getAttribute('aria-pressed'),'true')
 assert.deepEqual([...v35('shifted').querySelectorAll('strong')].map(e=>e.textContent),
  ['16','17'].map(group=>balanced(v35Results[group][key],v35Results[group].total).toFixed(1)+'%'))
}
// Replay both directions against the published matrices.
// Verify the two training regimes and each slider stop against the public chart.
const v46=id=>el('v46-'+id)
const chart46=JSON.parse(fs.readFileSync('data/v46/v46.json'))
const models46=JSON.parse(fs.readFileSync('data/v46/results.json')).models
const pct46=x=>(100*x).toFixed(2)+'%'
const num46=x=>x.toLocaleString('en-US')
assert.equal(d.querySelector('h1').id,'v46-title')
assert.equal(d.querySelectorAll('h1').length,1)
assert.equal(v46('score').textContent,pct46(models46.T2['0'].all.accuracy))
assert.equal(v46('film').lang,'en')
assert.equal(v46('film').querySelector('track[default]').srclang,'he')
assert.equal(v46('cc').value,'he')
assert.deepEqual([...v46('cc').options].map(o=>o.value),['he','en',''])
assert.match(v46('download').href,/batchat-v46-en-he\.mp4/)
assert.equal(v46('acc').textContent,'95.05%')
assert.equal(v46('cov').textContent,'73.95%')
for(const row of v46('table').tBodies[0].rows){
 const ref=models46[row.dataset.model]['0'].all
 assert.deepEqual([...row.cells].slice(1).map(c=>c.textContent),[num46(ref.hits),pct46(ref.accuracy),pct46(ref.balanced)])
}
for(const t of ['target','no9']){
 v46('training-'+t).click()
 for(const g of ['all','g1','g2']){
  v46('groups-'+g).click()
  const r=chart46[t][g]
  const m=[...v46('matrix').querySelectorAll('tbody td')].map(c=>c.textContent)
  assert.deepEqual(m,[0,1,3].flatMap(k=>r.matrix[k].map(num46)))
  for(const [i,cut] of chart46.cuts.entries()){
   v46('cut').value=String(i)
   v46('cut').dispatchEvent(new dom.window.Event('input'))
   assert.equal(v46('value').textContent,cut.toFixed(2))
   assert.equal(v46('acc').textContent,pct46(r.correct[i]/r.answered[i]))
   assert.equal(v46('cov').textContent,pct46(r.answered[i]/r.total))
   assert.deepEqual([...v46('key').querySelectorAll('bdi')].map(b=>b.textContent),[r.correct[i],r.answered[i]-r.correct[i],r.total-r.answered[i]].map(num46))
   assert.deepEqual([...v46('bars').querySelectorAll('.v46-line bdi')].map(b=>b.textContent),
    [0,1,3].map(k=>num46(r.acceptedClasses[i][k])+' / '+num46(r.acceptedClasses[0][k])))
  }
 }
}
for(const k of ['trees','R2','H2']){
 v46('paths-'+k).click()
 assert.equal(v46('paths-'+k).getAttribute('aria-pressed'),'true')
 assert.equal(v46('paths').querySelectorAll('[aria-pressed=true]').length,1)
 assert.ok(v46('detail').textContent.length>85)
}
// Every displayed v43 score and attention overview comes from public aggregates.
const v43=id=>el('v43-'+id)
const pct43=x=>(100*x).toFixed(2)+'%'
const num43=n=>n.toLocaleString('en-US')
const read43=(t,name)=>JSON.parse(fs.readFileSync('data/v43/'+(t==='no9'?'no9/':'')+name+'.json'))
assert.equal(v43('score').textContent,pct43(read43('filtered','results').summary.P.mean_ba))
assert.equal(v43('film').querySelector('track[default]').srclang,'en')
assert.equal(v43('models-P').getAttribute('aria-pressed'),'true')
assert.equal(v43('title').tagName,'H2')
assert.equal(v43('wire').hash,'#circuit42')
for(const t of ['filtered','no9']){
 const {groups,summary,room8}=read43(t,'results')
 v43('training-'+t).click()
 v43('alternate-'+t).click()
 v43('fit-'+t).click()
 for(const id of ['training','alternate','fit'])assert.equal(v43(id+'-'+t).getAttribute('aria-pressed'),'true')
 assert.equal(v43('models').children.length,Object.keys(summary).length)
 for(const g of ['1','2','both']){
  v43('groups-'+g).click()
  assert.equal(v43('groups-'+g).getAttribute('aria-pressed'),'true')
  const report=g==='both'?summary:groups[g]
  for(const [k,r] of Object.entries(report)){
   const b=v43('models-'+k)
   b.click()
   assert.equal(b.getAttribute('aria-pressed'),'true')
   assert.equal(b.querySelector('b').textContent,pct43(r.mean_ba??r.ba))
   for(const i of [0,1,3]){
    const row=v43('matrix').querySelector('[data-context="'+i+'"]')
    const hits=r.matrix[i][i],n=r.matrix[i].reduce((a,b)=>a+b)
    assert.equal(row.querySelector('b').textContent,pct43(hits/n))
    assert.equal(row.querySelector('bdi').textContent,num43(hits)+' / '+num43(n))
   }
   assert.ok(v43('slips').textContent.includes(num43(r.correct)))
   assert.ok(v43('slips').textContent.includes(num43(r.sleep_fp)))
   assert.equal(v43('paired').hidden,g!=='both'||k==='X')
   if(g==='both'&&k!=='X'){
    assert.ok(v43('paired').textContent.includes(num43(r.fixes)))
    assert.ok(v43('paired').textContent.includes(num43(r.losses)))
   }
  }
 }
 for(const [k,r] of Object.entries(room8)){
  const row=v43('holdout').querySelector('[data-model="'+k+'"]')
  assert.deepEqual([...row.querySelectorAll('td')].map(cell=>cell.textContent),[r.matrix[0][0]+' / 65',r.sleep_tp+' / 121',pct43(r.feeding_sleep_mean)])
 }
 const att=read43(t,'attention'),router=read43(t,'router')
 for(const g of ['1','2','8']){
  v43('stream-'+g).click()
  v43('view-lag').click()
  assert.equal(v43('lags').hidden,false)
  assert.equal(v43('columns').children.length,48)
  for(const n of [1,6,12,48]){
   v43('window').value=n
   v43('window').dispatchEvent(new dom.window.Event('input'))
   assert.equal(v43('columns').querySelectorAll('.recent').length,n)
   assert.equal(v43('message').querySelector('strong').textContent,pct43(att[g].mean_attention_by_lag.slice(0,n).reduce((a,b)=>a+b)))
  }
  v43('view-age').click()
  assert.equal(v43('ages').hidden,false)
  for(const [bin,b] of Object.entries(att[g].by_age)){
   const row=v43('bands').querySelector('[data-key="'+bin+'"]')
   assert.equal(row.querySelector('b').textContent,pct43(b.attention))
   assert.equal(row.querySelector('small').textContent,pct43(b.share_of_positions))
  }
  v43('view-mix').click()
  assert.equal(v43('ages').hidden,false)
  for(const [i,k] of router.arms.entries()){
   const row=v43('bands').querySelector('[data-key="'+k+'"]')
   assert.equal(row.querySelector('b').textContent,pct43(router.targets[g].mean[i]))
   assert.equal(row.querySelector('small').textContent,pct43(router.fixed[i]))
  }
 }
}

const v42=k=>el('v42-'+k)
const replay42=path=>JSON.parse(fs.readFileSync('data/v42/'+path+'.json'))
const report42=replay42('results')
const pct42=v=>(100*v).toFixed(2)+'%'
assert.equal(v42('score').textContent,pct42(replay42('extra/results').summary.X.mean_ba))
assert.equal(v42('film').querySelector('track[default]').srclang,'en')
for(const training of ['filtered','no9']){
 const report42=replay42(training==='filtered'?'results':'no9/results')
 v42('training-'+training).click()
 assert.equal(v42('training-'+training).getAttribute('aria-pressed'),'true')
 for(const g of ['1','2','all']){
 v42('groups-'+g).click()
 assert.equal(v42('groups-'+g).getAttribute('aria-pressed'),'true')
 for(const k of Object.keys(report42.summary)){
  v42('models-'+k).click()
  assert.equal(v42('models-'+k).getAttribute('aria-pressed'),'true')
  const r=g==='all'?report42.summary[k]:report42.groups[g][k]
  assert.equal(v42('models-'+k).querySelector('b').textContent,pct42(g==='all'?r.mean_ba:r.ba))
  for(const i of [0,1,3]){
   const row=v42('bars').querySelector('[data-context="'+i+'"]')
   const count=r.matrix[i][i],total=r.matrix[i].reduce((x,y)=>x+y,0)
   assert.equal(row.querySelector('b').textContent,pct42(count/total))
   assert.equal(row.querySelector('small').textContent,count.toLocaleString('en-US')+' / '+total.toLocaleString('en-US'))
  }
  assert.deepEqual([...v42('sleep').querySelectorAll('strong')].map(s=>s.textContent),[r.sleep_tp,r.sleep_fp].map(n=>n.toLocaleString('en-US')))
  assert.ok(v42('count').textContent.includes(r.correct.toLocaleString('en-US')))
  assert.deepEqual([...v42("missed").querySelectorAll("bdi")].map(el=>el.textContent),[r.matrix[0][1]+r.matrix[0][2]+r.matrix[0][3],r.matrix[0][3],r.matrix[0][1],r.matrix[0][2]].map(n=>n.toLocaleString("en-US")))
 }
}
}
const example42=replay42('example')
const extension42=replay42('extension')
const percent42=a=>a.map(x=>(x*100).toFixed(1)+'%')
const output42=()=>[...v42('output').querySelectorAll('b')].map(n=>n.textContent)
for(const [k,a] of Object.entries(example42.scores)){
 v42('node-'+k).click()
 assert.deepEqual(output42(),percent42(a))
}
assert.equal(v42('maps').querySelectorAll('rect').length,16*48+12*32)
const inputs42=Object.keys(example42.weights)
for(let mask=1;mask<32;mask++){
 const enabled=inputs42.filter((_,i)=>mask&(1<<i))
 v42('reset').click()
 for(const k of inputs42)if(!enabled.includes(k))v42('mute-'+k).click()
 const powers=enabled.reduce((n,k)=>n+example42.weights[k],0)
 const pool=[0,1,2,3].map(j=>enabled.reduce((p,k)=>p*Math.pow(example42.scores[k][j],example42.weights[k]/powers),1))
 const adjust=pool.map((p,j)=>p*[1.6,1,.75,1][j])
 for(const [name,arr] of [['U',pool],['F',adjust]]){
  const z=arr.reduce((x,y)=>x+y,0)
  v42('node-'+name).click()
  assert.deepEqual(output42(),percent42(arr.map(v=>v/z)))
 }
 for(const [k,a] of Object.entries(extension42.scores)){
  assert.equal(v42('extendScores').querySelector('[data-stage="'+k+'"] b').textContent,pct42(a[0]))
 }
 if(enabled.length===1)assert.ok(v42('mute-'+enabled[0]).disabled)
}
v42('node-N').click()
v42('back').click()
assert.ok(v42('back').disabled)
v42('next').click()
assert.equal(v42('node-Q').getAttribute('aria-pressed'),'true')
const votes42=replay42('diagnostics').network_votes
assert.ok(v42('mapIntro').textContent.includes(votes42.disagree.n.toLocaleString('en-US')))
const excluded42=replay42('no9/results')
assert.ok(v42('control').textContent.includes(pct42(excluded42.summary.J.mean_ba)))
assert.ok(v42('limit').textContent.includes(pct42(excluded42.summary.L.mean_ba)))
assert.ok(v42('intro').textContent.includes(pct42(report42.summary.L.mean_ba)))
assert.ok(v42('context').textContent.includes(pct42(report42.summary.S.mean_ba)))
assert.ok(v42('context').textContent.includes(pct42(report42.summary.P.mean_ba)))
const disputed42=votes42.disagree
for(const n of [disputed42.feed,disputed42.feed_J,disputed42.feed_F,disputed42.feed_J-disputed42.feed_F]){
 assert.ok(v42('disagreement').textContent.includes(String(n)))
}
for(const training of ['no9','filtered']){
 const r=replay42((training==='filtered'?'':'no9/')+'extra/results')
 v42('later-'+training).click()
 assert.equal(v42('later-'+training).getAttribute('aria-pressed'),'true')
 for(const k of ['J','X','W','Y','D','E','L']){
  const row=v42('more').querySelector('[data-model="'+k+'"]')
  const a=r.groups['1'][k],b=r.groups['2'][k]
  assert.deepEqual([...row.querySelectorAll('td')].map(cell=>cell.textContent),[pct42(a.ba),pct42(b.ba),pct42(r.summary[k].mean_ba),b.sleep_tp.toLocaleString('en-US')])
 }
 assert.ok(v42('answer').textContent.includes(pct42(r.summary.X.mean_ba)))
}
const room8report=replay42('room8')
for(const t of ['no9','filtered']){
 v42('room-'+t).click()
 assert.equal(v42('room-'+t).getAttribute('aria-pressed'),'true')
 for(const [k,m] of Object.entries(room8report.regimes[t])){
  const row=v42('roomTable').querySelector('[data-model="'+k+'"]')
  assert.deepEqual([...row.querySelectorAll('td')].map(n=>n.textContent),[m.matrix[0][0]+' / '+m.support[0],m.sleep_tp+' / '+m.support[3],pct42(m.feeding_sleep_mean)])
  if(k==='F'||k==='X')assert.ok(v42('roomAnswer').textContent.includes(String(m.correct)))
 }
}

const v41=k=>el('v41-'+k)
const report41=JSON.parse(fs.readFileSync('data/v41/results.json'))
const pct41=v=>(100*v).toFixed(2)+'%'
assert.equal(v41('score').textContent,pct41(report41.summary.F.mean_ba))
assert.equal(v41('film').querySelector('track[default]').srclang,'en')
for(const g of ['1','2','all']){
 v41('groups-'+g).click()
 assert.equal(v41('groups-'+g).getAttribute('aria-pressed'),'true')
 for(const k of Object.keys(report41.summary)){
  v41('models-'+k).click()
  assert.equal(v41('models-'+k).getAttribute('aria-pressed'),'true')
  const r=g==='all'?report41.summary[k]:report41.groups[g][k]
  assert.equal(v41('models-'+k).querySelector('b').textContent,pct41(g==='all'?r.mean_ba:r.ba))
  for(const i of [0,1,3]){
   const row=v41('bars').querySelector('[data-context="'+i+'"]')
   const count=r.matrix[i][i],total=r.matrix[i].reduce((x,y)=>x+y,0)
   assert.equal(row.querySelector('b').textContent,pct41(count/total))
   assert.equal(row.querySelector('small').textContent,count.toLocaleString('en-US')+' / '+total.toLocaleString('en-US'))
  }
  assert.deepEqual([...v41('sleep').querySelectorAll('strong')].map(s=>s.textContent),[r.sleep_tp,r.sleep_fp].map(n=>n.toLocaleString('en-US')))
  assert.ok(v41('count').textContent.includes(r.correct.toLocaleString('en-US')))
  assert.deepEqual([...v41("missed").querySelectorAll("bdi")].map(el=>el.textContent),[r.matrix[0][1]+r.matrix[0][2]+r.matrix[0][3],r.matrix[0][3],r.matrix[0][1],r.matrix[0][2]].map(n=>n.toLocaleString("en-US")))
 }
}
const diag41=JSON.parse(fs.readFileSync('data/v41/diagnostics.json'))
for(const k of ['minus_both','channel_rule','reversed_M']){
 assert.ok(v41('limit').textContent.includes(pct41(diag41.summary[k].mean_ba)))
}
assert.ok(v41('limit').textContent.includes((100*(report41.summary.F.mean_ba-diag41.summary.minus_both.mean_ba)).toFixed(2)))
assert.ok(v41('limit').textContent.includes('p = '+diag41.colony_sign_flip.two_sided.toFixed(2)))
const omitted41=Object.values(report41.leave_one_week_out_delta_pp).map(row=>row.F)
for(const v of [Math.min(...omitted41),Math.max(...omitted41)])assert.ok(v41('limit').textContent.includes(v.toFixed(2)))
const control41=JSON.parse(fs.readFileSync('data/v41/no9/results.json'))
for(const value of [control41.summary.F.mean_ba,control41.groups['1'].F.ba,control41.groups['2'].F.ba,control41.summary.M.mean_ba]){
 assert.ok(v41('control').textContent.includes(pct41(value)))
}
assert.ok(v41('control').textContent.includes(String(control41.summary.F.matrix[0][0])))

const v40=k=>el('v40-'+k)
const report40=JSON.parse(fs.readFileSync('data/v40/results.json'))
const pct40=v=>(100*v).toFixed(2)+'%'
assert.equal(v40('score').textContent,pct40(report40.summary.C10.mean_ba))
assert.equal(v40('film').querySelector('track[default]').srclang,'en')
for(const g of ['1','2','all']){
 v40('groups-'+g).click()
 assert.equal(v40('groups-'+g).getAttribute('aria-pressed'),'true')
 for(const k of Object.keys(report40.summary)){
  v40('models-'+k).click()
  assert.equal(v40('models-'+k).getAttribute('aria-pressed'),'true')
  const r=g==='all'?report40.summary[k]:report40.groups[g][k]
  assert.equal(v40('models-'+k).querySelector('b').textContent,pct40(g==='all'?r.mean_ba:r.ba))
  for(const i of [0,1,3]){
   const row=v40('bars').querySelector('[data-context="'+i+'"]')
   const count=r.matrix[i][i],total=r.matrix[i].reduce((x,y)=>x+y,0)
   assert.equal(row.querySelector('b').textContent,pct40(count/total))
   assert.equal(row.querySelector('small').textContent,count.toLocaleString('en-US')+' / '+total.toLocaleString('en-US'))
  }
  assert.deepEqual([...v40('sleep').querySelectorAll('strong')].map(s=>s.textContent),[r.sleep_tp,r.sleep_fp].map(n=>n.toLocaleString('en-US')))
  assert.ok(v40('count').textContent.includes(r.correct.toLocaleString('en-US')))
 }
}

const v39=k=>el('v39-'+k)
assert.equal(v39('film').querySelector('track[default]').srclang,'en')
const report39=JSON.parse(fs.readFileSync('data/v39/results.json'))
const pct39=v=>(v*100).toFixed(2)+'%'
const n39=x=>x.toLocaleString('en-US')
assert.equal(v39('score').textContent,pct39(report39.summary.E.mean_ba))
for(const g of ['1','2','all']){
 v39('groups-'+g).click()
 assert.equal(v39('groups-'+g).getAttribute('aria-pressed'),'true')
 for(const key of ['D','offline','E']){
  v39('models-'+key).click()
  assert.equal(v39('models-'+key).getAttribute('aria-pressed'),'true')
  const arms=(g==='all'?['1','2']:[g]).map(j=>report39.groups[j][key])
  const observed=g==='all'?report39.summary[key]:arms[0]
  const matrix=arms[0].matrix.map((r,i)=>r.map((_,j)=>arms.reduce((s,a)=>s+a.matrix[i][j],0)))
  assert.equal(v39('models-'+key).querySelector('b').textContent,pct39(g==='all'?observed.mean_ba:observed.ba))
  const sleep=[...v39('sleep').querySelectorAll('strong')]
  assert.equal(sleep[0].textContent,n39(observed.sleep_tp))
  assert.equal(sleep[1].textContent,n39(observed.sleep_fp))
  assert.ok(v39('count').textContent.includes(n39(observed.correct)))
  assert.equal(matrix[2].reduce((a,b)=>a+b,0),0)
  for(const i of [0,1,3]){
   const total=matrix[i].reduce((a,b)=>a+b,0)
   v39('labels-'+i).click()
   const bars=v39('predicted').querySelectorAll('.v39-predrow')
   assert.equal(bars.length,4)
   assert.ok(bars[i].classList.contains('correct'))
   assert.equal(v39('labels-'+i).querySelector('bdi').textContent,n39(matrix[i][i])+' / '+n39(total))
   for(let j=0;j<4;j++){
    assert.equal(bars[j].querySelector('b').textContent,pct39(matrix[i][j]/total))
   }
  }
 }
}
const omit39=Object.values(report39.leave_one_week_out_delta_pp)
for(const v of [Math.min(...omit39),Math.max(...omit39)]){
 assert.ok(v39('omit').textContent.includes(Math.abs(v).toFixed(2)))
}

const v38=k=>el('v38-'+k)
const report38=JSON.parse(fs.readFileSync('data/v38/comparison.json'))
assert.equal(v38('score').textContent,(100*report38.summary.E.mean_ba).toFixed(2)+'%')
const replay38=JSON.parse(fs.readFileSync('data/v38/online.json'))
for(const key of ['D','E']){
 const dirs=['16','17'].map(g=>replay38[g][key])
 assert.ok(v38('controls').textContent.includes((50*(dirs[0].ba+dirs[1].ba)).toFixed(2)+'%'))
 assert.ok(v38('controls').textContent.includes((dirs[0].sleep_fp+dirs[1].sleep_fp).toLocaleString('en-US')))
}
assert.equal(v38('film').querySelector('track[default]').srclang,'en')
for(const g of ['16','17','all']){
 v38(g).click()
 for(const k of ['S','E']){
  v38(k).click()
  assert.equal(v38(k).getAttribute('aria-pressed'),'true')
  const r=g==='all'?report38.summary[k]:report38.groups[g][k]
  assert.equal(v38(k).querySelector('strong').textContent,(100*(r.mean_ba||r.ba)).toFixed(2)+'%')
  for(const [key,count] of [['fp',r.sleep_fp],['feed',r.feed_sleep||r.matrix[0][3]],['tp',r.sleep_tp]]){
   const observed=v38('bars').querySelector('[data-measure="'+key+'"] .v38-band:last-child strong')
   assert.equal(observed.textContent,count.toLocaleString('en-US'))
  }
 }
}
for(const k of ['S','E']){
 assert.ok(v38('test').textContent.includes(report38.weeks1[k].holm2.toFixed(k==='E'?6:4)))
 assert.ok(v38('test').textContent.includes(report38.weeks2[k].holm2.toFixed(4)))
}

const v37=k=>el('v37-'+k)
const report37=JSON.parse(fs.readFileSync('data/v37/results.json'))
assert.equal(v37('score').textContent,'70.71%')
const secondary37=JSON.parse(fs.readFileSync('data/v37/secondary.json'))
for(const arm of ['A','B','C','D']){
 const expected=[secondary37.cohorts['16'][arm].ba,secondary37.cohorts['17'][arm].ba,secondary37.mean_ba[arm]]
 const row=v37('table').querySelector('[data-test="'+arm+'"]')
 assert.deepEqual([...row.querySelectorAll('td')].map(t=>t.textContent),expected.map(v=>(100*v).toFixed(2)+'%'))
}
for(const size of [1,2])assert.ok(v37('evidence').textContent.includes(secondary37['weeks'+size].DB.holm_4.toFixed(4)))
assert.equal(v37('film').querySelector('track[default]').srclang,'en')
for(const g of [16,17]){
 v37(g).click()
 for(const [id,ref] of Object.entries({offline:'offline', frozen:'past', past:'past_alt', mlp:'neural', full:'v36', v33:'v33', clock:'clock'})){
  const entry=report37[g][ref]
  const key=v37('models').querySelector('[data-arm="'+id+'"]')
  assert.equal(key.querySelector('bdi').textContent,(100*entry.ba).toFixed(2)+'%')
  key.click()
  assert.equal(key.getAttribute('aria-pressed'),'true')
  assert.equal(v37('models').querySelectorAll('[aria-pressed=true]').length,1)
  assert.equal(v37('alarms').querySelector('strong').textContent,String(entry.sleep_fp))
  const cells=v37('classes').querySelectorAll('tbody tr')
  for(const [i,r] of entry.matrix.entries()){
   const count=String(r[i].toLocaleString('en-US'))+' / '+r.reduce((a,b)=>a+b,0).toLocaleString('en-US')
   assert.equal(cells[i].querySelector('td bdi').textContent,count)
  }
 }
}
// Score all v36 comparisons directly from observed/predicted context counts.
const v36Report=JSON.parse(fs.readFileSync('data/v36/results.json'))
const v36=k=>el('v36-'+k)
const ba36=value=>(100*value.ba).toFixed(2)+'%'
assert.equal(v36('score').textContent,ba36(v36Report[16].full))
assert.ok(v36('intro').textContent.includes(formatCount(v36Report[16].full.sleep_tp)))
assert.equal(v36('film').querySelector('track[default]').srclang,'en')
for(const g of [16,17]){
 v36(g).click()
 const d=v36Report[g]
 assert.equal(v36(g).getAttribute('aria-pressed'),'true')
 assert.equal(v36(33-g).getAttribute('aria-pressed'),'false')
 assert.ok(v36('cohort').textContent.includes(ba36(d.ssl)))
 assert.ok(v36('cohort').textContent.includes(ba36(d.sequence)))
 for(const k of ['full','sound','ssl','sequence','order','no_gaps','gaps','combined','timed','v33']){
  const model=v36('models').querySelector('[data-model="'+k+'"]')
  assert.equal(model.querySelector('bdi').textContent,ba36(d[k]))
  if(k==='full')continue
  model.click()
  assert.equal(model.getAttribute('aria-pressed'),'true')
  assert.equal(v36('models').querySelectorAll('[aria-pressed=true]').length,1)
  const delta=100*(d.full.ba-d[k].ba)
  assert.equal(v36('change').querySelector('bdi').textContent,(delta>0?'+':'')+delta.toFixed(2))
  for(let i=0;i<4;i++){
   const labels=v36('classes').querySelector('[data-context="'+i+'"]').querySelectorAll('td')
   for(const [j,m] of [d.full,d[k]].entries()){
    assert.equal(labels[j].firstChild.textContent,formatCount(m.matrix[i][i])+' / '+formatCount(m.matrix[i].reduce((a,b)=>a+b)))
    assert.equal(labels[j].lastChild.textContent,(100*m.recall[i]).toFixed(1)+'%')
   }
  }
  assert.ok(v36('insight').textContent.includes(formatCount(d[k].sleep_fp)))
  assert.ok(v36('insight').textContent.includes(formatCount(d.full.sleep_fp)))
  const bounds=d.full.paired_intervals[k]
  if(bounds)assert.ok(v36('ci').textContent.includes(bounds.map(n=>(n>=0?'+':'')+(n*100).toFixed(1)).join(', ')))
  const errors=[...v36('breakdown').querySelectorAll('.v36-missed bdi')].map(t=>t.textContent)
  assert.deepEqual(errors,[d.full,d[k]].flatMap(m=>m.matrix[3].slice(0,3).map(formatCount)))
 }
}
for(const k of ['order','timed','full']){
 v36(k).click()
 assert.equal(v36(k).getAttribute('aria-pressed'),'true')
 for(const g of [16,17])assert.equal(v36('ba'+g).textContent,ba36(v36Report[g][k]))
}
for(const g of [9,10]){
 assert.ok(v36('feeding').textContent.includes(ba36(v36Report[g].full)))
 assert.ok(v36('feeding').textContent.includes(ba36(v36Report[g].sound)))
}
for(const k of ['timed','shifted_timed','full'])assert.ok(v36('time').textContent.includes(ba36(v36Report[16][k])))
// Check every displayed confusion count, score and interval against the aggregate exports.
const reports=['call','caller'].map(test=>JSON.parse(fs.readFileSync('data/v34/'+test+'.json')).models)
const score=(x,d=1)=>(x*100).toFixed(d)+'%'
assert.equal(el('v34-score').textContent,score(reports[0].fusion.ba))
assert.ok(el('v34-gain').textContent.includes(((reports[0].fusion.ba-reports[0].gmm.ba)*100).toFixed(1)))
for(const [i,report] of reports.entries()){
 el(i?'v34-caller':'v34-call').click()
 const bars=[...el('v34-bars').querySelectorAll('bdi')].map(x=>x.textContent)
 assert.deepEqual(bars,['fusion',i?'combined':'same_input','gmm'].map(k=>score(report[k].ba)))
 const interval=report.fusion.comparisons.gmm.paired95.map(x=>'+'+(100*x).toFixed(1)).join(', ')
 assert.ok(el('v34-uncertainty').textContent.includes(interval))
 const models=[...el('v34-evidence').querySelectorAll('tbody tr')].map(row=>row.cells[i+1].textContent)
 assert.deepEqual(models,['gmm','hierarchy','flat','fusion'].map(k=>score(report[k].ba,2)))
 for(let j=0;j<4;j++){
  el('v34-settings').children[j].click()
  const labels=[...el('v34-matrix').querySelectorAll('.v34-counts bdi')].map(node=>Number(node.textContent.replaceAll(',','')))
  assert.deepEqual(labels,[...report.fusion.matrix[j],...report.gmm.matrix[j]])
 }
}
el('v34-call').click()
// Exercise the full permission, capture, synthesis and teardown paths without a real microphone.
const w=dom.window,delay=ms=>new Promise(resolve=>setTimeout(resolve,ms))
const until=async fn=>{
 for(let i=0;i<160&&!fn();i++)await delay(25)
 assert.ok(fn(),el('duetStatus')?.textContent||'Timed out waiting for '+fn)
}
let frames=0,stopped=0,played=0
const track={stop(){stopped++}}
const mic={async getUserMedia(){return {getTracks:()=>[track]}}}
Object.defineProperty(w.navigator,'mediaDevices',{value:mic})
w.AudioContext=class{
 constructor(){this.sampleRate=48000;this.currentTime=0}
 async resume(){}
 createMediaStreamSource(){return {connect(){},disconnect(){}}}
 createAnalyser(){return {getFloatTimeDomainData(a){
  const amp=frames++ < 8 ? .2 : 0
  for(let i=0;i<a.length;i++)a[i]=amp*Math.sin(2*Math.PI*i*1200/48000)
 }}}
 createBuffer(_,n,sr){return {duration:n/sr,copyToChannel(){}}}
 createBufferSource(){return {playbackRate:{value:1},connect(){},disconnect(){},start(){played++},stop(){}}}
}
el('whistle').click()
await until(()=>el('listenMode').textContent==='LOCAL WHISTLE'&&played===1)
assert.equal(stopped,1)
assert.match(el('inputMeta').textContent,/1200 Hz/)
const firstCaptureFrames=frames
el('whistle').click()
await until(()=>frames>firstCaptureFrames)
el('whistle').click()
assert.equal(stopped,2)
assert.match(el('duetStatus').textContent,/cancelled/)
let allow
mic.getUserMedia=()=>new Promise(resolve=>{allow=resolve})
el('whistle').click()
await until(()=>!!allow)
el('whistle').click()
allow({getTracks:()=>[track]})
await until(()=>stopped===3)
mic.getUserMedia=async()=>{throw Error('declined')}
el('whistle').click()
await until(()=>el('duetStatus').textContent.includes('Microphone unavailable'))
el('exampleTone').click()
await until(()=>played===2)
assert.equal(el('listenMode').textContent,'EXAMPLE')
// The local context classifier must stop a late stream after cancellation,
// reject a denied permission, process live PCM and release tracks on exit.
let clTrackStops=0,openCapture,worklet
const grant={getTracks:()=>[{stop(){clTrackStops++}}]}
w.URL.createObjectURL=()=>'blob:audio-module'
w.URL.revokeObjectURL=()=>{}
w.AudioContext.prototype.audioWorklet={addModule:async()=>{}}
w.AudioWorkletNode=class {
 constructor(){worklet=this;this.port={}}
 disconnect(){}
}
mic.getUserMedia=()=>new Promise(resolve=>{openCapture=resolve})
el('clMic').click()
await until(()=>!!openCapture)
el('clMic').click()
openCapture(grant)
await until(()=>clTrackStops===1)
mic.getUserMedia=async()=>grant
el('clMic').click()
await until(()=>worklet?.port.onmessage)
for(let i=0;i<7;i++)worklet.port.onmessage({data:new Float32Array(4096)})
assert.equal(el('clTitle').textContent,'Too quiet')
el('clMic').click()
assert.equal(clTrackStops,2)
assert.equal(el('clMic').getAttribute('aria-pressed'),'false')
assert.equal(worklet.port.onmessage,null)
mic.getUserMedia=async()=>{throw Error('denied')}
el('clMic').click()
await until(()=>el('clStatus').textContent.includes('Microphone unavailable'))
el('clSamples').children[1].click()
el('clPlay').click()
await until(()=>played===3)
el('clPlay').click()
assert.equal(el('clCursor').hidden,true)
assert.deepEqual(errors,[])
dom.window.close()

// Check the actual RTL markup and dynamic labels in a fresh, offline Hebrew session.
const iw=new JSDOM(html,{url:'https://example.org/?lang=he#four-way',runScripts:'dangerously',pretendToBeVisual:true,virtualConsole:v,beforeParse(win){
 win.WebAssembly=WebAssembly
 const c=new Proxy({},{get:()=>()=>c})
 win.HTMLCanvasElement.prototype.getContext=()=>c
 win.HTMLElement.prototype.scrollIntoView=()=>{}
 win.HTMLMediaElement.prototype.pause=()=>{}
}})
const doc=iw.window.document,heb=id=>doc.getElementById(id)
await until(()=>heb('turnFile').options.length===6)
assert.equal(doc.documentElement.dir,'rtl')
assert.equal(heb('clTitle').textContent,'אכילה')
assert.equal(heb('four-way').open,true)
iw.window.location.hash='#colonies'
await until(()=>heb('colonies').open)
assert.match(heb('colonies').textContent,/מושבה חדשה/)
assert.doesNotMatch(heb('colonies').textContent,/[a-z]{8}/i)
assert.match(heb('four-way').textContent,/ארבעה מצבים/)
assert.match(heb('fourScores').textContent,/שיטת המאמר/)
assert.doesNotMatch(heb('four-way').textContent,/[a-z]{9}/i)
assert.match(heb('clReveal').textContent,/מה ראו/)
heb('clSamples').children[3].click()
heb('clReveal').click()
assert.match(heb('clObservation').textContent,/מנוחה בקבוצה/)
assert.equal(doc.documentElement.lang,'he')
assert.equal(heb('language').textContent,'English')
assert.match(heb('watch').textContent,/צפו בסרט/)
assert.equal(heb('v37-film').querySelector('track[default]').srclang,'he')
assert.equal(heb('v46-film').querySelector('track[default]').srclang,'he')
assert.equal(heb('v46-cc').value,'he')
assert.match(heb('v46-cc-label').textContent,/כתוביות/)
assert.match(heb('v46-download').textContent,/כתוביות בעברית/)
assert.match(heb('v46-watch').textContent,/צפו בסרט/)
for(const id of ['title','intro','method','errors','detail','warning','scoring'])assert.match(heb('v46-'+id).textContent,/[א-ת]/)
heb('v46-groups-g2').click()
assert.equal(heb('v46-acc').textContent,'93.27%')
heb('v46-reset').click()
assert.equal(heb('v46-acc').textContent,'83.98%')
heb('v46-example').click()
assert.equal(heb('v46-acc').textContent,'93.27%')
assert.equal(heb('v43-film').querySelector('track[default]').srclang,'he')
assert.equal(heb('v43-score').textContent,pct43(read43('filtered','results').summary.P.mean_ba))
for(const id of ['title','intro','win','finding','protocol','summary','paired','separate','history','detail','caution'])assert.match(heb('v43-'+id).textContent,/[א-ת]/)
assert.match(heb('v43-intuition').textContent,/317/)
assert.match(heb('v43-watch').textContent,/צפו בסרט/)

assert.equal(heb('v42-film').querySelector('track[default]').srclang,'he')
assert.match(heb('v42-title').textContent,/[א-ת]/)
assert.equal(heb('v42-score').textContent,pct42(replay42('extra/results').summary.X.mean_ba))
assert.equal(heb('v41-film').querySelector('track[default]').srclang,'he')
assert.match(heb('v41-title').textContent,/[א-ת]/)
assert.equal(heb('v41-score').textContent,pct41(report41.summary.F.mean_ba))
assert.equal(heb('v40-film').querySelector('track[default]').srclang,'he')
assert.match(heb('v40-title').textContent,/צליל/)
assert.equal(heb('v40-score').textContent,pct40(report40.summary.C10.mean_ba))
assert.equal(heb('v39-film').querySelector('track[default]').srclang,'he')
assert.match(heb('v39-intro').textContent,/שעת/)
assert.match(heb('v39-title').textContent,/מושבות/)
assert.match(heb('v39-where').textContent,/שלושה/)
assert.equal(heb('v39-score').textContent,pct39(report39.summary.E.mean_ba))

assert.equal(heb('v38-film').querySelector('track[default]').srclang,'he')
assert.match(heb('v38-title').textContent,/אכילה/)
assert.match(heb('v38-intro').textContent,/780/)
assert.match(heb('v38-controls').textContent,/54[.]97%/)
assert.match(heb('v38-test').textContent,/0.000019/)
assert.match(heb('v37-title').textContent,/המושבה/)
assert.match(heb('v37-intro').textContent,/3,101/)
heb('v37-17').click()
assert.match(heb('v37-classes').textContent,/4,982/)
assert.match(heb('v37-archive').textContent,/בשני הכיוונים/)
assert.match(heb('v37-evidence').textContent,/0.0075/)
assert.match(heb('v37-table').textContent,/46.37%/)
assert.match(heb('v37-week').textContent,/57.94%/)
assert.match(heb('v36-watch').textContent,/צפו בסרט/)
assert.match(heb('v36-title').textContent,/בלי שעון/)
assert.match(heb('v36-selection').textContent,/61\.86%/)
assert.match(heb('v36-alternative').textContent,/3,110/)
assert.equal(heb('v36-film').querySelector('track[default]').srclang,'he')
heb('v36-17').click()
heb('v36-models').querySelector('[data-model="timed"]').click()
assert.match(heb('v36-cohort').textContent,/7,369/)
assert.match(heb('v36-insight').textContent,/199/)
heb('v36-timed').click()
assert.equal(heb('v36-ba17').textContent,ba36(v36Report[17].timed))
for(const id of ['sequence','learning'])assert.doesNotMatch(heb(id).textContent,/[a-z]{8}/i)
assert.match(heb('v35-watch').textContent,/צפו בסרט/)
assert.match(heb('v35-title').textContent,/מושבה חדשה/)
assert.equal(heb('v35-film').querySelector('track[default]').srclang,'he')
heb('v35-17').click()
heb('v35-base').value='clock'
heb('v35-base').dispatchEvent(new iw.window.Event('change'))
assert.match(heb('v35-cohort').textContent,/7,369/)
assert.match(heb('v35-head').textContent,/שעה בלבד/)
for(const id of ['transfer','approach'])assert.doesNotMatch(heb(id).textContent,/[a-z]{8}/i)
assert.match(heb('v34-watch').textContent,/צפו בסרט/)
assert.equal(heb('v34-film').querySelector('track[default]').srclang,'he')
assert.match(heb('v34-title').textContent,/ארבעה מצבים/)
heb('v34-caller').click()
assert.match(heb('v34-test').textContent,/עטלפה/)
assert.match(heb('v34-matrix').textContent,/888 \/ 1,324/)
for(const id of ['results','method','group16'])assert.doesNotMatch(heb(id).textContent,/[a-z]{8}/i)
assert.match(heb('generatorTest').textContent,/מעברים/)
heb('turnRight').click()
assert.match(heb('range').textContent,/שלחו/)
assert.deepEqual(errors,[])
iw.window.close()
console.log('Mock microphone, permission cancellation, fallback and Hebrew layout passed.')
