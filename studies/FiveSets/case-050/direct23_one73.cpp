// direct23_one73.cpp: Exact inclusion-exclusion over all shared-label patterns for n=23 one-end (d=7, h=3), r=21, g=3.
#include <iostream>
#include <vector>
#include <numeric>
using namespace std;
using I = __int128_t;
using ll = long long;

I W[30][30], L = 1;
void init() {
    for (int j = 1; j <= 28; j++) L = L / gcd(int(L % j), j) * j;
    for (int i = 0; i <= 27; i++) W[i][0] = L / (i + 1);
    for (int j = 1; j <= 27; j++)
        for (int i = 0; i + j <= 27; i++) W[i][j] = W[i][j - 1] - W[i + 1][j - 1];
}
ll ceil_1e8(I mass) {
    I a = mass * 10000;
    I q1 = a / L, r1 = a % L;
    I b = r1 * 10000;
    return (ll)(q1 * 10000 + (b + L - 1) / L);
}

const int row_w[7] = {4, 4, 4, 4, 3, 3, 3};
vector<int> subsets;
int row_used[7]{};
int chosen[4];
int n_chosen = 0;
ll patterns = 0;
I best_mass = 0;

void eval_pattern() {
    patterns++;
    int sing[7];
    for (int i = 0; i < 7; i++) sing[i] = row_w[i] - row_used[i];
    int b_size[16], b_sh[16], b_sgn[16];
    for (int B = 1; B < 16; B++) {
        int sz = 0, sh = 0, pc = 0;
        for (int i = 0; i < 4; i++) if (B & (1 << i)) { sz += sing[i]; pc++; }
        for (int k = 0; k < n_chosen; k++) if (chosen[k] & B) { sz++; sh |= (1 << k); }
        b_size[B] = sz; b_sh[B] = sh; b_sgn[B] = (pc & 1) ? 1 : -1;
    }
    I total = 0;
    for (int A = 1; A < 128; A++) {
        int a_sz = 0, a_sh = 0, pc = 0;
        for (int i = 0; i < 7; i++) if (A & (1 << i)) { a_sz += sing[i]; pc++; }
        for (int k = 0; k < n_chosen; k++) if (chosen[k] & A) { a_sz++; a_sh |= (1 << k); }
        int sgnA = (pc & 1) ? 1 : -1;
        int availB = (~A) & 15;
        for (int B = availB; B > 0; B = (B - 1) & availB) {
            if (a_sh & b_sh[B]) continue;
            if (sgnA * b_sgn[B] > 0) total += W[a_sz][b_size[B]];
            else total -= W[a_sz][b_size[B]];
        }
    }
    if (total > best_mass) best_mass = total;
}

void dfs(int start_idx, int rem) {
    if (rem == 0) { eval_pattern(); return; }
    for (int i = start_idx; i < (int)subsets.size(); i++) {
        int m = subsets[i];
        int cost = __builtin_popcount(m) - 1;
        if (cost > rem) continue;
        bool ok = true;
        for (int r = 0; r < 7; r++) if ((m & (1 << r)) && row_used[r] + 1 > row_w[r]) { ok = false; break; }
        if (!ok) continue;
        for (int r = 0; r < 7; r++) if (m & (1 << r)) row_used[r]++;
        chosen[n_chosen++] = m;
        dfs(i, rem - cost);
        n_chosen--;
        for (int r = 0; r < 7; r++) if (m & (1 << r)) row_used[r]--;
    }
}

int main() {
    init();
    for (int m = 1; m < 128; m++) {
        int pc = __builtin_popcount(m);
        if (pc == 2 || pc == 3) subsets.push_back(m);
    }
    dfs(0, 4);
    cout << patterns << " " << ceil_1e8(best_mass) << "\n";
    return 0;
}
