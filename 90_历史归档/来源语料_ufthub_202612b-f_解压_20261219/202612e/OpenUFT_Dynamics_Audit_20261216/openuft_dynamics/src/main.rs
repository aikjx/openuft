use std::{fs, f64::consts::PI};
fn profile(q:f64, path:&str) -> (f64,f64,f64) {
    let raw=fs::read_to_string(path).expect("profile CSV");
    let f:Vec<(f64,f64)>=raw.lines().skip(1).map(|l| {
        let mut a=l.split(',').map(|x|x.parse::<f64>().unwrap());
        (a.next().unwrap(),a.next().unwrap())
    }).collect();
    let h=f[1].0-f[0].0; let n=f.len(); let (mut i,mut k,mut u)=(0.,0.,0.);
    for j in 0..n { let a=j as f64*h; let b=a+h; let v=f[j].1; let w=4.*PI/3.*(b.powi(3)-a.powi(3));
        i+=w*v*v; u+=w*(v.powi(2)-v.powi(4)+v.powi(6));
        if j+1<n { k+=4.*PI*b*b/h*(f[j+1].1-v).powi(2); }
        else {k+=4.*PI*b*b/(h/2.)*v*v;}
    }
    let t=q*q/(4.*i); let e=t+k+u;
    (e/q,q/(2.*i),(k+3.*u-3.*t)/e)
}
fn main(){for q in [1000.,10000.] {let path=format!("profile_Q{}.csv",q);let (e,w,v)=profile(q,&path);println!("Q={q} E/Q={e:.12} omega={w:.12} virial={v:.6e}");}}
#[cfg(test)] mod tests {use super::*;
#[test] fn bound(){for (q,expected) in [(1000.,0.9441197351597991),(10000.,0.8999225428812256)] {let (e,w,v)=profile(q,&format!("profile_Q{}.csv",q));assert!((e-expected).abs()<1e-9);assert!(e>0.75_f64.sqrt() && e<1.);assert!(w>0.75_f64.sqrt() && w<1.);assert!(v.abs()<1e-5);}}
}
