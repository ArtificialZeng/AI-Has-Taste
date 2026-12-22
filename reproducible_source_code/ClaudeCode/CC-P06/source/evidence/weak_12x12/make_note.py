"""Rebuild the illustrated English supplement with ReportLab. Run in this directory."""

import os
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from verify import read, solve, signature, lengths

source = "https://github.com/ArtificialZeng/AI-Has-Taste/tree/6a8a544a687a06fa89358c4e86a05cce4b5e0bf6/reproducible_source_code/ClaudeCode/CC-P06/source/evidence/weak_12x12"
# Pin PDF metadata to the calculation date for reproducible builds.
os.environ["SOURCE_DATE_EPOCH"] = "1797609600"
doc = canvas.Canvas("weak-solutions.pdf", pagesize=(612, 792), invariant=1)
doc.setCreator("CC-P06 supplement / ReportLab")
doc.setTitle("Weak solutions of fully clued 12 x 12 Slitherlink diagrams")
doc.setAuthor("Zijian Zeng")
doc.setSubject("A counterexample and a computer-assisted census, supplement to CC-P06")
ink, teal, gray, rule = "#152C3E", "#006458", "#475D6B", "#B5C5CB"
left, right = 49, 563


def label(x, y, s, font="Helvetica", size=10, color=ink, align="left"):
    doc.setFillColor(HexColor(color))
    doc.setFont(font, size)
    {
        "left": doc.drawString,
        "right": doc.drawRightString,
        "mid": doc.drawCentredString,
    }[align](x, y, s)


def line(y, weight=0.55, color=rule):
    doc.setStrokeColor(HexColor(color))
    doc.setLineWidth(weight)
    doc.line(left, y, right, y)


def paragraph(y, s, size=11.6, lead=15.1):
    p = Paragraph(
        s,
        ParagraphStyle(
            "text",
            fontName="Times-Roman",
            fontSize=size,
            leading=lead,
            textColor=HexColor(ink),
        ),
    )
    _, height = p.wrap(right - left, 800)
    p.drawOn(doc, left, y - height)
    return y - height


def heading(y, s):
    label(left, y, s, "Times-Bold", 15, teal)


def page(n, title):
    label(
        left,
        752,
        "CC-P06    /    SLITHERLINK                                     SUPPLEMENT",
        "Helvetica-Bold",
        8.6,
        teal,
    )
    label(
        right,
        752,
        "Zijian Zeng     /     18 December 2026",
        "Helvetica",
        9,
        gray,
        "right",
    )
    line(741, 1, teal)
    label(left, 708, title, "Times-Bold", 23)
    line(50)
    label(
        left,
        33,
        "TAOCP  4B     /     7.2.2.1, exercises 411 and 412",
        "Helvetica",
        8.6,
        gray,
    )
    label(right, 33, f"{n}   /   3", "Helvetica-Bold", 9, teal, "right")
    label(315, 33, "Source code, data and logs on GitHub", "Helvetica-Bold", 8.6, teal)
    doc.linkURL(source, (313, 29, 495, 44), relative=0, thickness=0)
    doc.bookmarkPage(str(n))
    doc.addOutlineEntry(title, str(n))


def cycles(edges):
    adj = {}
    for u, v in sorted(edges):
        adj.setdefault(u, []).append(v)
        adj.setdefault(v, []).append(u)
    paths = []
    while adj:
        v = min(adj)
        path = []
        while v in adj:
            path.append(v)
            adjv = adj.pop(v)
            v = next((w for w in adjv if w in adj), path[0])
        assert path[0] in adjv
        paths.append(path)
    return sorted(paths, key=len)


board = read("examples/example-12-5-4.txt")
solutions = dict(solve(board))
assert len(solutions) == 5
assert (
    sorted(lengths(e) for e in solutions.values())
    == [(8, 8, 26, 30, 76)] + [(148,)] * 4
)


def diagram(cx, top, seed):
    dx = 11.45
    x = cx - 6 * dx
    edges = solutions.get(seed, ())
    doc.setStrokeColor(HexColor("#C0CCD1"))
    doc.setLineWidth(0.35)
    for t in range(13):
        doc.line(x, top - t * dx, x + 12 * dx, top - t * dx)
        doc.line(x + t * dx, top, x + t * dx, top - 12 * dx)
    for i, row in enumerate(board):
        for j, z in enumerate(row):
            label(
                x + (j + 0.5) * dx,
                top - (i + 0.5) * dx - 2.55,
                str(z),
                "Helvetica",
                7.35,
                gray if edges else ink,
                "mid",
            )
    if edges:
        assert signature(edges, 12, 12) == board
        ps = cycles(edges)
        assert tuple(map(len, ps)) == lengths(edges)
        colors = (
            [teal]
            if len(ps) == 1
            else ["#985209", "#8D3072", "#3856A0", "#00765E", "#183446"]
        )
        doc.setLineJoin(1)
        for col, points in zip(colors, ps):
            doc.setStrokeColor(HexColor(col))
            doc.setLineWidth(1.72)
            p = doc.beginPath()
            for t, (i, j) in enumerate(points):
                (p.moveTo if t == 0 else p.lineTo)(x + j * dx, top - i * dx)
            p.close()
            doc.drawPath(p)
        label(cx, top - 154, seed, "Courier-Bold", 10.7, ink, "mid")
        info = "One cycle of length 148" if len(ps) == 1 else "8 + 8 + 26 + 30 + 76"
    else:
        label(cx, top - 154, "Clue array", "Helvetica-Bold", 10.1, ink, "mid")
        info = "12 rows of 12 cells"
    label(cx, top - 167, info, "Helvetica", 9, teal, "mid")


page(1, "Five weak solutions on a 12 × 12 grid")
y = paragraph(
    691,
    "Among fully clued 12 × 12 diagrams, only one up to symmetry admits more than four <i>strong</i> solutions [1]. Does uniqueness persist for <i>weak</i> solutions? <b>No.</b> The diagram below has exactly five weak solutions, four of them strong.",
)
y = paragraph(
    y - 8,
    "A weak solution selects the indicated number of sides of each cell and has degree zero or two at every vertex. It is strong if the selected edges form a single cycle. The binary words give the top edges from left to right, with 1 for a selected edge. The five cycles in the disconnected solution are drawn in separate colors.",
)
print("intro ends", y)
for t, seed in enumerate([None] + list(solutions)):
    diagram([126, 306, 486][t % 3], 578 - (t // 3) * 189, seed)
heading(196, "A check with only 4,096 trials")
y = paragraph(
    185,
    "Fix the 12 top edges. At each vertex in the current row, count the selected edges to its left, to its right and above it. For counts 0, 1, 2 the edge below must be 0, 1, 0, respectively. Reject a count of 3. Subtract the top and both vertical sides from the clue to obtain the lower edge of each cell. Reject any value outside {0, 1}. At the bottom boundary check every degree directly.",
)
y = paragraph(
    y - 7,
    "Exactly the five words shown above survive. Each solution uses 148 edges. Verify the count with the Python standard library by running this command in the supplement directory.",
)
print("page 1 ends", y)
label(
    left,
    64,
    "python3 verify.py examples/example-12-5-4.txt",
    "Courier-Bold",
    10.4,
    teal,
)
doc.showPage()

page(2, "Counting diagrams up to symmetry")
y = paragraph(
    691,
    "Let <i>W</i> be the number of weak solutions and <i>S</i> the number of strong solutions, so the latter are included in the former. We consider all 12 × 12 arrays with one clue from {0, 1, 2, 3} in every cell. Two arrays are equivalent if a rotation or reflection carries one to the other. Each entry counts equivalence classes with the indicated values of <i>W</i> and <i>S</i>. The table covers all <i>W</i> greater than four.",
)
print("table intro", y)
counts = {}
for row in Path("logs/audit.log").read_text().splitlines():
    w, s, n, k = map(int, row.split())
    counts[w, s] = k
assert sum(counts.values()) == 10828714
assert sum(v for (w, s), v in counts.items() if s) == 22180
line(613, 1, teal)
positions = [133, 228, 308, 374, 427, 476, 518, 558]
for i, item in enumerate(["Weak (W)", "S = 0", "1", "2", "3", "4", "5", "6"]):
    label(positions[i], 596, item, "Helvetica-Bold", 10, teal, "right")
line(588)
for i, w in enumerate(range(5, 10)):
    y = 572 - i * 21
    label(positions[0], y, str(w), "Helvetica-Bold", 10.5, ink, "right")
    for s in range(7):
        k = counts.get((w, s), 0)
        label(
            positions[s + 1],
            y,
            f"{k:,}",
            "Helvetica-Bold" if (w, s) in [(5, 4), (6, 6)] else "Helvetica",
            10.5,
            teal if (w, s) in [(5, 4), (6, 6)] else ink if k else gray,
            "right",
        )
line(478, 1, teal)
y = paragraph(
    464,
    "Among <b>10,828,714</b> classes, <b>22,180</b> have at least one single loop. Of these, 17,768 have five weak solutions and 4,412 have six. The example on page 1 is one of 54 classes with four strong solutions and five weak ones. Just one class has more than four strong solutions. None of the diagrams with seven or more weak solutions admits a single loop.",
)
print("table ends", y)
heading(382, "From edge differences to a finite list")
y = paragraph(
    369,
    "<b>1. Encode a difference by its top row.</b> For a fixed diagram the symmetric difference of two weak solutions is even at every vertex and around every cell [2]. Propagate the top row as on page 1, using parity also at cells. This determines the whole mask linearly over the two-element field. Check the bottom boundary as well.",
)
y = paragraph(
    y - 10,
    "<b>2. Normalize a family.</b> For any <i>k</i> distinct solutions, take the bitwise exclusive-or (XOR) of each top word with one chosen word. The resulting set contains zero. Changing the reference translates the whole set by XOR with a member. Reflection left to right reverses each word. Keep the lexicographically least sorted set under these operations.",
)
y = paragraph(
    y - 10,
    "<b>3. Extend by one word.</b> Start with {0}. At each step add a distinct word and require all one-word deletions to be feasible. This is complete. Take any realizable family, normalize a deletion and apply the same translation and reflection to the omitted word. Adding that word back recovers a representative of the original family.",
)
y = paragraph(
    y - 10,
    "<b>4. Test feasibility.</b> A SAT variable for each edge describes a reference solution. For each word, XOR the reference with its difference mask and require vertex degrees 0 or 2. If a mask flips <i>r</i> sides of a cell, its count is unchanged exactly when <i>r</i>/2 of these sides were selected. Enforce this equality and the clue bound. These local tests are necessary and sufficient for a family of weak solutions.",
)
y = paragraph(
    y - 10,
    "For sizes 5 through 10 the numbers of feasible representatives are <b>1,029, 718, 279, 72, 8, 0</b>. Any larger family would contain ten members. Thus nine is the maximum, attained by 60 classes.",
)
print("page 2 ends", y)
doc.showPage()

page(3, "Two ways to count the same arrays")
heading(676, "Direct enumeration of extensions")
y = paragraph(
    664,
    "For each five-element family, tabulate all allowed patterns on the incident edges of every vertex and cell, including the boundary restrictions. Propagate any forced edge values. Reject empty tables and branch on both values of the next undecided edge. Every complete assignment gives a reference solution, its clue array and five marked solutions.",
)
y = paragraph(
    y - 9,
    "Every possible additional solution gives a six-element family. To recover all extensions, take every feasible six-element representative in both directions, choose each possible reference and omit each other member in turn. Index the omitted word by the five remaining words. Test the distinct candidates on the actual edges. A union-find calculation counts the single cycles.",
)
y = paragraph(
    y - 9,
    "A nonzero XOR translation pairs words, so it cannot preserve a set of five. The reference is therefore unique for a chosen translation representative. Give weight two to a family whose reversal is in a different translation class, and one otherwise. A diagram with <i>W</i> weak solutions now occurs once for each five-element subset. Divide by the binomial coefficient C(<i>W</i>, 5).",
)
y = paragraph(
    y - 9,
    "For symmetry classes, also weight each array by the number of its stabilizing square symmetries divided by eight. The orbit-stabilizer theorem gives total weight one to every orbit.",
)
print("direct ends", y)
heading(y - 26, "A check by binomial inversion")
y = paragraph(
    y - 38,
    "For each <i>k</i> from five to nine, count marked subsets of size <i>k</i> directly. Visit both reversal classes when distinct. Divide by the number of XOR translations preserving the family. Trace cycles to test connectedness. For the symmetry count retain only the lexicographically least clue array of each orbit, keeping all its marked subsets.",
)
y = paragraph(
    y - 9,
    "If <i>N</i>(<i>W</i>, <i>S</i>) counts diagrams in a given bin, its contribution to the count of marked <i>k</i>-subsets with exactly <i>s</i> strong solutions is",
)
label(
    306,
    y - 20,
    "N(W, S)  ×  C(S, s)  ×  C(W - S, k - s).",
    "Times-Italic",
    13,
    ink,
    "mid",
)
y = paragraph(
    y - 32,
    "When <i>W</i> = <i>k</i> the multiplier is one for <i>S</i> = <i>s</i> and zero otherwise. Subtract the contributions from larger families in descending order of <i>k</i>. This recovers all 14 nonempty bins, matching the direct count both before and after identifying symmetries. Weighting the labelled counts by <i>S</i> gives 226,536 single loops, in agreement with the earlier search [1].",
)
heading(y - 26, "Evidence and limitations")
y = paragraph(
    y - 38,
    "The two counts share the SAT search for families and the local pattern enumerator. No SAT proof certificates were saved. This computer-assisted census has not been externally peer reviewed. The example on page 1 was also checked by a separate SAT encoding of all 312 edges. OpenAI Codex produced the computations and this supplement under the author’s direction.",
    11.2,
    14.1,
)
print("page 3 body ends", y)
label(
    left,
    96,
    "[1]  Z. Zeng, A fully clued Slitherlink diagram with exactly five solutions, Proposition 4, revised 18 December 2026.",
    "Times-Roman",
    9.85,
    gray,
)
label(
    left,
    78,
    "[2]  N. Beluhov, Slitherlink Signatures, arXiv:2308.08798 (2023). Grid dimensions here count cells.",
    "Times-Roman",
    9.85,
    gray,
)
doc.linkURL(
    "https://arxiv.org/abs/2308.08798", (49, 76, 461, 90), relative=0, thickness=0
)
doc.linkURL(
    source.split("/source/evidence/")[0], (49, 94, 530, 106), relative=0, thickness=0
)
doc.showPage()
doc.save()
