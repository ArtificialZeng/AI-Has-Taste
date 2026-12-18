// Enumerate labelled tuples (a fully clued board, an unordered subset of 5 weak solutions).
// The input file is normalized under translation (XOR) and bit reversal of top rows.
// Independently enforce all constraints by propagation on 4-edge truth tables.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <set>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;
#ifndef SIZE
#define SIZE 12
#endif
constexpr int n = SIZE, E = 2 * n * (n + 1), V = (n + 1) * (n + 1), C = n * n, F = V + C;
#ifndef SUBSET
#define SUBSET 5
#endif
constexpr int K = SUBSET;
using Grid = array<unsigned char, C>;
using Group = array<int, K>;
using Bits = array<int, E + 1>;
int h(int r, int c) { return 1 + r * (2 * n + 1) + c; }
int v(int r, int c) { return h(r, n + c); }
int width(int x) { return __builtin_popcount(x); }
int reverseBits(int x) {
    int y = 0;
    for (int i = 0; i < n; i++)
        y = y * 2 + ((x >> i) & 1);
    return y;
}
Group normalize(Group g) {
    auto ans = g;
    for (int a : g) {
        auto q = g;
        for (int &b : q)
            b ^= a;
        sort(q.begin(), q.end());
        ans = min(ans, q);
    }
    return ans;
}
struct Tab {
    int e[4];
};
Tab tabs[F];
int adj[E + 1][4], deg[E + 1], endpoints[E + 1][2];
int project(const Bits &b, const Tab &t) {
    int x = 0;
    for (int i = 0; i < 4; ++i)
        x |= b[t.e[i]] << i;
    return x;
}
void init() {
    for (int i = 0; i <= n; i++)
        for (int j = 0; j <= n; j++) {
            int u = i * (n + 1) + j;
            tabs[u] = {{j ? h(i, j - 1) : 0, j < n ? h(i, j) : 0, i ? v(i - 1, j) : 0,
                        i < n ? v(i, j) : 0}};
            if (i < n && j < n)
                tabs[V + i * n + j] = {{h(i, j), h(i + 1, j), v(i, j), v(i, j + 1)}};
        }
    for (int f = 0; f < F; f++)
        for (int i = 0; i < 4; i++) {
            int e = tabs[f].e[i];
            if (!e)
                continue;
            if (f < V)
                endpoints[e][deg[e]] = f;
            adj[e][deg[e]++] = f * 4 + i;
        }
}
Bits diff(int x) {
    Bits b = {};
    for (int j = 0; j < n; j++)
        b[h(0, j)] = (x >> j) & 1;
    for (int i = 0; i < n; i++) {
        for (int j = 0; j <= n; j++)
            b[v(i, j)] = width(project(b, tabs[i * (n + 1) + j])) % 2;
        for (int j = 0; j < n; j++)
            b[h(i + 1, j)] = width(project(b, tabs[V + i * n + j])) % 2;
    }
    for (const auto &t : tabs)
        assert(width(project(b, t)) % 2 == 0);
    return b;
}
constexpr int on[4] = {0xaaaa, 0xcccc, 0xf0f0, 0xff00};
int fixedBits[65536], bitval[65536];
Bits ds[K];
// mask[f] is a 16-bit table of allowed incident-edge patterns. Bit positions
// of val use 1-based edge IDs. Index 0 stands for an absent boundary edge.
struct State {
    int mask[F];
    Bits val;
    int queue[E + 1], length;
    bool assign(int e, int x) {
        if (val[e] >= 0)
            return val[e] == x;
        val[e] = x;
        queue[length++] = e;
        return true;
    }
    bool constrain(int f, int dom) {
        if (!dom)
            return false;
        mask[f] = dom;
        for (int bits = fixedBits[dom]; bits; bits &= bits - 1) {
            int i = __builtin_ctz(bits);
            if (!assign(tabs[f].e[i], (bitval[dom] >> i) & 1))
                return false;
        }
        return true;
    }
    bool propagate(int start) {
        while (start < length) {
            int e = queue[start++];
            for (int i = 0; i < deg[e]; i++) {
                int a = adj[e][i], f = a / 4;
                int m = mask[f] & (val[e] ? on[a % 4] : ~on[a % 4]);
                if (m != mask[f] && !constrain(f, m))
                    return false;
            }
        }
        return true;
    }
};
long long nodes = 0, leaves = 0;
int weight;
map<pair<int, int>, long long> hist;
map<pair<int, int>, Grid> witness;
int strong(const Bits &a, const Bits &b) {
    int p[V];
    fill(p, p + V, -1);
    auto root = [&](int i) {
        while (p[i] >= 0)
            i = p[i];
        return i;
    };
    bool closed = false;
    for (int e = 1; e <= E; e++)
        if (a[e] != b[e]) {
            int i = root(endpoints[e][0]), j = root(endpoints[e][1]);
            if (i == j) {
                if (closed)
                    return 0;
                closed = true;
            } else {
                if (p[i] > p[j])
                    swap(i, j);
                p[i] += p[j];
                p[j] = i;
            }
        }
    return closed;
}
int stabilizer(const Grid &a) {
    int cnt = 0;
    for (int t = 0; t < 8; t++) {
        bool same = true;
        for (int i = 0; i < C; i++) {
            int x = i / n, y = i % n;
            if (t & 1)
                swap(x, y);
            if (t & 2)
                x = n - 1 - x;
            if (t & 4)
                y = n - 1 - y;
            if (a[x * n + y] != a[i]) {
                same = false;
                break;
            }
        }
        cnt += same;
    }
    return cnt;
}
// For an individual board, find all extensions of the fixed 5 differences.
vector<Bits> ext;
vector<array<int, F>> ep;
#ifdef ALTERNATE
#include "subset.inc"
#else
void leaf(const Bits &a) {
    leaves++;
    Grid b;
    int base[F];
    for (int f = 0; f < F; f++)
        base[f] = project(a, tabs[f]);
    for (int i = 0; i < C; i++)
        b[i] = width(base[V + i]);
    int w = K, s = 0;
    for (auto &x : ds)
        s += strong(a, x);
    for (int k = 0; k < (int)ext.size(); k++) {
        auto &z = ep[k];
        bool ok = true;
        for (int f = V; f < F; f++)
            if (width(z[f] ^ base[f]) != b[f - V]) {
                ok = false;
                break;
            }
        if (!ok)
            continue;
        for (int f = 0; f < V; f++)
            if ((z[f] ^ base[f]) == 15) {
                ok = false;
                break;
            }
        if (ok) {
            w++;
            s += strong(a, ext[k]);
        }
    }
    int st = stabilizer(b);
    // Nonnegative keys count labelled arrays. Negative keys store the
    // stabilizer-weighted counts for the dihedral quotient.
    hist[{w, s}] += weight;
    hist[{w, -1 - s}] += weight * st;
    witness.emplace(make_pair(w, s), b);
}
#endif
void search(const State &a, int next) {
    nodes++;
    if (a.length == E) {
        leaf(a.val);
        return;
    }
    while (a.val[next] != -1)
        next++;
    for (int x = 0; x < 2; x++) {
        State b = a;
        if (b.assign(next, x) && b.propagate(a.length))
            search(b, next + 1);
    }
}
map<Group, set<int>> extra;
// Consider every choice of base and omitted member, in both directions.
void read6(const char *filename) {
    ifstream in(filename);
    assert(in);
    array<int, 6> q;
    while (in >> q[0]) {
        for (int i = 1; i < 6; i++)
            if (!(in >> q[i]))
                throw runtime_error("incomplete row");
        for (int r = 0; r < 2; r++) {
            for (int x : q)
                for (int y : q)
                    if (x != y) {
                        Group g;
                        int k = 0;
                        for (int z : q)
                            if (z != y)
                                g[k++] = z ^ x;
                        sort(g.begin(), g.end());
                        extra[g].insert(y ^ x);
                    }
            for (int &x : q)
                x = reverseBits(x);
        }
    }
}
bool process(Group g, int cap) {
    for (int i = 0; i < K; i++)
        ds[i] = diff(g[i]);
    auto q = g;
    for (int &x : q)
        x = reverseBits(x);
    weight = normalize(q) == g ? 1 : 2;
    ext.clear();
    ep.clear();
    for (int x : extra[g]) {
        ext.push_back(diff(x));
        ep.emplace_back();
        for (int f = 0; f < F; f++)
            ep.back()[f] = project(ext.back(), tabs[f]);
    }
    State a = {};
    a.val.fill(-1);
    a.val[0] = 0;
    for (int f = 0; f < F; f++) {
        auto &t = tabs[f];
        int dom = 0;
        int d[K];
        for (int i = 0; i < K; i++)
            d[i] = project(ds[i], t);
        for (int p = 0; p < 16; p++) {
            bool ok = true;
            for (int i = 0; i < 4; i++)
                if (!t.e[i] && ((p >> i) & 1))
                    ok = false;
            for (int x : d) {
                int z = width(p ^ x);
                if (f < V ? (z != 0 && z != 2) : (z > cap || z != width(p)))
                    ok = false;
            }
            if (ok)
                dom |= 1 << p;
        }
        if (!a.constrain(f, dom))
            return false;
    }
    if (!a.propagate(0))
        return false;
    search(a, 1);
    return true;
}
#ifndef ALTERNATE
long long choose5(int w) { return (long long)w * (w - 1) * (w - 2) * (w - 3) * (w - 4) / 120; }
int main(int argc, char **argv) {
    if (argc != 3) {
        cerr << "usage: survey sets-12-3-5.txt sets-12-3-6.txt\n";
        return 2;
    }
    init();
    for (int m = 1; m < 65536; m++) {
        bitval[m] = __builtin_ctz(m);
        for (int i = 0; i < 4; i++)
            if (!(m & on[i]) || !(m & ~on[i]))
                fixedBits[m] |= 1 << i;
    }
    ifstream in(argv[1]);
    assert(in);
    read6(argv[2]);
    int count = 0;
    Group g;
    while (in >> g[0]) {
        for (int i = 1; i < K; i++)
            if (!(in >> g[i]))
                return 2;
        auto old = leaves;
        process(g, 3);
        if ((++count % 100) == 0 || leaves - old > 50000)
            cerr << count << " nodes " << nodes << " leaves " << leaves << " last "
                 << leaves - old << endl;
    }
    cout << "families " << count << " nodes " << nodes << " leaves " << leaves << endl;
    cout << "weak strong labelled D4-classes\n";
    for (auto [ws, b] : witness) {
        auto [w, s] = ws;
        auto total = hist[ws], wt = hist[{w, -1 - s}], comb = choose5(w);
        assert(total % comb == 0 && wt % (8 * comb) == 0);
        cout << w << " " << s << " " << total / comb << " " << wt / (8 * comb) << " rem "
             << total % comb << " " << wt % (8 * comb) << endl;
        ofstream out("example-" + to_string(n) + "-" + to_string(w) + "-" + to_string(s) +
                     ".txt");
        if (!out)
            return 2;
        for (int i = 0; i < C; i++) {
            out << int(b[i]);
            if (i % n == n - 1)
                out << '\n';
        }
    }
}
#endif
