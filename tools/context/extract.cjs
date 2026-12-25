const fs=require('node:fs')
const features=require('../../dist/features.js')
const root='raw/colony/'
const items=JSON.parse(fs.readFileSync(root+'items.json'))
fs.mkdirSync('raw/spectra',{recursive:true})
for(const row of items){
  const id=row.file
  const raw=fs.readFileSync(root+id+'.pcm')
  const samples=Float32Array.from(new Int16Array(raw.buffer,raw.byteOffset,raw.length/2),x=>x/32768)
  const x=features.analyze(samples)
  const frames=x.frames.map((f,i)=>[...f,+x.active[i]])
  fs.writeFileSync('raw/spectra/'+id+'.bin',Buffer.from(Float32Array.from(frames.flat()).buffer))
  row.start32=x.start
  row.length=x.samples.length
  row.peak=x.peak
}
fs.writeFileSync('raw/spectra/items.json',JSON.stringify(items))
