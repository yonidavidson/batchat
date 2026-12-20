import fs from 'node:fs'
const {instance:{exports:m}}=await WebAssembly.instantiate(fs.readFileSync('../dist/batchat.wasm'))
for(const [i,a,b,w] of [[7,16,9,.4],[8,17,18,.48]]){
 const n=m.generate(a,b,w,178)
 fs.writeFileSync('ex'+i+'.f32',new Uint8Array(m.memory.buffer,m.samples(),n*4))
}
