#!/usr/bin/env python3
"""Reconstruct the catalogue summaries and the index of the 275 binary types.

Writes data/catalogue_landscape.json and data/type_index.csv.
Run with the pinned Python environment (see README.md).
"""
from collections import Counter
import csv
from fractions import Fraction
import hashlib
import importlib.util
import itertools as it
import json
import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
CODE = ROOT / "code"
POSITIVE = "data/positive_binary_ci4_representations.json"
GENERAL = "data/general_binary_ci4_rational_representations.json"
GAUSSIAN = "code/gaussian/four_variable/gaussian_binary_ci4_rational_representations.json"
AUDIT = "code/classification/positive_binary_ci_preprint/classification_audit.json"
CATALOGUE = "code/classification/binary_ci4/catalogue.py"
GRAPHS = "code/gaussian/graphs/enumerate_ancestral4.py"


def read(relative):
    return json.loads((ROOT / relative).read_text())


def module(name, relative):
    spec = importlib.util.spec_from_file_location(name, ROOT / relative)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def gaussoids(cat):
    """Fresh Boolean enumeration of the four gaussoid axioms in every context."""
    import z3
    b = z3.Bools(" ".join(f"g{i}" for i in range(24)))
    solver = z3.Solver()

    def h(i, j, context):
        return b[cat.INDEX[min(i, j), max(i, j), context]]

    for i, j, k in it.permutations(range(4), 3):
        other = next(v for v in range(4) if v not in (i, j, k))
        for context in (0, 1 << other):
            a, c = h(i, j, context), h(i, k, context | (1 << j))
            d, e, f = h(i, j, context | (1 << k)), h(i, k, context), h(j, k, context)
            solver.add(z3.Implies(z3.And(a, c), z3.And(d, e)),
                       z3.Implies(z3.And(d, c), z3.And(a, e)),
                       z3.Implies(z3.And(a, e), z3.And(d, c)),
                       z3.Implies(z3.And(a, d), z3.Or(e, f)))
    labeled = set()
    while True:
        status = solver.check()
        if status == z3.unsat:
            break
        assert status == z3.sat, status
        model = solver.model()
        values = [z3.is_true(model.eval(v, model_completion=True)) for v in b]
        labeled.add(sum(1 << i for i, v in enumerate(values) if v))
        solver.add(z3.Or(*(v != value for v, value in zip(b, values))))
    types = {cat.canonical(m) for m in labeled}
    assert len(labeled) == 679 and len(types) == 58
    return labeled, types


def graphical_types():
    graphs = module("landscape_graphs", GRAPHS)
    result = {name: set() for name in ("undirected", "dag", "ancestral")}
    for edges in it.product(range(5), repeat=6):
        mask = graphs.model(edges)
        if mask is None:
            continue
        assert mask == graphs.canonical_dag_mask(edges)
        mask = graphs.canonical(mask)
        result["ancestral"].add(mask)
        if all(e in (0, 4) for e in edges):
            result["undirected"].add(mask)
        if all(e in (0, 1, 2) for e in edges):
            result["dag"].add(mask)
    assert [len(result[k]) for k in result] == [11, 20, 26]
    return result


RULE_NAMES = {
    "Intersection (2.4)": "Intersection",
    "Binary weak transitivity (Proposition 2.4)": "Binary weak transitivity",
    "Proposition 3.2": "Guarded conditional weak transitivity",
    "Proposition 4.4": "Two missing edges",
    "Proposition 4.5": "Four conditioning sets",
    "Proposition 4.6": "Four-cycle composition",
    "Proposition 4.2": "One-dimensional residual space",
    "Proposition 3.7": "Switching with a side CI",
    "Proposition 3.9": "Correlation cycle",
}


def rejection_name(row):
    if row["rule"] == "Propositions 3.4, 4.1, and 3.8":
        names = {"ii": "Switching identity", "iii_corrected": "Independent conditioning pair",
                 "iv": "Compatible means"}
        return "; ".join(sorted({names[v["rule"]] for v in row["instantiation"]}))
    return RULE_NAMES[row["rule"]]


def compute():
    cat = module("landscape_catalogue", CATALOGUE)
    labeled, discrete, _ = cat.discrete_catalogue()
    assert len(labeled) == 18478 and len(discrete) == 1098
    sources = {path: read(path)["types"] for path in (POSITIVE, GENERAL, GAUSSIAN)}
    indexes = {path: {r["canonical_mask"]: (i, r) for i, r in enumerate(rows)}
               for path, rows in sources.items()}
    positive, general, gaussian = (set(indexes[path]) for path in (POSITIVE, GENERAL, GAUSSIAN))
    assert len(positive) == 155 and len(general) == 275 and len(gaussian) == 53
    assert gaussian <= positive <= general <= set(discrete)
    positive_audit = read(AUDIT)
    assert positive == set(positive_audit["survivors"])
    rejections = {r["canonical_mask"]: r for r in positive_audit["rejections"]}
    assert set(rejections) == set(discrete) - positive
    all_gaussoids, gs_types = gaussoids(cat)
    assert gaussian <= gs_types
    gap = sorted(gs_types - gaussian)
    assert gap == [578, 26880, 75840, 100368, 148512]
    assert not set(gap) & set(discrete)
    graphs = graphical_types()
    assert graphs["ancestral"] <= gaussian
    families = {"discrete": set(discrete), "general_binary": general,
                "positive_binary": positive, "gaussian": gaussian}
    populations = {}
    for name, masks in families.items():
        counts = Counter(m.bit_count() for m in masks)
        hist = [counts[i] for i in range(25)]
        assert sum(hist) == len(masks)
        populations[name] = {"number_of_types": len(masks), "masks": sorted(masks),
                             "histogram_n_elementary_cis": hist}
    ranks = {m: i for i, m in enumerate(sorted(positive), 1)}
    checks = read("code/classification/general_binary_ci4/witness_verification.json")
    supports = {r["canonical_mask"]: r["support"] for r in checks["records"]}
    rows = []
    for rank, mask in enumerate(sorted(general), 1):
        # Prefer a positive witness when one exists, and a rational Gaussian
        # certificate over an algebraic entry for the same complete structure.
        source = GAUSSIAN if mask in gaussian else POSITIVE if mask in positive else GENERAL
        record_index, record = indexes[source][mask]
        representation = record if source == GAUSSIAN else record["representation"]
        encoding = "rational_weights" if source == GAUSSIAN else representation["encoding"]
        support_size = 16 if mask in positive else sum(int(v) != 0 for v in representation["weights"])
        if encoding == "rational_weights":
            weights = [Fraction(v) for v in representation["weights"]]
            assert support_size == sum(v != 0 for v in weights)
            denominator = math.lcm(*(w.denominator for w in weights))
            integer_rows = [(x, int(w * denominator)) for x, w in
                            zip(it.product(range(2), repeat=4), weights)]
            assert cat.ci_of_distribution(integer_rows) == mask
        rejection = None if mask in positive else rejections[mask]
        rows.append({"general_rank": rank, "positive_rank": ranks.get(mask, ""),
            "type_id": f"B4-{mask:08d}", "canonical_mask": mask,
            "ci_labels": "; ".join(cat.labels(mask)), "n_elementary_cis": mask.bit_count(),
            "positive_representable": mask in positive, "gaussian_representable": mask in gaussian,
            "undirected_graphical": mask in graphs["undirected"], "dag_graphical": mask in graphs["dag"],
            "ancestral_graphical": mask in graphs["ancestral"], "witness_source": source,
            "witness_json_pointer": f"/types/{record_index}", "witness_encoding": encoding,
            "witness_support_size": support_size,
            "first_positive_exclusion": "" if rejection is None else rejection_name(rejection),
            "archived_rule_label": "" if rejection is None else rejection["rule"],
            "exclusion_instantiation": "" if rejection is None else json.dumps(rejection["instantiation"], separators=(",", ":"))})
    assert len(rows) == 275 and sum(r["positive_representable"] for r in rows) == 155
    rule_counts = Counter(r["first_positive_exclusion"] for r in rows if not r["positive_representable"])
    source_paths = [CATALOGUE, GRAPHS, POSITIVE, GENERAL, GAUSSIAN, AUDIT,
                    "code/classification/general_binary_ci4/witness_verification.json"]
    result = {
        "description": "Permutation types; counts are not labeled-structure counts or proportions.",
        "histogram_bin_order": list(range(25)), "populations": populations,
        "discrete_reconstruction": {"labeled_structures": len(labeled), "permutation_types": len(discrete),
                                   "method": "Exact masks of 91 relabeled generators, closed under intersection."},
        "gaussoids": {"labeled_structures": len(all_gaussoids), "permutation_types": len(gs_types),
            "masks": sorted(gs_types), "method": "Fresh exhaustive Boolean enumeration; final solver status unsat.",
            "non_gaussian": [{"canonical_mask": m, "ci_labels": cat.labels(m),
                              "discrete_representable": False, "general_binary_representable": False,
                              "positive_binary_representable": False} for m in gap]},
        "graphical": {"type_masks": {k: sorted(v) for k, v in graphs.items()},
            "counts": {k: len(v) for k, v in graphs.items()},
            "undirected_and_dag_overlap": len(graphs["undirected"] & graphs["dag"]),
            "caveat": "These classes overlap; all are subsets of the 26 ancestral graphical types and the 53 Gaussian types."},
        "zero_requiring_first_positive_exclusion_counts": dict(sorted(rule_counts.items())),
        "witness_caveat": "Support sizes describe the selected witnesses, not minimum support sizes or intrinsic functional dependencies.",
        "source_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in source_paths},
    }
    (ROOT / "data/catalogue_landscape.json").write_text(json.dumps(result, indent=2) + "\n")
    with (ROOT / "data/type_index.csv").open("w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(json.dumps({"histograms": {k: v["histogram_n_elementary_cis"] for k, v in populations.items()},
                      "graphical": result["graphical"], "non_gaussian_gaussoids": gap,
                      "positive_exclusions_among_boundary_types": dict(rule_counts)}, indent=2))


def main():
    if sys.flags.optimize:
        sys.exit("Do not use Python -O: assertions verify the catalogue comparisons.")
    compute()


if __name__ == "__main__":
    main()
