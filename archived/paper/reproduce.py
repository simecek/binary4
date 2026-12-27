#!/usr/bin/env python3
"""Reproduce certificates in disposable copies; never overwrite archived inputs."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parent


def read(path):
    return json.loads(path.read_text())


def validate(work, full):
    c, g = work / "classification", work / "gaussian"
    positive = read(c / "positive_binary_ci_preprint/representation_verification.json")
    general = read(c / "general_binary_ci4/witness_verification.json")
    gaussian = read(g / "four_variable/verification_report.json")
    pm = {r["canonical_mask"] for r in positive["records"]}
    gm = {r["canonical_mask"] for r in general["records"]}
    assert len(pm) == 155 and len(gm) == 275 and pm <= gm
    assert len(gm - pm) == 120
    assert general["context_determinants_checked"] == 14850
    upper = read(c / "general_binary_ci4/boundary_refinement.json")
    assert gm == set(upper["survivors"]) and not upper["unresolved"]
    result = {
        "positive_types": len(pm), "general_types": len(gm),
        "types_requiring_zero_cells": len(gm - pm),
        "general_context_determinants": 14850,
        "general_upper_lower_equal": True,
        "upper_bound_status": "fresh reconstruction and complete fresh solver audit" if full else "archived upper bound; witnesses fresh",
        "gaussian_verification": gaussian,
    }
    if full:
        pa = read(c / "positive_binary_ci_preprint/classification_audit.json")
        assert pm == set(pa["survivors"]) and not pa["unresolved"]
        audit = read(c / "general_binary_ci4/infeasibility_audit.json")
        planned = {(m, s) for m in upper["solver_excluded"] for s in upper["allowed_supports"][str(m)]}
        rows = audit["cases"]
        actual = {(r["mask"], r["support"]) for r in rows}
        methods = dict(Counter(r["method"] for r in rows))
        assert len(planned) == len(rows) == len(actual) == 475
        assert planned == actual
        assert len({m for m, _ in actual}) == len(upper["solver_excluded"]) == 62
        assert methods == {"direct": 461, "toric": 14}, methods
        assert all(r["status"] == "unsat" for r in rows)
        comparison = read(g / "four_variable/comparison.json")
        cert = read(g / "four_variable/gaussian_binary_ci4_rational_representations.json")
        assert set(comparison["gaussian_masks"]) == {r["canonical_mask"] for r in cert["types"]}
        assert comparison["gaussian_types"] == 53 and not comparison["missing"]
        result.update(fresh_solver_cases=475, fresh_solver_types=62,
                      fresh_solver_methods=methods, exact_solver_case_coverage=True,
                      gaussian_catalogue_equal=True,
                      ancestral_graphs=read(g / "graphs/ancestral4_coverage.json"))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--quick", action="store_true", help="Exact witness and construction checks; upper bounds remain archived")
    mode.add_argument("--full", action="store_true", help="Also reconstruct catalogues/support bounds and freshly solve all 475 exclusions")
    args = parser.parse_args()
    if sys.flags.optimize:
        parser.error("Assertions are part of the certificate checks: do not run Python with -O")
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
    mode_name = "full" if args.full else "quick"
    work = ROOT / "build/reproduction" / (stamp + "-" + mode_name)
    audit_dir = ROOT / "audit" / (stamp + "-" + mode_name)
    audit_dir.mkdir(parents=True)
    work.mkdir(parents=True)
    for name in ("classification", "gaussian"):
        shutil.copytree(ROOT / "code" / name, work / name, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    stages = [("positive_witnesses", "classification/positive_binary_ci_preprint/verify_representations.py", [])]
    if args.full:
        stages += [
            ("positive_classification", "classification/positive_binary_ci_preprint/audit_classification.py", []),
            ("discrete_catalogue", "classification/binary_ci4/catalogue.py", []),
            ("support_bound", "classification/general_binary_ci4/support_bounds.py", []),
            ("boundary_rules", "classification/general_binary_ci4/boundary_rules.py", []),
            ("fresh_infeasibility", "classification/general_binary_ci4/audit_infeasibility.py", ["--fresh"]),
        ]
    stages += [
        ("general_witnesses", "classification/general_binary_ci4/verify_witnesses.py", []),
        ("gaussian_witnesses", "gaussian/four_variable/verify_representations.py", []),
        ("five_variable", "gaussian/five_variable/verify.py", []),
        ("seven_variable", "gaussian/seven_variable/verify.py", []),
        ("constructions", str(ROOT / "code/check_constructions.py"), []),
        ("revised_certificates", str(ROOT / "code/verify_revised_certificates.py"), []),
    ]
    if args.full:
        stages += [
            ("gaussian_catalogue", "gaussian/four_variable/enumerate_gaussian.py", []),
            ("bridge_example", "gaussian/bridge/bridge_example.py", []),
            ("ancestral_graphs", "gaussian/graphs/enumerate_ancestral4.py", []),
            ("catalogue_landscape", str(ROOT / "code/catalogue_landscape.py"), []),
            ("containment_bounds", str(ROOT / "code/verify_containments.py"), []),
            ("human_exclusions", str(ROOT / "audit/human_exclusions/verify.py"), []),
        ]
    manifest = {}
    for path in sorted((ROOT / "code").rglob("*")):
        if path.is_file() and "__pycache__" not in path.parts:
            manifest[str(path.relative_to(ROOT))] = hashlib.sha256(path.read_bytes()).hexdigest()
    report = {"mode": mode_name, "started_utc": stamp,
              "python": sys.version, "executable": sys.executable,
              "platform": platform.platform(), "machine": platform.machine(),
              "dependencies": {name: importlib.metadata.version(name) for name in ("sympy", "z3-solver")},
              "work_directory": str(work.relative_to(ROOT)),
              "source_sha256": manifest, "direct_timeout_ms": 120000, "stages": [], "status": "running"}
    def save():
        payload = json.dumps(report, indent=2) + "\n"
        (audit_dir / "summary.json").write_text(payload)
        (ROOT / "audit" / ("latest-" + mode_name + ".json")).write_text(payload)
    save()
    started = time.monotonic()
    try:
        for name, relative, options in stages:
            script = Path(relative) if Path(relative).is_absolute() else work / relative
            command = [sys.executable, "-u", str(script), *options]
            print("START", name, flush=True)
            begin = time.monotonic()
            with (audit_dir / (name + ".log")).open("w") as log:
                proc = subprocess.Popen(command, cwd=work, stdout=subprocess.PIPE,
                                        stderr=subprocess.STDOUT, text=True,
                                        env={**os.environ, "PYTHONHASHSEED": "0", "CI_AUDIT_DIRECT_TIMEOUT_MS": "120000"})
                for line in proc.stdout:
                    log.write(line)
                    log.flush()
                    print(line, end="", flush=True)
                status = proc.wait()
            initial_status = status
            if status and name == "fresh_infeasibility":
                sys.path.insert(0, str(ROOT / "code"))
                from retry_support_audit import retry
                if retry(work, audit_dir):
                    status = 0
                    print("All fresh support cases settled after exact-query seed retry.", flush=True)
            report["stages"].append({"initial_exit_code": initial_status, "name": name, "command": [str(script.relative_to(work)) if script.is_relative_to(work) else str(script.relative_to(ROOT)), *options],
                                     "seconds": round(time.monotonic() - begin, 3),
                                     "exit_code": status, "status": "fresh passed" if status == 0 else "failed"})
            save()
            if status:
                raise RuntimeError(f"Stage {name} failed with exit code {status}; inspect {audit_dir}")
        report["validation"] = validate(work, args.full)
        report["status"] = "passed"
    except Exception as exc:
        report["status"] = "failed"
        report["error"] = repr(exc)
        raise
    finally:
        report["seconds"] = round(time.monotonic() - started, 3)
        save()
        print("Audit:", audit_dir / "summary.json", flush=True)


if __name__ == "__main__":
    main()
