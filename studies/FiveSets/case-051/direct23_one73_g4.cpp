// Exact inclusion-exclusion over all shared-label patterns for n=23 one-end (d=7, h=3), r=21, g=3.
// 4 neutral rows (width 4) + 3 earlier-only rows (width 3) = 25 slots on 21 labels (every label used by pair coverage!).
// Excess slots = 25 - 21 = 4. Each shared label touches a subset of 2..3 rows, sum(|S|-1) = 4.
#include <iostream>
#include <vector>
#include <array>
#include <numeric>
#include <algorithm>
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

// Rows 0..3: neutral (width 4, eligible for both earlier and later)
// Rows 4..6: earlier-only (width 3, eligible only for earlier)
const int row_w[7] = {4, 4, 4, 4, 3, 3, 3};
vector<int> subsets; // bitmasks of size 2 or 3
int row_used[7]{};
int chosen[4];
int n_chosen = 0;
ll patterns = 0;
I best_mass = 0;

void eval_pattern() {
    patterns++;
    // Each row r has row_w[r] - row_used[r] singleton labels.
    // Shared labels are 0..n_chosen-1, with bitmask chosen[k] of rows they touch.
    // For nonempty A subset {0..6} (earlier), nonempty B subset {0..3} (later):
    // Disjoint label unions iff:
    //   1) A & B == 0 (no row in both, since every row has width >= 3 and wait: could a row have 0 singletons? Still if r in A&B, all its labels are in both -> conflict!)
    //   2) No shared label touches BOTH A and B: (chosen[k] & A) && (chosen[k] & B) is false for all k.
    // Union size a = sum_{r in A} singletons[r] + #{k : chosen[k] & A}
    // Union size b = sum_{r in B} singletons[r] + #{k : chosen[k] & B}
    int sing[7];
    for (int i = 0; i < 7; i++) sing[i] = row_w[i] - row_used[i];

    // Precompute for each nonempty B subset {0..3} (1..15):
    // mask of shared labels touched by B, and b = union size of B
    int b_size[16], b_sh[16], b_sgn[16];
    for (int B = 1; B < 16; B++) {
        int sz = 0, sh = 0, pc = 0;
        for (int i = 0; i < 4; i++) if (B & (1 << i)) { sz += sing[i]; pc++; }
        for (int k = 0; k < n_chosen; k++) if (chosen[k] & B) { sz++; sh |= (1 << k); }
        b_size[B] = sz;
        b_sh[B] = sh;
        b_sgn[B] = (pc & 1) ? 1 : -1;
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
    if (rem == 0) {
        eval_pattern();
        return;
    }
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
        if (pc >= 2 && pc <= 4) subsets.push_back(m);
    }
    dfs(0, 4);
    cout << "Patterns checked: " << patterns << "\n";
    cout << "Exact max price (10^-8): " << ceil_1e8(best_mass) << "\n";
    return 0;
}
