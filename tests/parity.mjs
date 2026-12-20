import assert from 'node:assert/strict'
import fs from 'node:fs'
import vm from 'node:vm'
const {instance:{exports:m}}=await WebAssembly.instantiate(fs.readFileSync('dist/batchat.wasm'))
const core=fs.readFileSync('dist/lab.js','utf8').split('// Interface')[0]
const {synth,buildReply,features}=vm.runInNewContext(core+';({synth,buildReply,features})')
const calls=JSON.parse(fs.readFileSync('dist/calls.json'))
for(const [a,b,w,d] of [[16,9,.4,178],[17,18,.48,178],[13,14,.58,173],[13,14,0,90],[16,9,1,240]]){
 const model=buildReply(calls,a,b,w,d)
 const js=synth(model)
 const n=m.generate(a,b,w,d)
 const wasm=new Float32Array(m.memory.buffer,m.samples(),n)
 assert.equal(n,js.length)
 let delta=0
 for(let i=0;i<n;i++)delta=Math.max(delta,Math.abs(js[i]-wasm[i]))
 assert.ok(delta<.0001,'PCM error '+delta)
}
const [band,p,peak]=features(Float32Array.from({length:400},(_,i)=>Math.sin(i*.15*Math.PI*2)),400000)
assert.ok(band>.99&&p>.5&&peak===60)
