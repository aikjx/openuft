"""Topology-guarded P1 vertex energy experiment (not a continuum solver)."""
from pathlib import Path
from itertools import permutations
import numpy as np
import torch

torch.set_num_threads(2)
torch.set_default_dtype(torch.float64)
HERE=Path(__file__).resolve().parent
PROFILE=np.loadtxt(HERE/'profile_mu_1.csv',delimiter=',',skiprows=1)
PERMS=list(permutations(range(3)))
PARITY=np.array([(-1)**sum(p[i]>p[j] for i in range(3) for j in range(i+1,3)) for p in PERMS])

def mesh(N):
    ind=np.arange(N**3).reshape(N,N,N)
    tets=[]
    for p in PERMS:
        o=np.zeros(3,dtype=int); cols=[]
        for j in range(4):
            cols.append(ind[tuple(slice(x,x+N-1) for x in o)].ravel())
            if j<3:o[p[j]]+=1
        tets.append(np.stack(cols,1))
    return np.concatenate(tets),np.repeat(PARITY,(N-1)**3)

def initial(N,L):
    xyz=np.stack(np.meshgrid(*[np.linspace(-L,L,N)]*3,indexing='ij'),-1)
    r=np.linalg.norm(xyz,axis=-1)
    f=np.interp(r,np.r_[0,PROFILE[:,0]],np.r_[np.pi,PROFILE[:,1]])
    t=np.clip((r-3)/.8,0,1); f*=1-3*t*t+2*t*t*t
    z=np.concatenate((xyz*np.divide(np.sin(f),r,out=np.zeros_like(r),where=r>0)[...,None],np.cos(f)[...,None]),-1)
    return z.reshape(-1,4),r.reshape(-1)>=3.8

def edge_min(z,t):
    v=z[t];return min(float(np.min(np.sum(v[:,i]*v[:,j],axis=1))) for i in range(4) for j in range(i))

def degree(z,t,par,targets):
    # Floating point diagnostic of regular preimages; not interval-certified.
    V=z[t].transpose(0,2,1); det=np.linalg.det(V); ok=np.abs(det)>1e-11
    M=V[ok]; d=det[ok]; p=par[ok]; ans=[]
    for target in targets:
        coeff=np.linalg.solve(M,np.broadcast_to(target,(len(M),4))[...,None])[...,0]
        inside=np.all(coeff>1e-9,axis=1)
        ambiguous=np.all(coeff>=-1e-9,axis=1)&np.any(np.abs(coeff)<=1e-9,axis=1)
        assert not ambiguous.any(), 'target near face'
        ans.append(int(np.sum(np.sign(d[inside])*p[inside])))
    return ans

def energy(z,t,h):
    x,y,u,v=z.unbind(-1)
    n=torch.stack((2*(x*u+y*v),2*(y*u-x*v),u*u+v*v-x*x-y*y),-1)
    vv=n[t]; g=(vv[:,1:]-vv[:,:-1])/h
    E2=.5*(g*g).sum((1,2))
    E4=.5*sum(torch.linalg.cross(g[:,i],g[:,j],dim=-1).square().sum(1) for i,j in [(0,1),(0,2),(1,2)])
    pot=1-vv[:,:,2].mean(1)
    return (E2+E4+pot).sum()*h**3/6

def run(N,steps):
    L=4.; h=2*L/(N-1); t,par=mesh(N); z,fixed=initial(N,L)
    rng=np.random.default_rng(104); targets=rng.normal(size=(5,4));targets/=np.linalg.norm(targets,axis=1)[:,None]
    q0=degree(z,t,par,targets); margin=edge_min(z,t); assert abs(q0[0])==1 and len(set(q0))==1 and margin>.15,(q0,margin)
    tt=torch.from_numpy(t); mask=torch.from_numpy(fixed); Z=torch.tensor(z); start=float(energy(Z,tt,h)); hist=[start]; minmargin=margin; maxmove=0.; mincross=1.; rejected=0
    for it in range(steps):
        X=Z.detach().requires_grad_(True); E=energy(X,tt,h); E.backward(); g=X.grad
        g=g-(g*X).sum(1,keepdim=True)*X; g[mask]=0
        norm=float(torch.linalg.vector_norm(g,dim=1).max()); step=min(.3,.07/max(norm,1e-30)); old=Z.numpy(); old_margin=edge_min(old,t)
        for trial in range(18):
            with torch.no_grad():
                Y=Z-step*g; Y/=torch.linalg.vector_norm(Y,dim=1,keepdim=True); Y[mask]=Z[mask]
                new=Y.numpy(); movement=float(np.linalg.norm(new-old,axis=1).max()); m=edge_min(new,t)
                cross_bound=old_margin-movement
                val=float(energy(Y,tt,h))
                if m>.15 and cross_bound>.05 and val<hist[-1]:
                    Z=Y;hist.append(val);minmargin=min(minmargin,m);maxmove=max(maxmove,movement);mincross=min(mincross,cross_bound);break
                rejected+=1;step*=.5
        else: break
    q1=degree(Z.numpy(),t,par,targets)
    assert q1==q0 and hist[-1]<hist[0] and mincross>0
    X=Z.detach().requires_grad_(True);E=energy(X,tt,h); E.backward();g=X.grad-(X.grad*X).sum(1,keepdim=True)*X;g[mask]=0
    print(f'N={N} h={h:.8g} tetra={len(t)} accepted={len(hist)-1} rejected={rejected}',flush=True)
    print(f'  energy {start:.12g} -> {hist[-1]:.12g}; decrease={(1-hist[-1]/start)*100:.8g}%',flush=True)
    print(f'  degree {q0} -> {q1}; min_edge_dot={minmargin:.9g}; max_move={maxmove:.9g}; min_cross_bound={mincross:.9g}; projected_grad_max={float(torch.linalg.vector_norm(g,dim=1).max()):.9g}',flush=True)
    return Z.numpy(),hist

if __name__=='__main__':
    for N in (25,33):
        z,hist=run(N,12)
        np.savez_compressed(HERE/f'field_{N}.npz',z=z,energy=hist)
    print('PASS: two guarded descent experiments; no continuum stationarity or physics claim.')
