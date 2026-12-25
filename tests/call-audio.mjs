import assert from 'node:assert/strict'
import audio from '../dist/call-audio.js'
const rate=250000
const tone=hz=>Float32Array.from({length:rate/2},(_,i)=>.5*Math.sin(2*Math.PI*i*hz/rate))
const rms=x=>Math.sqrt(x.reduce((s,v)=>s+v*v,0)/x.length)
assert.ok(rms(audio.convert(tone(4000),rate))>.34)
assert.ok(rms(audio.convert(tone(50000),rate))<.005)
const model=await import('node:fs').then(fs=>JSON.parse(fs.readFileSync('dist/colony.json')))
const {length,offset}=model.examples[0]
const pcm=(await import('node:fs')).readFileSync('dist/colony.pcm').subarray(offset*2,(offset+length)*2)
const file=Buffer.alloc(44+length*2)
file.write('RIFF');file.writeUInt32LE(file.length-8,4);file.write('WAVEfmt ',8);file.writeUInt32LE(16,16)
file.writeUInt16LE(1,20);file.writeUInt16LE(1,22);file.writeUInt32LE(32000,24)
file.writeUInt32LE(64000,28);file.writeUInt16LE(2,32);file.writeUInt16LE(16,34)
file.write('data',36);file.writeUInt32LE(pcm.length,40);pcm.copy(file,44)
const data=audio.parse(file.buffer)
assert.equal(data.length,length)
for(let i=0;i<length;i++)assert.equal(data[i],pcm.readInt16LE(i*2)/32768)
file.writeUInt16LE(8,34)
assert.throws(()=>audio.parse(file.buffer),/format/)
assert.throws(()=>audio.parse(new ArrayBuffer(42)),/format/)
console.log('PCM import, rate conversion and ultrasound rejection passed.')
