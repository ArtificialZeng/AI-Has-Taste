# Two colors for families of five-sets

[English](README.md) · [简体中文](README.zh-CN.md) · [Discrete mathematics](../../README.md) · [All 103 records](https://github.com/ArtificialZeng/ArtificialZeng/blob/main/research/README.md)

Can 37 distinct five-sets always be colored so that each sees both colors? The general question remains open. Read the balanced and overlap cases first, then follow the restrictions on a smallest counterexample. The order-24 certificate depends on a local table.

**Research drafts.** The files preserve the authors’ arguments and computational checks. The archive adds no independent verification, peer review or priority claim.

**Jump to record**　[039](#r039) · [040](#r040) · [041](#r041) · [042](#r042) · [043](#r043) · [044](#r044) · [045](#r045) · [046](#r046) · [047](#r047) · [048](#r048) · [049](#r049) · [050](#r050) · [051](#r051)

### Files and data

**Five**　[PDF](Five.pdf) · [Interactive HTML](https://github.com/ArtificialZeng/AI-Has-Taste/raw/refs/heads/main/studies/FiveSets/Five.html) · [Five-proof.zip](https://github.com/ArtificialZeng/AI-Has-Taste/raw/refs/heads/main/studies/FiveSets/Five-proof.zip) · [Figure](Five-EN.png)

**Arms**　[PDF](Arms.pdf) · [Interactive HTML](https://github.com/ArtificialZeng/AI-Has-Taste/raw/refs/heads/main/studies/FiveSets/Arms.html) · [Arms-proof.zip (2.6 MB)](https://github.com/ArtificialZeng/AI-Has-Taste/raw/refs/heads/main/studies/FiveSets/Arms-proof.zip) · [Figure](Arms-EN.png)

**Survival**　[PDF](Survival.pdf) · [Interactive HTML](https://github.com/ArtificialZeng/AI-Has-Taste/raw/refs/heads/main/studies/FiveSets/Survival.html) · [Survival-proof.zip (3.7 MB)](https://github.com/ArtificialZeng/AI-Has-Taste/raw/refs/heads/main/studies/FiveSets/Survival-proof.zip)

**Order25**　[PDF](Order25.pdf) · [Order25-proof.zip (7.8 MB)](https://github.com/ArtificialZeng/AI-Has-Taste/raw/refs/heads/main/studies/FiveSets/Order25-proof.zip)

[Illustrated overlap argument in Chinese](37份名单-中文证明导读.md)

**Order 24**　[Intermediate analysis](case-049/gemglobal24.py) · [Local inputs and certificate](case-049/) · [Integer verifier](case-049/verify24.py)

**Order 23**　[Six exclusions](case-050/) · [Branch B](case-051/)

Save the HTML file and open it in a browser. GitHub’s file view shows the source.

## Findings and limits

<a id="r039"></a>

### 039 · Balanced partitions of 18 people

For any 38 five-sets on 18 people, at least 134 unordered equal splits meet every set on both sides. The corresponding guarantees are 9 for 52 sets on 14 and 54 for 43 sets on 16.

**Scope**　The guarantees depend on the number of people.

<a id="r040"></a>

### 040 · At most one shared person

Any 43 five-sets with pairwise intersection at most one admit a two-coloring that avoids monochromatic sets.

**Scope**　The teams may differ in size. Sharpness at 44 is open.

<a id="r041"></a>

### 041 · A repeated triple is necessary

If no triple belongs to two sets, at most 37 five-sets always admit a valid coloring.

**Scope**　A repeated triple alone does not imply failure.

<a id="r042"></a>

### 042 · One exceptional intersection

With only one pair of sets sharing three or four people, a coloring exists on at most 24 people or when every pair of people occurs together.

**Scope**　The implication for two exceptional pairs applies to a minimum-order counterexample.

<a id="r043"></a>

### 043 · Every pair appears once or twice

For 37 five-sets, a valid coloring exists if every pair of people occurs together once or twice.

**Scope**　The condition allows four-person intersections. Cases with 38 sets have separate restrictions.

<a id="r044"></a>

### 044 · A score for large intersections

Count one point for an intersection of three and two for four. A score up to six suffices on at most 24 people and up to twelve on at most 21.

**Scope**　The thresholds are sufficient. Larger scores can still allow a coloring.

<a id="r045"></a>

### 045 · A first upper bound on counterexample size

The initial argument bounds a smallest counterexample by 25 people. Some pair must occur together at least three times, and at least three pairs of sets must share three or more people.

**Scope**　Later records narrow the size further. No example was constructed.

<a id="r046"></a>

### 046 · The pair-covered case on 25 people

Any 37 distinct five-sets covering every pair of 25 people admit a valid two-coloring.

**Scope**　The argument uses two programs sharing a certificate. It imposes no balance requirement.

<a id="r047"></a>

### 047 · After excluding order 25

The remaining necessary range is 19–24 people. At order 24, the maximum degree is at most 14, the maximum pair count is three and the overlap score is at least seven.

**Scope**　This stage uses the published 36-set result and two computational drafts.

<a id="r048"></a>

### 048 · An intermediate bound at order 24

Grouping sets by their number of degree-six members reduced the reported repeated-pair bound from 141 to 135.

**Scope**　The stage assumes pair counts from one to three and degree at most 14. It left the branch open.

[gemglobal24.py](case-049/gemglobal24.py)

<a id="r049"></a>

### 049 · A conditional certificate at order 24

The reported expectation bound is 3,674,958,860 / 3,700,000,000. If the local upper-bound table holds, the minimum-order range narrows to 19–23.

**Scope**　The verifier takes a local table as input. The result remains conditional on that table.

[Supporting files](case-049/) · [Chinese note](case-049/note.zh-CN.md)

<a id="r050"></a>

### 050 · Six exclusions at order 23

With maximum pair count three, the degree cap is 14. With maximum pair count four, it is 15 and the endpoints of each fourfold pair have degree sum at least 20.

**Scope**　Both branches remain possible under these necessary conditions.

[Supporting files](case-050/) · [Chinese note](case-050/note.zh-CN.md)

<a id="r051"></a>

### 051 · The fourfold pair in branch B

In the reported remaining branch B, exactly one pair occurs four times. Its two members both have degree 13 or both have degree 14, and the others have degrees 6–10.

**Scope**　Both patterns and branch A remain open. The general 37-set question is unresolved.

[Supporting files](case-051/) · [Chinese note](case-051/note.zh-CN.md)

---

[English](README.md) · [简体中文](README.zh-CN.md) · [Discrete mathematics](../../README.md) · [All 103 records](https://github.com/ArtificialZeng/ArtificialZeng/blob/main/research/README.md)
