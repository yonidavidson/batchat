//! Time-expanded model of a bat contact call. Units are biological ms and kHz.
use std::f64::consts::TAU;
pub const SAMPLE_RATE: usize = 48000;
pub const SLOW: usize = 20;
const PER_MS: f64 = (SAMPLE_RATE * SLOW / 1000) as f64;
pub const MAX_LEN: usize = 8 * SAMPLE_RATE;
type Pulse = [f64; 34];

fn calls() -> Vec<Vec<Pulse>> {
    let mut out: Vec<Vec<Pulse>> = Vec::new();
    for row in include_str!("../data/contours.csv").lines() {
        let mut fields = row.split(',');
        let index: usize = fields.next().unwrap().parse().unwrap();
        if index == out.len() { out.push(Vec::new()); }
        out[index].push(std::array::from_fn(|_| fields.next().unwrap().parse().unwrap()));
    }
    out
}
fn mix(x: f64, y: f64, a: f64) -> f64 { x + a * (y - x) }
fn curve(v: &[f64], a: f64) -> f64 {
    let pos = a * (v.len()-1) as f64;
    let j = pos as usize;
    mix(v[j], v[(j+1).min(v.len()-1)], pos.fract())
}
fn at(p: &[Pulse], a: f64) -> Pulse {
    let pos = a * (p.len()-1) as f64;
    let j = pos as usize;
    let b = (j+1).min(p.len()-1);
    std::array::from_fn(|i| mix(p[j][i], p[b][i], pos.fract()))
}
fn emit(x: &mut [f32], start: f64, duration: f64, pitch: &[f64], amp: &[f64], level: f64) {
    let j = (start*PER_MS).round() as usize;
    let len = (duration*PER_MS).round() as usize;
    let mut phase = 0.0;
    for (i,s) in x[j..j+len].iter_mut().enumerate() {
        let u = i as f64/(len-1) as f64;
        let fade = 0.5 - 0.5*(TAU*0.5*(10.*u.min(1.-u)).min(1.)).cos();
        phase = (phase + TAU*curve(pitch,u)/PER_MS)%TAU;
        *s += (level*phase.sin()*fade*curve(amp,u)) as f32;
    }
}
pub fn exchange(a: usize,b: usize,weight: f64,delay: f64) -> Option<Vec<f32>> {
    if !(0.0..=1.0).contains(&weight) || !(90.0..=240.0).contains(&delay) { return None; }
    let source = calls();
    let (first,second) = (source.get(a)?,source.get(b)?);
    let count = mix(first.len() as f64,second.len() as f64,weight).round() as usize;
    let mut x = vec![0.;((delay+150.)*PER_MS).ceil() as usize];
    emit(&mut x,0.,35.82,&[39.12,32.4,25.84,21.9,16.53],&[0.01,0.65,1.,0.63,0.01],0.34);
    for i in 0..count {
        let u = i as f64/(count-1).max(1) as f64;
        let (p,q) = (at(first,u),at(second,u));
        let r: Pulse = std::array::from_fn(|k| mix(p[k],q[k],weight));
        emit(&mut x,delay+r[0],r[1],&r[2..18],&r[18..],0.28);
    }
    Some(x)
}
/// Peak and total fractional energy over the 38..85 kHz bins in a 1 ms window.
pub fn features(x: &[f64], rate: f64) -> Option<(f64,f64,usize)> {
    if !(180000.0..=600000.0).contains(&rate) || x.len() != (rate/1000.).round() as usize {return None}
    let n=x.len() as f64;
    let mean=x.iter().sum::<f64>()/n;
    let w:Vec<_>=x.iter().enumerate().map(|(i,v)|(v-mean)*(0.5-0.5*(TAU*i as f64/(n-1.)).cos())).collect();
    let total=w.iter().map(|x|x*x).sum::<f64>();
    let (mut band,mut peak,mut freq)=(0.,0.,0);
    for k in 38..=85 {
        let c=2.*(TAU*k as f64*1000./rate).cos();
        let (mut z,mut y)=(0.,0.);
        for v in &w { (z,y)=(v+c*z-y,z); }
        let p=(2.*(z*z+y*y-c*z*y)/(n*total+1e-20)).max(0.);
        band+=p;
        if p>peak { peak=p;freq=k; }
    }
    Some((band,peak,freq))
}
// One synchronous browser instance. Caller copies before the next invocation.
thread_local! {static PCM: std::cell::RefCell<Vec<f32>> = std::cell::RefCell::new(vec![0.;MAX_LEN]);}
#[no_mangle]
pub extern "C" fn samples() -> *mut f32 { PCM.with(|x|x.borrow_mut().as_mut_ptr()) }
#[no_mangle]
pub extern "C" fn generate(a:usize,b:usize,w:f64,delay:f64)->usize {
    let Some(x)=exchange(a,b,w,delay) else{return 0};
    PCM.with(|p|p.borrow_mut()[..x.len()].copy_from_slice(&x));
    x.len()
}
#[cfg(test)]
mod tests {
    use super::*;
    #[test] fn corpus(){let c=calls();assert_eq!(c.len(),19);assert_eq!(c.iter().map(Vec::len).sum::<usize>(),198);}
    #[test] fn invalid(){assert!(exchange(19,1,0.5,178.).is_none());assert!(exchange(1,2,f64::NAN,178.).is_none());}
    #[test] fn timing(){
        for (a,b) in [(16,9),(17,18),(12,13),(13,14),(7,15)] {
            for delay in [90.,178.,240.] { for w in [0.,0.4,1.] {
                let pcm=exchange(a,b,w,delay).unwrap();
                assert!(pcm.len()<=MAX_LEN && pcm.iter().all(|s|s.abs()<0.6));
                assert!(pcm[35000..(delay*PER_MS) as usize].iter().all(|s|*s==0.));
            }}
        }
    }
    #[test] fn tone(){
        let x:Vec<_>=(0..400).map(|i|(TAU*0.15*i as f64).sin()).collect();
        let (band,_,peak)=features(&x,400000.).unwrap();
        assert!(band>0.99);assert_eq!(peak,60);
    }
}
