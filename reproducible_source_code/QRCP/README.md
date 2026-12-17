# A QRCP lower bound at minimal coherence and aspect ratio two

**Numerical linear algebra · AI-assisted research note · 18 December 2026**

**Status.** Candidate proof for independent review. The argument concerns exact arithmetic. The [Python checks](qrcp_check.py) cover selected scalar inequalities and two prescribed pivot paths at small sizes. No formal verification or priority claim is made.

## 1. Question and result

Suppose $Q\in\mathbb R^{n\times k}$ has orthonormal columns. Classical Businger–Golub QR with column pivoting (QRCP) on $Q^\top$ selects, at each step, a remaining column at maximum Euclidean distance from the span of the selected columns. Call any ordered list $I$ obtained in $k$ such steps **legal**. Set

$$
\mu(Q)=\frac nk\max_i\|Q(i,:)\|_2^2,\qquad
\gamma(Q,I)=\|Q(I,:)^{-1}\|_2.
$$

The squared row norms sum to $k$, so $\mu=1$ holds exactly when every squared row norm equals $k/n$. The first pivot then ties across all columns. Can a favorable choice among tied pivots always keep the inverse norm within a polynomial factor of the benchmark $\sqrt{k(n-k+1)}$ in Problem 4.3 of [Amsel et al.](https://arxiv.org/abs/2602.05394)?

**Theorem 1 (candidate).** For every integer $t\ge1$, set $k=800t^2+2$ and $n=2k$. There exists a single real matrix $Q$ with $Q^\top Q=I_k$ and $\mu(Q)=1$ such that **every legal pivot sequence** satisfies

$$
\gamma(Q,I)\ \ge\ 3\sqrt{2}\,2^{t-1}.
$$

Thus even the best legal tie-breaking on these inputs exceeds every fixed polynomial multiple of the benchmark as $t$ grows.

**Relation to prior work.** [Chen, Liu, He and Dong, Theorem 2](https://arxiv.org/abs/2606.02484) give a superpolynomial obstruction with coherence below any prescribed threshold strictly greater than one. Their [Lean repository](https://github.com/frenzymath/qrcp-bounded-coherence-obstruction) covers that result. An [anonymous, unrefereed Evidence Press manuscript](https://www.evidencepress.org/releases/column-pivoted-qr-orthonormal-worst-case/) (version 0.1.0, 16 November 2026, [DOI](https://doi.org/10.5281/zenodo.24278831)) reports an endpoint example with smallest-label tie-breaking and asks about fixed aspect ratios. We impose $n=2k$ and allow arbitrary ties simultaneously.

The construction couples two copies of a triangular matrix through a common plane. Whichever group supplies the first non-coordinate pivot, the other group must exhaust its auxiliary coordinates first. That second group then contributes exactly one copy of each prescribed core column. Sections 3 and 4 prove these two assertions.

## 2. Constructing the input

All unmarked norms are Euclidean or spectral. Write $\|\cdot\|_F$ for the Frobenius norm. Set

$$
s=16t,\quad m=st,\quad D=12m,\quad L=13m+1,\quad
u=\mathbf 1_s/\sqrt{s}.
$$

**Triangular block.** Let $B$ be an $m\times m$ upper block bidiagonal matrix with $t$ blocks of size $s$. Its only nonzero blocks are

$$
B_{jj}=d_j I_s,\qquad d_j=\sqrt{1-\frac{j-1}{4t-2}},\qquad
B_{j,j+1}=-2uu^\top .
$$

We have $3/4<d_t^2\le d_j^2\le1$. The diagonal part has norm one and the block shift has norm at most two. In fact $\|B\|<3$. Equality would require a unit vector attaining norm one under the diagonal part, hence supported on the first block, where the shift vanishes.

**Orthogonal completion.** Take an invertible factor $C$ satisfying

$$
CC^\top=(I_m-BB^\top/9)/12,\qquad
Y=[\,B/3\mid C\mid\cdots\mid C\,]\in\mathbb R^{m\times13m},
$$

with twelve copies of $C$. The strict norm bound makes the factorization possible. Then $YY^\top=I_m$ and $\|C\|\le1/\sqrt{12}$.

Choose a unit vector $h\in\ker Y$ with every entry nonzero. For an explicit choice let $r=-C^{-1}B\mathbf1_m/3$ and $a=1+\|r\|_\infty$. Normalize the concatenation of $\mathbf1_m$, $r-11a\mathbf1_m$, and eleven copies of $a\mathbf1_m$. Its last twelve blocks sum to $r$ and no coordinate vanishes.

Define

$$
\varepsilon=\frac1{1000t^2 4^t},\qquad
\widehat Y=[Y\mid0],\qquad
w=(\varepsilon h,\sqrt{1-\varepsilon^2})\in\mathbb R^L.
$$

The rows of $\widehat Y$ and $w^\top$ are orthonormal. Complete them to an orthogonal matrix of order $L$ and let $Z$ consist of the remaining $D$ rows. Write $y_i,z_i$ for column $i$ of $\widehat Y,Z$, respectively.

**Two groups sharing a plane.** Decompose $\mathbb R^k$ as an orthogonal direct sum of two cores $E_g$ of dimension $m$, four auxiliary spaces $G_{ga}$ of dimension $D$ and one plane $W$, where $g,a\in\{1,2\}$. With $e_1,e_2$ an orthonormal basis of $W$, use the two bases

$$
(v_{11},v_{12})=(e_1,e_2),\qquad
(v_{21},v_{22})=((e_1+e_2)/\sqrt2,(e_1-e_2)/\sqrt2).
$$

Form $F$ from the standard basis vectors of all four auxiliary spaces and the $4L$ **lifted columns**

$$
f_{gai}=(z_i)_{G_{ga}}+(y_i)_{E_g}+w_i v_{ga},\qquad 1\le i\le L.
$$

Here the subscripts indicate embeddings into the specified summands. Each lifted column has norm one by orthogonal completion. For each pair $(g,a)$ all cross terms in the sum of outer products vanish since $Z\widehat Y^\top=0$, $Zw=0$ and $\widehat Yw=0$. Each auxiliary space receives the identity twice, once from its basis and once from $Z$. Each core receives two identities from $\widehat Y$, and the plane receives one from each of its two bases. Consequently

$$
FF^\top=2I_k,\qquad k=4D+2m+2,\qquad n=4D+4L=2k.
$$

Set $Q=F^\top/\sqrt2$. Its columns are orthonormal and every row has squared norm $1/2$.

## 3. Why arbitrary ties cannot avoid the triangular block

Work with $F$ since uniform scaling preserves pivot order. For each group $g$, call $i=L$ special and $i<L$ ordinary. The special columns have zero core component. Each ordinary label has two copies indexed by $a$. Labels $1,\dots,m$ correspond to $B/3$ and the rest to the copies of $C$.

**A group must exhaust its auxiliary basis first.** Consider the first lifted column ever selected, and let $g$ be the other group. For every pair from different groups,

$$
|\langle f_{1ai},f_{2bj}\rangle|=|w_i w_j|/\sqrt2>0 .
$$

From this step onward, all lifted columns of group $g$ have residual norm strictly below one. Until its first lifted column enters, every unselected auxiliary basis vector of this group is orthogonal to all previous pivots, so its residual norm is one. Thus the group must first exhaust both of its auxiliary bases. A lifted column from the group must eventually enter because the pivots must span $E_g$.

Fix this group for the rest of the proof. Its auxiliary components can now be removed exactly. Every column outside this group, and every special column, projects to zero on $E_g$.

**Forced block order.** Suppose all earlier blocks have supplied one copy of every label, the current block $j$ has supplied a proper subset $S$ of its labels, and no other ordinary column of the group has entered. This includes the initial empty selection. The projection of the selected span onto $E_g$ consists of the complete earlier coordinate blocks and the axes in $S$ of block $j$. This follows inductively from the upper block bidiagonal form and the nonzero diagonal blocks.

Each missing label of block $j$ has residual norm at least $d_j/3$ by its component along a new coordinate axis. Compare the remaining candidates within the group.

- **Later blocks.** For $\ell>j$, the squared core norm is $(d_\ell^2+4/s)/9$, since $\|2uu^\top e_i\|^2=4/s$ for any coordinate vector in a block. Removing the auxiliary component gives a squared residual at most $(d_{j+1}^2+4/s)/9+\varepsilon^2$.
- **Columns of the completion.** Their squared residuals are at most $1/12+\varepsilon^2$.
- **Duplicate labels.** Subtract the already selected copy and remove the auxiliary components. The residual is at most $2\varepsilon<d_j/3$.

Both squared residual bounds lie strictly below $d_j^2/9$ because

$$
\frac{d_j^2-d_{j+1}^2-4/s}{9}
=\frac1{36t(2t-1)}>\varepsilon^2,\qquad
\frac{d_t^2}{9}-\frac1{12}=\frac1{36(2t-1)}>\varepsilon^2 .
$$

The first identity is used only for $j<t$. Hence the next ordinary pivot from this group must supply a missing label of block $j$. Other pivots may interleave, but while a label is missing the selected span cannot be full. Induction forces one copy of each of the first $m$ labels in the first $m$ ordinary selections from group $g$.

## 4. Excluding later repairs and proving the bound

**Residual floor.** If $P$ projects onto a selected span of rank $r<k$, taking the trace gives

$$
\sum_{i=1}^{2k}\|(I-P)F(:,i)\|^2=2(k-r)\ge2.
$$

Every legal pivot therefore has residual norm at least $1/\sqrt{k}$.

**No further ordinary column of this group can enter.** Write $B=D_0+N$ for its block diagonal and strictly upper parts. Since $\|D_0^{-1}\|<2$, $\|N\|\le2$ and $(D_0^{-1}N)^t=0$, the finite geometric series gives

$$
\|B^{-1}\|\le2\sum_{\ell=0}^{t-1}4^\ell<4^t .
$$

Sort the selected ordinary columns of group $g$ by label and remove their auxiliary components. Their core matrix is $B/3$. Their plane components form a matrix $V$ with $\|V\|\le\|V\|_F\le\varepsilon$, since their labels are distinct and $\|h\|=1$.

For any remaining ordinary column of this group, its core component $y$ has norm at most one. Use coefficients $c=3B^{-1}y$ to cancel that component, then remove auxiliary components using the selected basis vectors. The residual norm is at most

$$
\varepsilon+\|V\|\|c\|\le \varepsilon(1+3\cdot4^t)
\le\frac1{250t^2}<\frac1{\sqrt{800t^2+2}}.
$$

Residuals can only decrease as the selected span grows. The residual floor now excludes all remaining ordinary columns of this group.

**Witness.** Take $x$ supported on $E_g$ with blocks $a_ju$, where

$$
a_1=1/d_1,\qquad a_j=2a_{j-1}/d_j\quad(2\le j\le t).
$$

Then $B^\top x_{E_g}=(u,0,\ldots,0)$ and $\|x\|\ge a_t\ge2^{t-1}$. Exactly the $m$ prescribed columns contribute on this core, so

$$
\|Q(I,:)x\|=\frac{\|B^\top x_{E_g}\|}{3\sqrt2}=\frac1{3\sqrt2}.
$$

The residual floor ensures invertibility. Thus $\gamma(Q,I)\ge\|x\|/\|Q(I,:)x\|\ge3\sqrt2\,2^{t-1}$. The witness group may depend on the path. The input matrix was fixed before any pivot was chosen. This proves the stated all-path bound.

## 5. Growth at fixed aspect ratio

For completeness we specialize the diagonal scaling and determinant argument described in the Evidence Press manuscript to $\mu=1$ and $n=2k$. This upper bound is independent of the construction.

**Proposition.** For any such input and legal path,

$$
\gamma(Q,I)\le\sqrt{k+1}\exp(2\sqrt{k}+1/2).
$$

Let $R$ be the upper triangular factor of $Q(I,:)^\top$ in pivot order, with positive diagonal, and put $p_i=R_{ii}^2$. The sequence is nonincreasing and $p_1=1/2$. Before pivot $i$, squared residuals sum to $k-i+1$ over $2k-i+1$ remaining columns. Averaging and comparing each future pivot column with the current maximum gives

$$
p_i\ge\frac{k-i+1}{2k-i+1},\qquad
\sum_{\ell=i}^{j-1}R_{\ell j}^2\le p_i-p_j\quad(i<j).
$$

Set $b_1=1$ and $b_{i+1}/b_i=\exp(1/(2\sqrt{k-i}))$. The matrix $T=\mathrm{diag}(b_i/\sqrt{p_i})\,R\,\mathrm{diag}(1/b_i)$ has unit diagonal. For fixed $j$, multiply the tail inequalities above by the increments of the increasing weights $b_i^2/p_i$ (starting at zero) and sum. Dividing by $b_j^2$ and summing over $j$ gives

$$
E:=\|T-I\|_F^2
\le\sum_{i<j}(b_i/b_j)^2\frac{p_i-p_{i+1}}{p_i}
\le\sum_{i=1}^{k-1}\sqrt{k-i}\log\frac{p_i}{p_{i+1}} .
$$

Indeed, $\sum_{j>i}(b_i/b_j)^2\le\sum_{a\ge1}\exp(-a/\sqrt{k-i})\le\sqrt{k-i}$. The partial sums of the logarithms satisfy $\log(p_1/p_{r+1})\le\log(k/(k-r))$. Summation by parts with decreasing weights $\sqrt{k-i}$ now yields

$$
E\le\sum_{i=1}^{k-1}\sqrt{k-i}\log\frac{k-i+1}{k-i}
\le\sum_{a=1}^{k-1}a^{-1/2}\le2\sqrt k.
$$

The singular values of $T$ have product one and sum of squares $k+E$. Applying $\log z\le z-1$ to their squares except for the smallest gives $\log\|T^{-1}\|\le(E+1)/2$. Since $b_k\le e^{\sqrt k}$ and $p_k\ge1/(k+1)$, the inequality $\|R^{-1}\|\le b_k\|T^{-1}\|/\sqrt{p_k}$ proves the proposition.

**All sufficiently large dimensions.** Given $k$, choose $t=\lfloor\sqrt{(k-2)/800}\rfloor$. Pad the matrix in Theorem 1 to $k$ columns by taking a direct sum with copies of $(1,1)^\top/\sqrt2$. This preserves coherence one and aspect ratio two. Every global legal path restricts to a legal path in the original summand, because selections in orthogonal summands do not change its residuals. Permuting the selected rows gives a block diagonal matrix. Its inverse norm dominates that of the original summand. Consequently even with optimal tie-breaking the worst-case logarithmic growth is

$$
\sup_{Q\in\mathbb R^{2k\times k},\ Q^\top Q=I_k,\ \mu(Q)=1}
\ \min_{I\ \mathrm{legal}}\log\gamma(Q,I)=\Theta(\sqrt k).
$$

The optimal leading constant at this fixed aspect ratio remains undetermined by these bounds.

## 6. Reproduction and limitations

At $t=20$ we have $s=320$, $m=6400$, $k=320002$ and $n=640004$. The ratio to the benchmark satisfies

$$
\frac{\gamma(Q,I)^2}{k(n-k+1)}
\ge\frac{18\cdot4^{19}}{320002\cdot320003}
=\frac{4\,947\,802\,324\,992}{102\,401\,600\,006}>36.
$$

Taking square roots gives a lower bound of approximately 6.9511 times the benchmark. This comparison uses integer arithmetic without materializing the large matrix.

Run the following commands from this directory with Python 3.10 or newer. Only the two dense tests need NumPy. The larger test may require more than 1 GB of free memory.

```sh
python qrcp_check.py --exact-only --t 1 2 17 20 40 80
python qrcp_check.py --dense 1
python qrcp_check.py --dense 2
```

The first command uses rational arithmetic for the block gaps, duplicate and completion margins, and the post-selection bound. The dense checks form the matrix and use unpivoted QR for two prescribed orderings, one starting with auxiliary columns and one with lifted columns. In the resulting coordinates, squared suffix norms test the pivot inequality against all columns at each step. The table reports maximum absolute errors for one run with Python 3.12.16 and NumPy 2.3.5. Pivot comparisons use the unscaled $F$ and the larger error across the two paths.

| Parameter | Rank | Orthogonality | Squared row norm | Squared pivot residual |
|---:|---:|---:|---:|---:|
| 1 | 802 | 3.331e-15 | 3.164e-15 | 1.643e-14 |
| 2 | 3202 | 3.331e-15 | 3.830e-15 | 3.020e-14 |

Cross-group inner products can be extremely small. Floating-point arithmetic can erase the strict comparisons in Section 3. The tests do not enumerate all paths, and the theorem gives no guarantee for rounding, noisy data or tolerance-based pivoting.

**Provenance.** This English version follows the Chinese research note dated 18 December 2026. AI assisted with the construction, argument and checks. Independent review is particularly welcome on the pivot-order induction and the exclusion of additional ordinary columns.
