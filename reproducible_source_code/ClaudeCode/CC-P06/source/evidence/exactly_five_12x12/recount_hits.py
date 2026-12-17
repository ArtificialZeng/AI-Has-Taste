"""Recount every diagram in a search output file ("multiplicity clues" per line) by two methods.
usage: python3 recount_hits.py logs/own_search_hits.txt"""
import os, sys
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'recount.py')).read()
exec(src.split("if __name__")[0])
cells, verts, ends = setup(12, 12)
cm = [sum(1 << e for e in c) for c in cells]
B = kernel(len(ends), rows_of(cells, verts))
for line in sorted(set(open(sys.argv[1]))):
    k, g = line.split(); cl = [int(c) for c in g]
    s, _, _ = backtrack(cl, cells, verts, ends)
    T = [0]
    for b in B: T += [t ^ b for t in T]
    r = sum(all(bin((s[0] ^ t) & cm[i]).count('1') == cl[i] for i in range(144)) and single_cycle(s[0] ^ t, ends, len(verts)) for t in T)
    print(' '.join(g[i:i+12] for i in range(0, 144, 12)), '| search', k, '| backtracking', len(s), '| totally even scan', r)
    assert int(k) == len(s) == r
