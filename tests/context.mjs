import assert from 'node:assert/strict'
import fs from 'node:fs'
import features from '../dist/features.js'
const model=JSON.parse(fs.readFileSync('dist/colony.json'))
const pcm=fs.readFileSync('dist/colony.pcm')
const [train,val,test]=model.splits
assert.equal(new Set(model.splits.flatMap(s=>s.days)).size,train.days.length+val.days.length+test.days.length)
assert.ok(model.heads[model.winner].validation===Math.max(...model.heads.map(h=>h.validation)))
const audit=fs.readFileSync('data/context-test.csv','utf8').trim().split('\n').slice(1).map(r=>r.split(','))
assert.equal(audit.length,test.n)
assert.equal(new Set(audit.map(r=>r[0])).size,audit.length)
for(const row of audit)assert.ok(test.days.includes(row[1]))
for(const [i,h] of model.heads.entries()){
  const m=[[0,0],[0,0]]
  audit.forEach(r=>m[+(r[3]==='12')][+ (+r[i+4]>.5)]++)
  assert.deepEqual(h.matrix,m)
  assert.ok(Math.abs(h.test-(m[0][0]+m[1][1])/test.n)<1e-6)
}
function infer(r){
  const x=Float32Array.from(new Int16Array(pcm.buffer,pcm.byteOffset+r.offset*2,r.length),v=>v/32768)
  return features.score(features.analyze(x),model)
}
for(const [i,r] of model.references.entries()){
  assert.ok(train.days.includes(r.day))
  assert.equal(infer(r).nearest.i,i)
}
for(const r of model.examples){
  assert.ok(test.days.includes(r.day))
  const x=infer(r)
  x.results.forEach((a,j)=>assert.ok(Math.abs(a.p-r.expected[j])<.0002,[r.file,a.p,r.expected[j]].join(' ')))
  console.log(r.file,r.label,x.p,x.outlier)
}
assert.equal(features.score(features.analyze(new Float32Array(32000)),model),null)
assert.throws(()=>features.analyze(new Float32Array(3600)),/short/)
console.log('Date splits, held-out scores, reference search and browser parity passed.')
