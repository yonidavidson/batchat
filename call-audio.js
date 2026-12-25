// Convert full-speed PCM (including the 250 kHz source format) to 32 kHz.
// Windowed-sinc low pass prevents ultrasonic energy folding into the voice band.
'use strict'
const CallAudio=(()=>{
 function convert(data,rate){
   if(rate===32000)return data
   const factor=rate/32000, radius=Math.ceil(factor*10)
   const kernels=new Map(), out=new Float32Array(Math.round(data.length/factor))
   for(let i=0;i<out.length;i++){
     const t=i*factor,base=Math.floor(t),phase=Math.round((t-base)*512)
     let kernel=kernels.get(phase)
     if(!kernel){
       kernel=new Float64Array(2*radius+1)
       let sum=0
       for(let k=-radius;k<=radius;k++){
         const d=k-phase/512,a=Math.PI*d/factor
         sum+=kernel[k+radius]=(a?Math.sin(a)/a:1)*(.5+.5*Math.cos(Math.PI*d/radius))
       }
       for(let k=0;k<kernel.length;k++)kernel[k]/=sum
       kernels.set(phase,kernel)
     }
     let y=0
     for(let j=Math.max(0,radius-base);j<Math.min(kernel.length,data.length-base+radius);j++)
       y+=data[base+j-radius]*kernel[j]
     out[i]=y
   }
   return out
 }
 function parse(bytes){
   const d=new DataView(bytes)
   const id=i=>String.fromCharCode(...new Uint8Array(bytes,i,4))
   if(bytes.byteLength<44||id(0)!=='RIFF'||id(8)!=='WAVE')throw Error('format')
   let rate,channels,offset,size
   for(let i=12;i+8<=d.byteLength;){
     const tag=id(i),n=d.getUint32(i+4,true)
     i+=8
     if(i+n>d.byteLength)throw Error('format')
     if(tag==='fmt '){
       if(n<16||d.getUint16(i,true)!==1||d.getUint16(i+14,true)!==16)throw Error('format')
       channels=d.getUint16(i+2,true);rate=d.getUint32(i+4,true)
     }
     if(tag==='data'){offset=i;size=n}
     i+=n+n%2
   }
   if(!offset||![1,2].includes(channels)||!(rate>=32000&&rate<=384000))throw Error('format')
   const length=Math.floor(size/(channels*2))
   if(length<rate*.2||length>rate*12)throw Error('duration')
   return convert(Float32Array.from({length},(_,i)=>d.getInt16(offset+i*channels*2,true)/32768),rate)
 }
 return {convert,parse}
})()
if(typeof module!=='undefined')module.exports=CallAudio
