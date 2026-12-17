"""Independent recount of the five- and six-solution diagrams + sanity cases. Stdlib only.
(a) edge backtracking with clue/degree pruning, single-cycle test at the end
(b) L xor T enumeration, T from F2 elimination on vertex+cell incidence."""
import sys
from math import gcd
sys.setrecursionlimit(10000)
G={
'2x2 sanity (expect 2)':"32 23",
'Knuth 6x6 (expect 4)':"322222 222232 222222 222222 232222 222223",
'C1 13x13 (expect 5)':"3222222122223 2222222221122 2222122223232 2222221222112 2212222222222 2222222222221 2221122211222 1222222222222 2222222222122 2112221222222 2323222212222 2211222222222 3222212222223",
'C2 12x12 (expect 6)':"322222100123 222111211222 122231122221 222221122210 213222222210 211122221121 121122221112 012222222312 012221122212 122221132222 222112112222 321001222123",
'C3 13x13 (expect 6)':"3222221132222 2221112122312 1222311221112 2222211221121 2132222112210 2111222112210 1211222221121 0122112221112 0122112222312 1211221122222 2101221132221 2012112111222 2221001222223"}
def setup(m,n):
    H=lambda i,j:('h',i,j); V=lambda i,j:('v',i,j)
    order=[];seen={}
    def add(e):
        if e not in seen: seen[e]=len(order); order.append(e)
    cells=[]
    for i in range(m):
        for j in range(n):
            es=[H(i,j),V(i,j),V(i,j+1),H(i+1,j)]
            for e in es: add(e)
            cells.append([seen[e] for e in es])
    ends=[]
    for k,i,j in order:
        ends.append((i*(n+1)+j,(i*(n+1)+j+1) if k=='h' else ((i+1)*(n+1)+j)))
    verts=[[] for _ in range((m+1)*(n+1))]
    for x,(a,b) in enumerate(ends): verts[a].append(x); verts[b].append(x)
    assert len(order)==m*(n+1)+n*(m+1)
    return cells,verts,ends
def single_cycle(mask,ends,nv):
    adj=[[] for _ in range(nv)]; k=0
    for x,(a,b) in enumerate(ends):
        if mask>>x&1: adj[a].append(b);adj[b].append(a);k+=1
    if k==0 or any(len(a) not in(0,2) for a in adj): return False
    s=next(v for v in range(nv) if adj[v]); p,c,l=None,s,0
    while True:
        nx=adj[c][0] if adj[c][0]!=p else adj[c][1]
        p,c=c,nx; l+=1
        if c==s: return l==k
def backtrack(cl,cells,verts,ends):
    E=len(ends); nv=len(verts)
    ec=[[] for _ in range(E)]
    for c,es in enumerate(cells):
        for e in es: ec[e].append(c)
    need=cl[:]; left=[4]*len(cells); deg=[0]*nv; vl=[len(v) for v in verts]
    sols=[]; cand=0; nodes=0
    def rec(x,mask):
        nonlocal cand,nodes
        nodes+=1
        if x==E:
            cand+=1
            if single_cycle(mask,ends,nv): sols.append(mask)
            return
        for b in (0,1):
            ok=True
            for c in ec[x]:
                left[c]-=1; need[c]-=b
                if need[c]<0 or need[c]>left[c]: ok=False
            for v in ends[x]:
                vl[v]-=1; deg[v]+=b
                if deg[v]>2 or (deg[v]==1 and vl[v]==0): ok=False
            if ok: rec(x+1,mask|b<<x)
            for c in ec[x]: left[c]+=1; need[c]+=b
            for v in ends[x]: vl[v]+=1; deg[v]-=b
    rec(0,0)
    return sols,cand,nodes
def kernel(E,rows):
    piv={}
    for r in rows:
        for p in sorted(piv,reverse=True):
            if r>>p&1: r^=piv[p]
        if r:
            p=r.bit_length()-1
            for q in piv:
                if piv[q]>>p&1: piv[q]^=r
            piv[p]=r
    free=[f for f in range(E) if f not in piv]; B=[]
    for f in free:
        v=1<<f
        for p,r in piv.items():
            if r>>f&1: v|=1<<p
        B.append(v)
    for b in B:
        for r in rows: assert bin(b&r).count('1')%2==0
    return B
def rows_of(cells,verts): return [sum(1<<e for e in s) for s in cells+verts]
if __name__=='__main__':
    for name,g in G.items():
        g=g.split(); m,n=len(g),len(g[0]); assert all(len(r)==n for r in g)
        cl=[int(ch) for r in g for ch in r]; assert set(cl)<={0,1,2,3}
        cells,verts,ends=setup(m,n)
        sols,cand,nodes=backtrack(cl,cells,verts,ends)
        B=kernel(len(ends),rows_of(cells,verts)); assert len(B)==gcd(m+1,n+1)-1
        L=sols[0]; T=[0]
        for b in B: T+=[t^b for t in T]
        assert len(set(T))==2**len(B)
        cm=[sum(1<<e for e in c) for c in cells]; nv=len(verts)
        good=sorted(L^t for t in T if all(bin((L^t)&cm[i]).count('1')==cl[i] for i in range(m*n)) and single_cycle(L^t,ends,nv))
        assert good==sorted(sols) or print('!!! SETS DIFFER')
        print(f"{name}: size {m}x{n}  (a) backtracking={len(sols)} [2-regular candidates {cand}, nodes {nodes}]  dim T={len(B)}  (b) coset scan of {len(T)}={len(good)}  same solution sets={good==sorted(sols)}")
    bad=0;tot=0
    for m in range(1,17):
        for n in range(m,17):
            c,v,e=setup(m,n); d=len(kernel(len(e),rows_of(c,v))); tot+=1
            if d!=gcd(m+1,n+1)-1: bad+=1; print('DIM MISMATCH',m,n,d)
    print(f"dim T = gcd-1 checked by F2 elimination for {tot} pairs 1<=m<=n<=16, mismatches: {bad}")
    P=[(m,n) for m in range(1,144) for n in range(1,144) if m*n<144]
    i=[p for p in P if gcd(p[0]+1,p[1]+1)<=3]; ii=[p for p in P if p not in i and p[0]==p[1]]; iii=[p for p in P if p not in i and p[0]!=p[1]]
    sh=sorted(p for p in iii if p[0]<p[1])
    claimed="3×7, 3×11, 3×15, 3×19, 3×23, 3×27, 3×31, 3×35, 3×39, 3×43, 3×47, 4×9, 4×14, 4×19, 4×24, 4×29, 4×34, 5×11, 5×17, 5×23, 6×13, 6×20, 7×11, 7×15, 7×19, 8×17, 9×14"
    cs=sorted(tuple(map(int,s.split('×'))) for s in claimed.split(', '))
    print("pairs",len(P),"=",len(i),"+",len(ii),"+",len(iii),"squares",[p[0] for p in ii],"shapes",len(sh),"equal claimed list:",sh==cs, "closed under transpose:",all((b,a) in iii for a,b in iii))
    print("any pair with a side <=2 outside case (i):",[p for p in ii+iii if min(p)<=2])
    print("11x13 bound",2**(gcd(12,14)-1),"10x14 bound",2**(gcd(11,15)-1))
    q=[(m,n) for m in range(1,172) for n in range(m+1,172) if m*n<=171 and gcd(m+1,n+1)>=4]
    print("non-square shapes mn<=171:",len(q),"extra beyond 144:",[p for p in q if p not in sh])
