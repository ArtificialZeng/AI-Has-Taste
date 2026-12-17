import sys
from collections import Counter
for f in sys.argv[1:]:
    n=int(f.split('_')[1]); c=Counter(tuple(l.split()) for l in open(f))
    assert all(int(k)==v for (k,g),v in c.items()), 'each mult-k diagram must be reached exactly k times'
    def canon(g):
        G=[g[i*n:(i+1)*n] for i in range(n)]; r=[]
        for _ in range(4):
            G=[''.join(x) for x in zip(*G[::-1])]; r+=[''.join(G),''.join(x[::-1] for x in G)]
        return min(r)
    d=Counter(k for k,g in c); o=Counter(k for k,g in {(k,canon(g)) for k,g in c})
    print(f,'diagrams',dict(d),'classes mod symmetry',dict(o))
