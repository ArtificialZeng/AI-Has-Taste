#define ALTERNATE
#include "survey.cpp"
int main() {
    init();
    for (int m = 1; m < 65536; m++) {
        bitval[m] = __builtin_ctz(m);
        for (int i = 0; i < 4; i++)
            if (!(m & on[i]) || !(m & ~on[i]))
                fixedBits[m] |= 1 << i;
    }
    for (int i = 0; i < C; i++) {
        int x = i / n, y = i % n;
        for (int t = 0; t < 8; t++) {
            tr[t][i] = x * n + (t < 4 ? y : n - 1 - y);
            int tmp = x;
            x = n - 1 - y;
            y = tmp;
        }
    }
    Group g;
    while (cin >> g[0]) {
        for (int i = 1; i < K; i++)
            cin >> g[i];
        int stab = 0;
        for (int x : g) {
            auto q = g;
            for (int &z : q)
                z ^= x;
            sort(q.begin(), q.end());
            stab += q == g;
        }
        auto q = g;
        for (int &x : q)
            x = reverseBits(x);
        q = normalize(q);
        for (int a = 0; a < 1 + (g != q); a++) {
            fill(totals, totals + K + 1, 0);
            fill(reduced, reduced + K + 1, 0);
            process(a ? q : g, 3);
            for (int s = 0; s <= K; s++)
                if (totals[s]) {
                    assert(totals[s] % stab == 0 && reduced[s] % stab == 0);
                    cout << K << " " << s << " " << totals[s] / stab << " " << reduced[s] / stab
                         << "\n";
                }
        }
    }
}
