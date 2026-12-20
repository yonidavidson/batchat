import {readFileSync} from 'node:fs'
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
import L from '../dist/acoustics.js'
const read=f=>readFileSync('dist/'+f)
const json=f=>JSON.parse(read(f+'.json'))
const calls=json('calls'),fit=L.fit(calls)
assert.equal(fit.n,179)
for(let seed=0;seed<140;seed++){
 const count=5+seed%14
 const p=fit.generate(seed,count,seed%9-4)
 assert.deepEqual(p,fit.generate(seed,count,seed%9-4))
 assert.equal(p.length,count)
 assert.ok(p.flat().every(Number.isFinite))
 assert.ok(p.at(-1)[0]+p.at(-1)[1]<=142.00001)
 assert.ok(p.every((a,i)=>!i||a[0]>=p[i-1][0]+p[i-1][1]))
 for(const [k,n] of [['pitch',4],['level',-6],['timing',30]]){
   const alt=L.vary(p,k,n)
   assert.ok(alt.every((a,i)=>a.every((v,j)=>j===0&&k==='timing'?v===p[i][j]*1.3:j>1&&j<18&&k==='pitch'?v===p[i][j]+4:j>=18&&k==='level'?Math.abs(v-p[i][j]*10**(-6/20))<1e-9:v===p[i][j])))
 }
}
for(const rate of [44100,48000])for(const f of [540,1230,2100,3000]){
 const wave=Float32Array.from({length:2048},(_,i)=>.12*Math.sin(2*Math.PI*i*f/rate))
 assert.ok(Math.abs(L.tone(wave,rate)-f)<6)
}
assert.equal(L.tone(new Float32Array(2048),48000),0)
const b=L.benchmark(calls),h=L.history(json('experiments').roost.rows)
assert.equal(b.n,179)
assert.ok(b.loss>b.copy)
assert.equal(h.repeat,117);assert.equal(h.changed,50)
assert.deepEqual(h.scores.map(a=>a[0]),[334,154,180])
assert.equal(h.cal.reduce((s,a)=>s+a[0],0),334)
const data=json('pairs'),pcm=read('turns.bin')
assert.equal(createHash('sha256').update(pcm).digest('hex'),data.digest)
assert.equal(Object.keys(data.index).length,6)
assert.equal(data.events.length,22)
assert.equal(new Set(data.events.map(r=>r[0])).size,18)
for(const [id,[off,n]] of Object.entries(data.index)){
 const r=data.events.find(e=>e[0]==id)
 assert.ok(r[5]===1&&r[6]+1===r[7]&&r[8]<=n&&off+n<=pcm.length/2)
 for(const [a,b] of [[0,r[6]],[r[6],r[8]]]){
  let peak=0
  for(let i=a;i<b;i++)peak=Math.max(peak,Math.abs(pcm.readInt16LE((off+i)*2)))
  assert.ok(peak>100)
 }
}
let timing
for(const lang of ['film.vtt','film-he.vtt']){
 const v=read(lang).toString()
 assert.equal(v.match(/-->/g).length,31)
 const times=v.split(/\r?\n/).filter(x=>x.includes('-->'))
 if(timing)assert.deepEqual(times,timing)
 timing=times
 const start=times.at(-1).split(' ')[0].split(':').map(Number)
 assert.ok(Math.abs(3600*start[0]+60*start[1]+start[2]-json('scenes')['25'])<.01)
}
assert.ok(json('scenes')['24']>170)
console.log('179 transitions, 140 seeds, synthetic whistle detection, role switches, PCM, 31 cues per language verified.')
