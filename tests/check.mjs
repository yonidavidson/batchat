import fs from 'node:fs'
import assert from 'node:assert/strict'
const {instance:{exports:m}}=await WebAssembly.instantiate(fs.readFileSync('dist/batchat.wasm'))
const timings=[]
for(let i=0;i<52;i++){
 const start=performance.now()
 const n=m.generate(16,9,.4,178)
 timings.push(performance.now()-start)
 assert.equal(n,314880)
 const audio=new Float32Array(m.memory.buffer,m.samples(),n)
 assert.ok(audio.every(x=>Math.abs(x)<.4))
 assert.ok(audio.slice(35000,170880).every(x=>x===0))
 assert.ok(audio.slice(170880).some(x=>Math.abs(x)>.1))
}
console.log('WASM median synthesis ms',timings.slice(2).sort((a,b)=>a-b)[25])
