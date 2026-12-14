"""Independent normalized-spinor interpolation energy and axis stress audit."""
from verify import *

def hopf(z,d):
    x,y,u,v=np.moveaxis(z,-1,0)
    dx,dy,du,dv=np.moveaxis(d,-1,0)
    n=np.stack([2*(x*u+y*v),2*(y*u-x*v),u*u+v*v-x*x-y*y],-1)
    dn=np.stack([2*(dx*u[:,None]+x[:,None]*du+dy*v[:,None]+y[:,None]*dv),2*(dy*u[:,None]+y[:,None]*du-dx*v[:,None]-x[:,None]*dv),2*(u[:,None]*du+v[:,None]*dv-x[:,None]*dx-y[:,None]*dy)],-1)
    return n,dn

def integrated(z,N,order):
    h=8/(N-1); t,_=mesh(N); block=(N-1)**3
    if order==1: weights=np.full((1,4),.25)
    else:
        a=(5+3*np.sqrt(5))/20;b=(5-np.sqrt(5))/20
        weights=np.full((4,4),b);np.fill_diagonal(weights,a)
    e2=np.zeros(3); e4=np.zeros(3); pot=0.; pairs=[(0,1),(0,2),(1,2)]
    for idx,p in enumerate(PERMS):
        for start in range(idx*block,(idx+1)*block,8192):
            v=z[t[start:min(start+8192,(idx+1)*block)]]
            g=(v[:,1:]-v[:,:-1])/h;g=g[:,np.argsort(p)]
            for w in weights:
                x=np.einsum('a,nab->nb',w,v); s=np.linalg.norm(x,axis=1); x=x/s[:,None]
                d=(g-x[:,None,:]*np.einsum('nka,na->nk',g,x)[...,None])/s[:,None,None]
                n,dn=hopf(x,d)
                e2+=.5*np.sum(dn*dn,axis=(0,2)); pot+=np.sum(1-n[:,2])
                for j,(a,b) in enumerate(pairs):e4[j]+=.5*np.sum(np.einsum('na,na->n',n,np.cross(dn[:,a],dn[:,b]))**2)
    factor=h**3/(6*len(weights)); e2*=factor;e4*=factor;pot*=factor
    E=e2.sum()+e4.sum()+pot; stress=E-2*(e2+np.array([e4[0]+e4[1],e4[0]+e4[2],e4[1]+e4[2]]))
    return E,stress/E

if __name__=='__main__':
    for N in (25,33):
        initial_z,_=initial(N,4); final_z=np.load(HERE/f'field_{N}.npz')['z']
        for order in (1,4):
            a,sa=integrated(initial_z,N,order); b,sb=integrated(final_z,N,order)
            print(f'N={N} quadrature={order}: E {a:.10g} -> {b:.10g}, change={(b/a-1)*100:.8g}%')
            print('  initial relative axial stress',sa,'final',sb, 'Derrick final',sb.sum())
        print('  no continuum stationary solution certified')
