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
assert.deepEqual(errors,[])
dom.window.close()
