"""Revision: optimize normalized-spinor interpolation, not its P1 n surrogate."""
from verify import *
from audit import integrated
A=(5+3*np.sqrt(5))/20; B=(5-np.sqrt(5))/20
W=torch.full((4,4),float(B)); W.fill_diagonal_(float(A))

def block_energy(z,t,h):
    v=z[t]; g=(v[:,1:]-v[:,:-1])/h
    x=torch.einsum('qa,nad->nqd',W,v); s=torch.linalg.vector_norm(x,dim=-1,keepdim=True); x=x/s
    d=(g[:,None,:,:]-x[:,:,None,:]*torch.einsum('nkd,nqd->nqk',g,x)[...,None])/s[:,:,None,:]
    X,Y,U,V=x.unbind(-1); dx,dy,du,dv=d.unbind(-1)
    n3=U*U+V*V-X*X-Y*Y
    X,Y,U,V=(k[...,None] for k in (X,Y,U,V))
    dn=torch.stack((2*(dx*U+X*du+dy*V+Y*dv),2*(dy*U+Y*du-dx*V-X*dv),2*(U*du+V*dv-X*dx-Y*dy)),-1)
    e2=.5*dn.square().sum((-1,-2)); e4=.5*sum(torch.linalg.cross(dn[:,:,i],dn[:,:,j],dim=-1).square().sum(-1) for i,j in ((0,1),(0,2),(1,2)))
    return (e2+e4+1-n3).sum()*h**3/24

def eval_energy(z,t,h,grad=False):
    x=z.detach().requires_grad_(grad); E=0.
    for k in range(0,len(t),8192):
        e=block_energy(x,t[k:k+8192],h); E+=float(e.detach())
        if grad:e.backward()
    if grad:return E,x.grad
    return E

def run_refined(N,steps=5):
    h=8/(N-1); t,par=mesh(N); tt=torch.from_numpy(t); z,fixed=initial(N,4); Z=torch.tensor(z); mask=torch.from_numpy(fixed)
    rng=np.random.default_rng(104); targets=rng.normal(size=(5,4));targets/=np.linalg.norm(targets,axis=1)[:,None]
    q0=degree(z,t,par,targets); start,_=integrated(z,N,4); initial_center,_=integrated(z,N,1)
    value=eval_energy(Z,tt,h); assert abs(value-start)<1e-7
    hist=[value]; mincross=1.; minedge=edge_min(z,t); rejects=0
    for _ in range(steps):
        value,g=eval_energy(Z,tt,h,True);g=g-(g*Z).sum(1,keepdim=True)*Z;g[mask]=0
        norm=float(torch.linalg.vector_norm(g,dim=1).max()); step=min(.15,.025/max(norm,1e-30)); old=Z.numpy(); oldmargin=edge_min(old,t)
        for k in range(16):
            Y=Z-step*g;Y/=torch.linalg.vector_norm(Y,dim=1,keepdim=True);Y[mask]=Z[mask]
            new=Y.numpy(); move=float(np.linalg.norm(new-old,axis=1).max()); margin=edge_min(new,t); cross=oldmargin-move
            val=eval_energy(Y,tt,h)
            if margin>.15 and cross>.05 and val<value:
                Z=Y;hist.append(val);mincross=min(mincross,cross);minedge=min(minedge,margin);break
            rejects+=1;step*=.5
        else:break
    q1=degree(Z.numpy(),t,par,targets);final,stress=integrated(Z.numpy(),N,4);center,cs=integrated(Z.numpy(),N,1)
    assert q0==q1 and abs(q1[0])==1 and final<start and mincross>0
    print(f'N={N} refined accepted={len(hist)-1}, rejected={rejects}; degree {q0} -> {q1}; mincross={mincross:.9g}, minedge={minedge:.9g}',flush=True)
    print(f'  4-point energy {start:.12g} -> {final:.12g}; change={(final/start-1)*100:.9g}%; center {initial_center:.12g} -> {center:.12g}; change={(center/initial_center-1)*100:.9g}%',flush=True)
    print('  final axial stress/E=',stress,'Derrick sum=',stress.sum(),flush=True)
    np.savez_compressed(HERE/f'refined_{N}.npz',z=Z.numpy(),energy=hist)

if __name__=='__main__':
    for N in (25,33):run_refined(N)
