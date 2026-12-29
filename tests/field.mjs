import assert from 'node:assert/strict'
import fs from 'node:fs'
import vm from 'node:vm'
const read=p=>fs.readFileSync(p,'utf8')
const {roost,egypt,detection,timing}=JSON.parse(read('dist/experiments.json'))
const calls=JSON.parse(read('dist/calls.json'))
assert.equal(roost.rows.length,446)
assert.equal(roost.rows.filter(r=>!r[5]).length,191)
assert.deepEqual(roost.rows.filter(r=>r[1]===17&&r[2]===40&&r[4]===25).map(r=>r[5]).sort((a,b)=>a-b),[0,474])
assert.equal(roost.history[0],334)
assert.equal(egypt.test,31971)
for(const a of egypt.cond)for(const p of a)assert.ok(Math.abs(p.reduce((s,n)=>s+n,0)-1)<1e-7)
assert.deepEqual(detection.matrix,[[164,9],[3,170]])
assert.ok(timing[2]<timing[1])
const core=read('dist/lab.js').split('// Interface')[0]
const more=read('dist/research.js').split('// Strict, digest-checked')[1].split('async function readRecordings')[1].split('function ears()')[0]
const {readRecordings,pairAudio,analyze}=vm.runInNewContext(core+'\nasync function readRecordings'+more+';({readRecordings,pairAudio,analyze})',{Blob,Response,DecompressionStream,crypto,calls})
const load=async()=>{if(process.env.LOCAL_INPUTS)return new Uint8Array(fs.readFileSync('raw/resp.rds')).buffer
 const url=read('tools/archive/lab.html').match(/id="rdsLink" href="([^"]+)/)[1]
 const r=await fetch(url);assert.equal(r.status,200);return r.arrayBuffer()}
const buf=await load(),rec=await readRecordings(buf)
assert.equal(rec.length,19)
let hits=0
for(let i=0;i<rec.length;i++){
 const [a,b]=pairAudio(rec,i)
 assert.equal(a.length,b.length)
 const rms=x=>Math.sqrt(x.reduce((s,v)=>s+v*v,0)/x.length)
 assert.ok(rms(a)>.00001&&Math.abs(rms(a)-rms(b))<1e-6)
 assert.ok(a.some((v,j)=>Math.abs(v-b[j])>.001))
 assert.ok([...a,...b].every(x=>Number.isFinite(x)&&Math.abs(x)<=.50001))
 const {classes}=analyze(rec[i],400000,detection)
 hits+=classes.filter(Boolean).length
}
assert.ok(hits>0)
assert.ok(analyze(new Float32Array(8000),400000,detection).classes.every(v=>!v))
new Uint8Array(buf)[6]^=1
await assert.rejects(readRecordings(buf))
console.log('19 matched pairs verified, wrong archive rejected, aggregate predictions checked')
