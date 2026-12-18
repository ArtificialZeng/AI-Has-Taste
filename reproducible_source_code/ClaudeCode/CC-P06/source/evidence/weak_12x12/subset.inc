// Second way to tally. Count k-subsets for each k separately. Do NOT use
// any extension checks. Let the Python caller do the triangular inversion.
long long totals[K + 1], reduced[K + 1];
int tr[8][C];
bool connected(const Bits &a, const Bits &d) {
    int cnt = 0, first = 0;
    for (int i = 1; i <= E; i++)
        cnt += a[i] ^ d[i];
    if (!cnt)
        return false;
    for (first = 1; first <= E; first++)
        if (a[first] != d[first])
            break;
    int u = endpoints[first][0], p = first, r = endpoints[first][1];
    int steps = 1;
    while (r != u) {
        int next = 0;
        for (int e : tabs[r].e)
            if (e != p && a[e] != d[e]) {
                next = e;
                break;
            }
        assert(next);
        p = next;
        r = endpoints[p][0] ^ endpoints[p][1] ^ r;
        ++steps;
    }
    return steps == cnt;
}
void leaf(const Bits &a) {
    ++leaves;
    // Check whether the clue string is lexicographically minimal under D4.
    // Account for the reflected family explicitly if different.
    int active = 254;
    bool minimal = true;
    for (int i = 0; i < C && active; i++) {
        int digit = width(project(a, tabs[V + i]));
        for (int q = active; q; q &= q - 1) {
            int j = __builtin_ctz(q);
            int cmp = width(project(a, tabs[V + tr[j][i]]));
            if (cmp < digit) {
                minimal = false;
                active = 0;
                break;
            }
            if (cmp > digit)
                active &= ~(1 << j);
        }
    }
    int s = 0;
    for (int j = 0; j < K; j++)
        s += connected(a, ds[j]);
    totals[s]++;
    reduced[s] += minimal;
}
