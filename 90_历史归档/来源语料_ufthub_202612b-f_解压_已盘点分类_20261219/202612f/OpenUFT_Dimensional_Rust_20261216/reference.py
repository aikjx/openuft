import csv, itertools as it, math, heapq, bisect, pathlib, json
from fractions import Fraction
from functools import reduce
from decimal import Decimal, localcontext
P=pathlib.Path(__file__).resolve().parent/'results';P.mkdir(exist_ok=True)
D=[[0,1,-1,0,0],[1,2,-1,0,0],[-1,3,-2,0,0],[0,0,0,1,0],[-1,-3,2,2,0],[1,1,0,-2,0],[1,0,0,0,0],[1,0,0,0,0],[0,0,0,0,0],[0,0,0,0,-1],[1,2,-1,0,0]]
def dim(x):return tuple(sum(a*b for a,b in zip(x,col)) for col in zip(*D))
def exps(g,r,a,s,d,h):
 b=d-s;return (-g-b+2*d,-g-b-h,g,2*b,s,d,2*g-r,r,a,0,h)
def rank(A):
 A=[list(map(Fraction,r)) for r in A]; k=0
 for j in range(len(A[0])):
  p=next((i for i in range(k,len(A)) if A[i][j]),None)
  if p is None:continue
  A[k],A[p]=A[p],A[k];v=A[k][j];A[k]=[x/v for x in A[k]]
  for i in range(k+1,len(A)):
   v=A[i][j];A[i]=[x-v*y for x,y in zip(A[i],A[k])]
  k+=1
  if k==len(A):break
 return k
alpha=.0072973525643;rho=1836.152673426;G=6.67430e-11;me=9.1093837139e-31;c=299792458;h=6.62607015e-34;hb=h/(2*math.pi);ag=G*me**2/(hb*c);vals=[alpha,rho,ag];names=['alpha','rho','alphaG_e'];u=[1.1e-12/alpha,3.2e-8/rho,1.5e-15/G]
# All integer vectors in original exponent box, not merely basis-coordinate box.
with (P/'kernel.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['c','hbar','G','e','eps0','mu0','me','mp','alpha','NA','h']);count=primitive=0;found=set()
 for t in it.product(range(-3,4),repeat=6):
  x=exps(*t)
  if any(x) and max(map(abs,x))<=3:
   assert dim(x)==(0,)*5 and x not in found;found.add(x);count+=1;primitive+=reduce(math.gcd,x)==1;w.writerow(x)
assert rank(list(zip(*D)))==5 and all(tuple(-v for v in x) in found for x in found)
# Independent brute force at B=1 over all 11 dimensions.
small={x for x in it.product(range(-1,2),repeat=11) if any(x) and dim(x)==(0,)*5}
assert small=={x for x in found if max(map(abs,x))<=1}
summary={'rank':5,'nullity':6,'free_grid':7**6,'kernel_nonzero':count,'kernel_primitive':primitive,'kernel_inverse_pairs':count//2,'brute_force_B1':len(small),'models':[]}
with (P/'search.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['target','model','p','q','pi_exp','Euler_exp','other1_exp','other2_exp','relative_error','complexity','decimal_relative_error','target_only_sigma','independent_input_sigma_approx','combined_sigma_approx'])
 for i,target in enumerate(vals):
  other=[j for j in range(3) if j!=i]; tlog=math.log(target)
  for model,(bound,ob,ob2,rat) in enumerate([(3,2,2,6),(6,4,4,12)]+([(6,24,12,6)] if i==2 else [])):
   top=[]; logs=[];n=0
   for p,q in it.product(range(1,rat+1),repeat=2):
    if math.gcd(p,q)!=1:continue
    for a,b,cc,d in it.product(range(-bound,bound+1),range(-bound,bound+1),range(-ob,ob+1),range(-ob2,ob2+1)):
     log=math.log(p/q)+a*math.log(math.pi)+b*math.log(math.e)+cc*math.log(vals[other[0]])+d*math.log(vals[other[1]])
     delta=log-tlog;err=math.expm1(delta);comp=p+q+abs(a)+abs(b)+abs(cc)+abs(d);x=(p,q,a,b,cc,d);n+=1
     if abs(delta)<=.51:logs.append(delta)
     key=(-abs(err),-comp,tuple(-k for k in x),err)
     if len(top)<10:heapq.heappush(top,key)
     elif key>top[0]:heapq.heapreplace(top,key)
   best=sorted([(-v,-co,tuple(-k for k in x),err) for v,co,x,err in top]);logs.sort();threshold=math.log1p(abs(best[0][3]));hits=0
   for j in range(1000):
    t=-.5+(j+.5)/1000;pos=bisect.bisect_left(logs,t);dist=min([abs(logs[k]-t) for k in (pos-1,pos) if 0<=k<len(logs)],default=math.inf);hits+=dist<=threshold
   summary['models'].append({'target':names[i],'model':model,'evaluated':n,'best':best[0],'local_null_hits':hits if abs(math.log1p(best[0][3]))<=.01 else None})
   for _,comp,x,err in best:
    p,q,a,b,cc,d=x
    with localcontext() as ctx:
     ctx.prec=65;pi=Decimal('3.1415926535897932384626433832795028841971693993751058209749445923078');da=Decimal('0.0072973525643');dr=Decimal('1836.152673426');dg=Decimal('6.67430e-11')*Decimal('9.1093837139e-31')**2/(Decimal('6.62607015e-34')/(2*pi)*Decimal(c));dv=[da,dr,dg];precise=(Decimal(p)/Decimal(q)*pi**a*Decimal(1).exp()**b*dv[other[0]]**cc*dv[other[1]]**d/dv[i]-1)
    input_u=math.hypot(cc*u[other[0]],d*u[other[1]]);w.writerow([names[i],model,*x,err,comp,str(precise),abs(err)/u[i],input_u,abs(err)/math.hypot(u[i],input_u)])
summary['total_numeric_evaluations']=sum(m['evaluated'] for m in summary['models']); (P/'summary.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2))
