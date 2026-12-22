from math import comb
from itertools import combinations_with_replacement as cwr,product
from collections import Counter,defaultdict
import sys,json
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import csr_matrix
sys.path.insert(0,'..')
from readlines24 import lines
from pparts24 import parts
def loadtab(f):
 if '.txt'in f:
    out=[]
    for l in open(f):
        a=list(map(int,l.split()));out.append((a[:5],[x*37e-9 for x in a[5:]]))
    return list(lines(out))
 return list(lines(json.load(open(f))))
def types(n,H,hi):
 for a in range((n+2)//4,hi+1):
    q=4*a-n+1
    for m in range(1+min(4*(H-1),q)):
        for r in range(m//3+1):
         for s in range((m-3*r)//2+1):
            u=m-3*r-2*s
            d=a-1-u-s-r
            if d<0 or d>(n-5)*H//4:continue
            if q-m>(H-1)*4*(a-1)//H:continue
            yield a,d,u,s,r,m,q
def profiles(n,H,hi):
 lo=(n+2)//4
 for cnt in parts(n,185,lo,hi):
    a=[i+lo for i in reversed(range(len(cnt)))for _ in range(cnt[i])]
    q=[4*d-n+1 for d in a]
    if any(sum(q[:k])>k*(k-1)*(H-1)+sum(min(k*(H-1),w)for w in q[k:]) for k in range(1,n+1) if k==n or q[k]!=q[k-1]):continue
    yield tuple(a)
class LP:
 def __init__(self):
    self.names={};self.B=[];self.val=[];self.ix=[];self.bp=[0]
 def i(self,k): return self.names.setdefault(k,len(self.names))
 def row(self,t,b=0):
    for k,v in t.items():
        if v!=0:self.val.append(v);self.ix.append(self.i(k))
    self.bp.append(len(self.val));self.B.append(b)
 def run(self):
    N=len(self.names)
    mat=csr_matrix((self.val,self.ix,self.bp),shape=(len(self.B),N))
    obj=np.zeros(N);obj[self.i('Z')]=1
    R=linprog(obj,A_ub=mat,b_ub=self.B,bounds=[(0,None) if type(k)==int else (None,None) for k in self.names],method='highs')
    if not R.success:raise ValueError(R.message)
    self.sol={k:R.x[i]for k,i in self.names.items()};self.mu=R.ineqlin.marginals;return R.fun
def patt(H):
 for a,b,c in product(range(10*(H-1)+1),range(1+10*(H-1)//3),range(1+10*(H-1)//6)):
    if a+3*b+6*c<=10*(H-1):yield a,b,c
def solve(n,H,L,hi,verbose=True,save=None,mode=1):
 lp=LP();row=lp.row
 row({'C':-1})
 lim=max(max(d)for d,h in L)
 for d,h in L:
    if max(d)>=hi:continue
    A={i:-d.count(i)for i in set(d)}
    for e,v in h:row({**A,'C':-e},-v)
 # upper price for incidences, simple average
 ty=list(types(n,H,hi));T={}
 for a,d,u,s,r,m,q in ty:
    for f in range(max(0,m-4),m//2+1):
        if H==2 and f:continue
        if 2*(q-m)+m>4*(a-1)+(q-m)//2:continue
        v={('w',a):-1,('m',a):-(3*m-2*f)}
        if d:v[d]=1
        T[a,d,u,s,r,m,q,f]=v
 if mode:
    for t in patt(H):
        l=('s',t);row({l:-1})
        for (a,d,u,s,r,m,q,f),v in T.items():
            if u>t[0] or s>t[1] or r>t[2]:continue
            if u+2*s+3*r<sum(comb(j+2,2)*t[j] for j in range(3))-6*(H-1):continue
            if t[0]-u+3*(t[1]-s)+6*(t[2]-r)+s+3*r>6*(H-1):continue
            z=sum([1,3,6][j]*(t[j]-k)*min(d,(3-j)+min((H-1)*(3-j),q-m))for j,k in enumerate([u,s,r]))
            A={**v,'C':z/2,l:(36-sum(t))/5-d}
            for j,k in enumerate((u,s,r)):A[('y',t,j)]=k-(j+2)*t[j]/5
            row(A)
 else:
    for (a,d,u,s,r,m,q,f),v in T.items():
        z=(4.5*u+4*s+1.5*r)*H/2
        row({**v,'C':z})
 F=list(profiles(n,H,hi))
 for seq in F:
    v={'Z':-1}
    for a,c in Counter(seq).items():v['w',a]=c*a;v['m',a]=6*c*(4*a-n+1)
    row(v)
 cost=lp.run();x=lp.sol
 print(n,H,hi,len(F),len(lp.B),len(lp.names),'cost',round(cost,3),'C',round(x['C'],4),'b',np.round([x.get(i,0)for i in range(1,hi)],1),flush=True)
 if verbose:print(sorted([(round(float(-z),3),Counter(a))for z,a in zip(lp.mu[-len(F):],F)if z<-1e-6],key=lambda t:-t[0])[:3])
 if save:json.dump([[k,float(v)]for k,v in x.items()],open(save,'w'))
 return lp
if __name__=='__main__':
 L=loadtab(sys.argv[1])
 for hi in map(int,sys.argv[2:]):solve(24,3,L,hi,True)
