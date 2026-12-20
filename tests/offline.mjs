// Test offline integration with a DOM fixture. No external network requests.
import {JSDOM, VirtualConsole} from 'jsdom'
import assert from 'node:assert/strict'
import fs from 'node:fs'
const html=fs.readFileSync('release/BatChat.html','utf8')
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
assert.equal(el('jumpMenu').options.length,11)
assert.equal(el('profileBat').options.length,74)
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
assert.equal(d.querySelectorAll('track').length,2)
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
 createBufferSource(){return {connect(){},disconnect(){},start(){played++},stop(){}}}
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
assert.deepEqual(errors,[])
dom.window.close()

// Check the actual RTL markup and dynamic labels in a fresh, offline Hebrew session.
const iw=new JSDOM(html,{url:'https://example.org/?lang=he',runScripts:'dangerously',pretendToBeVisual:true,virtualConsole:v,beforeParse(win){
 win.WebAssembly=WebAssembly
 const c=new Proxy({},{get:()=>()=>c})
 win.HTMLCanvasElement.prototype.getContext=()=>c
 win.HTMLElement.prototype.scrollIntoView=()=>{}
 win.HTMLMediaElement.prototype.pause=()=>{}
}})
const doc=iw.window.document,heb=id=>doc.getElementById(id)
await until(()=>heb('turnFile').options.length===6)
assert.equal(doc.documentElement.dir,'rtl')
assert.equal(doc.documentElement.lang,'he')
assert.equal(heb('language').textContent,'English')
assert.match(heb('watch').textContent,/צפו בסרט/)
assert.match(heb('generatorTest').textContent,/מעברים/)
heb('turnRight').click()
assert.match(heb('range').textContent,/שלחו/)
assert.deepEqual(errors,[])
iw.window.close()
console.log('Mock microphone, permission cancellation, fallback and Hebrew layout passed.')
