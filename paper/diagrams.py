#!/usr/bin/env python3
"""Generate the TikZ diagrams and example tables used by main.tex.

Run from the repository root or from paper/:  python3 paper/diagrams.py
Reads   archived/paper/data/type_index.csv  (the 275 types, frozen archive)
Writes  paper/figures/*.tex

Everything is recomputed in exact rational arithmetic; the script also
re-derives the labeled counts 629 / 2045 / 3883 as a self-check.
"""
import csv
import itertools
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "figures"
INDEX = HERE.parent / "archived" / "paper" / "data" / "type_index.csv"

VARS = (1, 2, 3, 4)
PAIRS = list(itertools.combinations(VARS, 2))


def cond_sets(i, j):
    k, l = [v for v in VARS if v not in (i, j)]
    return [(), (k,), (l,), (k, l)]


# Statement order of the archive: pairs lexicographically, then conditioning
# sets ordered by sum of 2^(k-1).  Bit number = position in this list.
STATEMENTS = [(i, j, K) for (i, j) in PAIRS for K in cond_sets(i, j)]
BIT = {s: n for n, s in enumerate(STATEMENTS)}


def mask_of(stmts):
    return sum(1 << BIT[s] for s in stmts)


def stmts_of(mask):
    return [s for s in STATEMENTS if mask >> BIT[s] & 1]


def permute(mask, perm):
    """Relabel variable v as perm[v]."""
    out = 0
    for (i, j, K) in stmts_of(mask):
        a, b = sorted((perm[i], perm[j]))
        out |= 1 << BIT[(a, b, tuple(sorted(perm[k] for k in K)))]
    return out


PERMS = [dict(zip(VARS, p)) for p in itertools.permutations(VARS)]


def orbit(mask):
    return {permute(mask, p) for p in PERMS}


# ---------------------------------------------------------------- CI of a table
def ci_structure(w):
    """Exact CI structure of a table w[(x1,x2,x3,x4)] of nonnegative weights."""
    holds = []
    for (i, j, K) in STATEMENTS:
        ok = True
        for ctx in itertools.product((0, 1), repeat=len(K)):
            q = [[Fraction(0)] * 2 for _ in range(2)]
            for x, v in w.items():
                if all(x[k - 1] == c for k, c in zip(K, ctx)):
                    q[x[i - 1]][x[j - 1]] += v
            if q[0][0] * q[1][1] != q[0][1] * q[1][0]:
                ok = False
        if ok:
            holds.append((i, j, K))
    return holds


def label(s):
    i, j, K = s
    return f"({i}{j}|{''.join(map(str, K))})"


def tex_label(s):
    i, j, K = s
    return f"({i}{j}\\,|\\,{''.join(map(str, K)) or '\\emptyset'})"


# -------------------------------------------------------------------- drawing
POS = {1: (0.0, 1.0), 2: (1.0, 1.0), 3: (1.0, 0.0), 4: (0.0, 0.0)}
CENTRE = (0.5, 0.5)
DIAG_BRACE = (0.11, 0.89)   # part of a diagonal covered by its brace


def _unit(dx, dy):
    n = (dx * dx + dy * dy) ** 0.5
    return dx / n, dy / n


def diagram(mask, size=1.0, labels=False, lw=0.5, highlight=0):
    """TikZ code of the diagram of a CI structure (bit mask).

    Every picture has the same bounding box, so pictures align in a grid.
    Statements in the mask `highlight` are drawn in the colour `forced`.
    """
    present = set(stmts_of(mask | highlight))
    marked = set(stmts_of(highlight))

    def sty(*stmts):
        return f"[forced,line width={lw * 1.6}pt]" if all(x in marked for x in stmts) else ""

    pad = 0.42 if labels else 0.27
    g = [f"\\begin{{tikzpicture}}[x={size}cm,y={size}cm,line cap=round,line width={lw}pt]",
         f"\\useasboundingbox ({-pad},{-pad}) rectangle ({1 + pad},{1 + pad});"]
    gap = 0.085          # distance between parallel strokes
    tick = 0.17          # tick length
    amp = 0.085 * size ** 0.5                  # brace amplitude in cm
    for (i, j) in PAIRS:
        k, l = [v for v in VARS if v not in (i, j)]
        (x1, y1), (x2, y2) = POS[i], POS[j]
        ux, uy = _unit(x2 - x1, y2 - y1)
        nx, ny = -uy, ux                       # a normal of the pair's line
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        side = (i, j) not in ((1, 3), (2, 4))
        has0 = (i, j, ()) in present
        hk, hl = (i, j, (k,)) in present, (i, j, (l,)) in present
        hkl = (i, j, (k, l)) in present
        targets = [v for v, h in ((k, hk), (l, hl)) if h]
        if side:
            # normal points into the square; the brace goes outside
            if (CENTRE[0] - mx) * nx + (CENTRE[1] - my) * ny < 0:
                nx, ny = -nx, -ny
        else:
            # diagonal: the brace runs along the whole diagonal, always on
            # the side of the lower-numbered remaining dot (the upper
            # side); the normal points away from the brace
            brace_side = k
            bx_, by_ = POS[brace_side]
            if (bx_ - mx) * nx + (by_ - my) * ny > 0:
                nx, ny = -nx, -ny
        # line strokes, listed from the +normal side to the -normal side
        lines = (["tick"] if targets else []) + (["plain"] if has0 else [])
        offs = {t: (len(lines) - 1) / 2 * gap - n * gap for n, t in enumerate(lines)}
        sh = 0.07                                # keep strokes off the dots
        along = 0.5 if side else 0.72            # where ticks sit on the line
        for t in lines:
            o = offs[t]
            ax, ay = x1 + ux * sh + nx * o, y1 + uy * sh + ny * o
            bx, by = x2 - ux * sh + nx * o, y2 - uy * sh + ny * o
            mine = [(i, j, ())] if t == "plain" else [(i, j, (v,)) for v in targets]
            g.append(f"\\draw{sty(*mine)} ({ax:.3f},{ay:.3f})--({bx:.3f},{by:.3f});")
            if t == "tick":
                cx = x1 + (x2 - x1) * along + nx * o
                cy = y1 + (y2 - y1) * along + ny * o
                for v in targets:
                    s = 0.0
                    if side and len(targets) == 2:   # two ticks start apart
                        tx, ty = POS[v]
                        s = 0.07 if (tx - mx) * ux + (ty - my) * uy > 0 else -0.07
                    px, py = cx + ux * s, cy + uy * s
                    if side:
                        dx, dy = _unit(POS[v][0] - px, POS[v][1] - py)
                    else:                            # perpendicular, towards v
                        sg = 1 if (POS[v][0] - mx) * nx + (POS[v][1] - my) * ny > 0 else -1
                        dx, dy = sg * nx, sg * ny
                    g.append(f"\\draw{sty((i, j, (v,)))} ({px:.3f},{py:.3f})--({px + dx * tick:.3f},{py + dy * tick:.3f});")
        if hkl:
            # brace on the -normal side of all line strokes
            o = (min(offs.values()) - gap * 1.15) if offs else (-gap * 0.6 if side else 0.0)
            # the brace spans the pair; on a diagonal its point is moved
            # towards the lower-numbered dot so that the points of the two
            # diagonal braces do not meet in the centre
            t0, t1 = (0.12, 0.88) if side else DIAG_BRACE
            ax, ay = x1 + (x2 - x1) * t0 + nx * o, y1 + (y2 - y1) * t0 + ny * o
            bx, by = x1 + (x2 - x1) * t1 + nx * o, y1 + (y2 - y1) * t1 + ny * o
            # a tikz brace bulges to the left of its drawing direction;
            # the bulge must be on the -normal side
            if ux * (-ny) - uy * (-nx) > 0:
                p, q, aspect = (ax, ay), (bx, by), (0.5 if side else 0.3)
            else:
                p, q, aspect = (bx, by), (ax, ay), (0.5 if side else 0.7)
            g.append(
                "\\draw[%sdecorate,decoration={brace,amplitude=%.3fcm,aspect=%.1f}] (%.3f,%.3f)--(%.3f,%.3f);"
                % (sty((i, j, (k, l)))[1:-1] + ("," if sty((i, j, (k, l))) else ""),
                   amp, aspect, p[0], p[1], q[0], q[1]))
    for v, (x, y) in POS.items():
        g.append(f"\\fill ({x},{y}) circle[radius={0.045 * max(1.0, 1.25 / size):.3f}];")
        if labels:
            ox = -0.2 if x == 0 else 0.2
            oy = 0.14 if y == 1 else -0.14
            g.append(f"\\node[font=\\footnotesize] at ({x + ox:.2f},{y + oy:.2f}) {{{v}}};")
    g.append("\\end{tikzpicture}")
    return "\n".join(g)


def json_load(path):
    import json
    with open(path) as f:
        return json.load(f)


def write(name, text):
    OUT.mkdir(exist_ok=True)
    (OUT / name).write_text(text + "\n")
    print("wrote", name)


def grid(entries, cols=8, size=1.1):
    """entries: list of (caption, mask).  A tabular of small diagrams."""
    rows = []
    for r in range(0, len(entries), cols):
        chunk = entries[r:r + cols]
        pics = " & ".join(diagram(m, size=size) for _, m in chunk)
        caps = " & ".join(f"\\scriptsize {c}" for c, _ in chunk)
        rows.append(pics + " \\\\[-3pt]\n" + caps + " \\\\[3pt]")
    return ("\\setlength{\\tabcolsep}{1.5pt}\\begin{tabular}{" + "c" * cols + "}\n"
            + "\n".join(rows) + "\n\\end{tabular}")


# ------------------------------------------------------------------- examples
def chain_table():
    """X1 fair; each next variable copies the previous one with prob. 2/3."""
    w = {}
    for x in itertools.product((0, 1), repeat=4):
        w[x] = Fraction(2) ** sum(x[t] == x[t + 1] for t in range(3))
    return w


def copies_table():
    """X3 is an exact copy of X2; X1 and X4 depend on X2 and on each other."""
    w = {}
    for x in itertools.product((0, 1), repeat=4):
        x1, x2, x3, x4 = x
        s = x1 + x2
        w[x] = Fraction(0) if x2 != x3 else (
            Fraction(2 if x1 == x2 else 1) * Fraction((1, 2, 3)[s] if x4 else (3, 2, 1)[s]))
    return w


def switching_table():
    """Weak transitivity picks a different alternative for X4 = 0 and X4 = 1."""
    return {x: Fraction(3 if (x[3] == 0 and x[1] == x[2]) or (x[3] == 1 and x[0] == x[2]) else 1)
            for x in itertools.product((0, 1), repeat=4)}


def P(*texts):
    """Mask of statements written like '12|3'."""
    out = []
    for t in texts:
        pair, _, cond = t.partition("|")
        out.append((int(pair[0]), int(pair[1]), tuple(int(c) for c in cond)))
    return mask_of(out)


def rule_figure(premises, alternatives, arrow="\\Longrightarrow"):
    """premises => alternative 1 or alternative 2 ..., as centred pictures."""
    def pic(m, h=0):
        return "\\vcenter{\\hbox{" + diagram(m, size=1.3, labels=True, lw=0.6, highlight=h) + "}}"
    right = "\\ \\text{or}\\ ".join(pic(premises, a) for a in alternatives)
    return "$" + pic(premises) + "\\ " + arrow + "\\ " + right + "$"


def support_grid(cells, size=0.62):
    """4x4 picture of a table: rows x1x2, columns x3x4; `cells` maps the
    cells with positive weight to the text shown in them."""
    bits = list(itertools.product((0, 1), repeat=2))
    g = [f"\\begin{{tikzpicture}}[x={size}cm,y={size}cm,font=\\footnotesize]"]
    for r, (a, b) in enumerate(bits):
        g.append(f"\\node[anchor=east] at (-0.15,{3.5 - r}) {{{a}{b}}};")
        for c, (x3, x4) in enumerate(bits):
            if r == 0:
                g.append(f"\\node[anchor=south] at ({c + 0.5},4.1) {{{x3}{x4}}};")
            text = cells.get((a, b, x3, x4))
            if text is not None:
                g.append(f"\\fill[black!14] ({c},{3 - r}) rectangle ({c + 1},{4 - r});")
                g.append(f"\\node at ({c + 0.5},{3.5 - r}) {{{text}}};")
    g.append("\\draw[black!55,line width=0.3pt,step=1] (0,0) grid (4,4);")
    g.append("\\end{tikzpicture}")
    return "\n".join(g)


def weight_table(w):
    """4x4 LaTeX array: rows x1x2, columns x3x4."""
    bits = list(itertools.product((0, 1), repeat=2))
    head = " & ".join(f"{c}{d}" for c, d in bits)
    lines = ["\\begin{tabular}{c|cccc}",
             f"$x_1x_2\\backslash x_3x_4$ & {head} \\\\ \\hline"]
    for a, b in bits:
        lines.append(f"{a}{b} & " + " & ".join(str(w[(a, b, c, d)]) for c, d in bits) + " \\\\")
    lines.append("\\end{tabular}")
    return "\n".join(lines)


def main():
    rows = list(csv.DictReader(open(INDEX)))
    assert len(rows) == 275
    for r in rows:
        r["mask"] = int(r["canonical_mask"])
        r["n"] = int(r["n_elementary_cis"])
        r["pos"] = r["positive_representable"] == "True"
        r["gauss"] = r["gaussian_representable"] == "True"
        # decoding self-check against the archive's own labels
        mine = ",".join(f"{i}{j}|{''.join(map(str, K))}" for i, j, K in stmts_of(r["mask"]))
        theirs = r["ci_labels"].replace(" ", "").replace(";", ",")
        assert mine == theirs, (mine, theirs)
        assert r["mask"] == min(orbit(r["mask"]))

    gauss = [r for r in rows if r["gauss"]]
    pos = [r for r in rows if r["pos"] and not r["gauss"]]
    zero = [r for r in rows if not r["pos"]]
    assert (len(gauss), len(pos), len(zero)) == (53, 102, 120)
    labeled = [sum(len(orbit(r["mask"])) for r in grp) for grp in (gauss, pos, zero)]
    print("labeled structures:", labeled[0], labeled[0] + labeled[1], sum(labeled))
    assert (labeled[0], labeled[0] + labeled[1], sum(labeled)) == (629, 2045, 3883)

    # running numbers 1..275: Gaussian, other positive, zero-requiring;
    # inside each group by number of statements, then by mask
    number = {}
    n = 0
    for grp in (gauss, pos, zero):
        grp.sort(key=lambda r: (r["n"], r["mask"]))
        for r in grp:
            n += 1
            number[r["mask"]] = n
    # the reader-facing numbers 1..275 and the archive's stable identifiers
    with open(HERE / "data" / "type_numbers.csv", "w", newline="") as f:
        out = csv.writer(f)
        out.writerow(["number", "canonical_mask", "archive_type_id", "kind", "statements"])
        for kind, grp in (("regular Gaussian", gauss), ("positive binary", pos), ("needs zeros", zero)):
            for r in grp:
                out.writerow([number[r["mask"]], r["mask"], r["type_id"], kind,
                              " ".join(label(x) for x in stmts_of(r["mask"]))])

    def entries(grp):
        return [(str(number[r["mask"]]), r["mask"]) for r in grp]
    write("catalogue_gaussian.tex", grid(entries(gauss)))
    write("catalogue_positive_a.tex", grid(entries(pos[:56])))
    write("catalogue_positive_b.tex", grid(entries(pos[56:])))
    write("catalogue_zero_a.tex", grid(entries(zero[:64])))
    write("catalogue_zero_b.tex", grid(entries(zero[64:])))

    # ---- running example: the chain
    w = chain_table()
    S = ci_structure(w)
    m = mask_of(S)
    print("chain:", " ".join(map(label, S)), "| type", number[min(orbit(m))],
          "| labeled versions", len(orbit(m)))
    write("chain_table.tex", weight_table(w))
    write("chain_diagram.tex", diagram(m, size=2.0, labels=True, lw=0.7))
    write("chain_statements.tex", ",\\ ".join(tex_label(s) for s in S))
    # the same type for three orders of the chain
    orders = [(1, 2, 3, 4), (1, 2, 4, 3), (2, 1, 3, 4)]
    same_type = [permute(m, dict(zip(VARS, o))) for o in orders]
    assert len(set(same_type)) == 3
    write("chain_types.tex", "\\qquad ".join(
        diagram(x, size=1.4, labels=True) for x in same_type))

    # ---- legend: one glyph per picture
    legend = [
        ("$(12\\,|\\,\\emptyset)$", [(1, 2, ())]),
        ("$(12\\,|\\,3)$", [(1, 2, (3,))]),
        ("$(12\\,|\\,3)$, $(12\\,|\\,4)$", [(1, 2, (3,)), (1, 2, (4,))]),
        ("$(12\\,|\\,34)$", [(1, 2, (3, 4))]),
        ("$(12\\,|\\,\\emptyset)$, $(12\\,|\\,3)$", [(1, 2, ()), (1, 2, (3,))]),
        ("$(13\\,|\\,\\emptyset)$", [(1, 3, ())]),
        ("$(13\\,|\\,2)$", [(1, 3, (2,))]),
        ("$(13\\,|\\,24)$", [(1, 3, (2, 4))]),
    ]
    lines = []
    for r in range(0, len(legend), 4):
        chunk = legend[r:r + 4]
        lines.append(" & ".join(diagram(mask_of(s), size=1.5, labels=True, lw=0.6) for _, s in chunk)
                     + " \\\\[-2pt]\n"
                     + " & ".join(f"\\footnotesize {c}" for c, _ in chunk) + " \\\\[8pt]")
    write("legend.tex", "\\setlength{\\tabcolsep}{8pt}\\begin{tabular}{cccc}\n"
          + "\n".join(lines) + "\n\\end{tabular}")

    # ---- rules of Section 4, drawn for a, b, c, d = 1, 2, 3, 4
    write("rule_exchange.tex",
          "$\\vcenter{\\hbox{" + diagram(P("12|", "13|2"), size=1.3, labels=True, lw=0.6) + "}}"
          "\\ \\Longleftrightarrow\\ "
          "\\vcenter{\\hbox{" + diagram(P("13|", "12|3"), size=1.3, labels=True, lw=0.6) + "}}$")
    write("rule_intersection.tex", rule_figure(P("12|3", "13|2"), [P("12|", "13|")]))
    write("rule_weak_transitivity.tex", rule_figure(P("12|", "12|3"), [P("13|"), P("23|")]))

    # ---- switching: why weak transitivity cannot simply be conditioned
    w = switching_table()
    S = ci_structure(w)
    m = mask_of(S)
    r = next(r for r in rows if r["mask"] == min(orbit(m)))
    print("switching:", " ".join(map(label, S)), "| type", number[r["mask"]], "| positive?", r["pos"],
          "| sum", sum(w.values()))
    assert r["pos"] and all(v > 0 for v in w.values())
    assert {(1, 2, (4,)), (1, 2, (3, 4))} <= set(S)
    assert not {(1, 3, (4,)), (2, 3, (4,))} & set(S)
    write("switching_table.tex", weight_table(w))
    write("switching_statements.tex", ",\\ ".join(tex_label(s) for s in S))
    write("switching_diagram.tex", diagram(m, size=2.0, labels=True, lw=0.7))

    # ---- all rules of Table 2 as pictures, for a, b, c, d = 1, 2, 3, 4
    import rules as R
    assign = dict(zip("ABCD", VARS))
    chosen = [(1, R.INTERSECTION[0]), (1, R.INTERSECTION[1]), (2, R.WEAK_TRANSITIVITY[0]),
              (3, R.GUARDED[0]), (4, R.TWO_MISSING[4]), (5, R.FOUR_SETS[0]),
              (6, R.FOUR_CYCLE[2]), (7, R.THREE_MORE[0]), (8, R.THREE_MORE[1]),
              (9, R.THREE_MORE[2]), (10, R.RESIDUAL[0]), (11, R.SWITCHING[0]), (12, R.CYCLE[0])]

    def rule_row(rule, size):
        _, prem, alts = rule
        pm = R.instantiate(prem, assign)

        def pic(mm, h=0):
            return "\\vcenter{\\hbox{" + diagram(mm, size=size, labels=True, highlight=h) + "}}"
        new = [R.instantiate(a, assign) & ~pm for a in alts]
        assert all(new)
        return ("$" + pic(pm) + "\\Longrightarrow" +
                "\\,\\text{or}\\,".join(pic(pm, h) for h in new) + "$")
    for name, part in (("rules_a.tex", chosen[:7]), ("rules_b.tex", chosen[7:])):
        lines, last = [], None
        for n, rule in part:
            lines.append(("" if n == last else str(n)) + " & " + rule_row(rule, 0.95) + " \\\\[2pt]")
            last = n
        write(name, "\\setlength{\\tabcolsep}{6pt}\\begin{tabular}{@{}rl@{}}\n"
              + "\n".join(lines) + "\n\\end{tabular}")

    # ---- one picture per rule for the Supplement
    for n, rule in chosen:
        if n >= 3:
            write(f"supp_rule_{n}.tex", rule_row(rule, 1.0))

    # ---- supports (Section 5)
    w = copies_table()
    write("copies_support.tex", support_grid({x: str(v) for x, v in w.items() if v}))
    arch = json_load(INDEX.parent / "general_binary_ci4_rational_representations.json")
    t136 = next(t for t in arch["types"] if t["canonical_mask"] == 136)
    w = {tuple(int(ch) for ch in st): Fraction(v)
         for st, v in zip(arch["states"], t136["representation"]["weights"])}
    S = ci_structure(w)
    assert mask_of(S) == 136 == P("12|34", "13|24")
    r = next(r for r in rows if r["mask"] == 136)
    assert not r["pos"]
    print("five-cell example:", " ".join(map(label, S)), "| type", number[136])
    write("five_support.tex", support_grid({x: str(v) for x, v in w.items() if v}))
    write("five_diagram.tex", diagram(136, size=1.6, labels=True, lw=0.6))
    # a support on which (12|) and (14|) cannot hold together:
    # det(12|) + det(14|) = q (s + t) > 0 for positive weights p, q, r, s, t
    cells = {(0, 0, 0, 1): "p", (0, 0, 1, 0): "q", (0, 1, 1, 0): "r", (1, 0, 0, 1): "s", (1, 1, 0, 0): "t"}
    import random
    for _ in range(200):
        val = {k: Fraction(random.randint(1, 50)) for k in "pqrst"}
        w = {x: val[cells[x]] if x in cells else Fraction(0)
             for x in itertools.product((0, 1), repeat=4)}

        def det(i, j):
            q = [[sum(v for x, v in w.items() if x[i - 1] == a and x[j - 1] == b) for b in (0, 1)]
                 for a in (0, 1)]
            return q[0][0] * q[1][1] - q[0][1] * q[1][0]
        assert det(1, 2) == (val["p"] + val["q"]) * val["t"] - val["r"] * val["s"]
        assert det(1, 4) == (val["q"] + val["r"]) * val["s"] - val["p"] * val["t"]
        assert det(1, 2) + det(1, 4) == val["q"] * (val["s"] + val["t"])
    write("hand_support.tex", support_grid({x: f"${v}$" for x, v in cells.items()}))

    # ---- Gaussian variables with singular covariance matrices allowed
    gg = set(json_load(HERE / "data" / "gaussian_general_2006.json")["masks"])
    landscape = json_load(INDEX.parent / "catalogue_landscape.json")["populations"]
    discrete = set(landscape["discrete"]["masks"])
    binary = {r["mask"] for r in rows}
    regular = {r["mask"] for r in gauss}
    singular = gg - regular

    def count(group):
        return (len(group), sum(len(orbit(x)) for x in group))
    assert regular <= gg and count(gg) == (80, 877) and count(discrete) == (1098, 18478)
    assert count(singular & binary) == (24, 238)
    assert count((singular & discrete) - binary) == (2, 7)
    assert count(singular - discrete) == (1, 3)
    assert not singular & {r["mask"] for r in pos}
    print("general Gaussian split:", count(regular), count(singular & binary),
          count((singular & discrete) - binary), count(singular - discrete))

    # ---- example needing zeros: X3 is a copy of X2
    w = copies_table()
    S = ci_structure(w)
    m = mask_of(S)
    r = next(r for r in rows if r["mask"] == min(orbit(m)))
    print("copies:", " ".join(map(label, S)), "| type", number[r["mask"]],
          "| positive?", r["pos"])
    assert not r["pos"]
    write("copies_table.tex", weight_table(w))
    write("copies_diagram.tex", diagram(m, size=2.0, labels=True, lw=0.7))
    write("copies_statements.tex", ",\\ ".join(tex_label(s) for s in S))


if __name__ == "__main__":
    main()
