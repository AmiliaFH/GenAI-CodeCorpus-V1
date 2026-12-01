#!/usr/bin/env python3
"""
Step 04 - Static Application Security Testing (SAST), HIGH-severity findings.

Metric definition (thesis Eq. 2.4):
    SAST_High = |{f in F : severity(f) = HIGH}|
computed with Bandit (default ruleset, JSON output) per artefact,
regardless of confidence level.

Pin bandit==1.8.6 (see requirements.txt): a newer Bandit release can add
or remove rules and shift which findings are classified HIGH.

This script invokes Bandit once, recursively, over the whole dataset
(faster and closer to how an actual CI/SAST scan would be run than calling
it once per file), then attributes each HIGH-severity finding back to its
source artefact.

Usage:
    python run_bandit_sast.py [--data-root ../../data/Dataset-Corpus]
                               [--gfr-results ../../outputs/01_gfr/gfr_per_artefact.csv]
                               [--out-dir ../../outputs/04_sast]
"""
import argparse
import json
import os
import subprocess
import sys

import pandas as pd


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data-root", default="../../data/Dataset-Corpus")
    ap.add_argument("--gfr-results", default="../../outputs/01_gfr/gfr_per_artefact.csv")
    ap.add_argument("--out-dir", default="../../outputs/04_sast")
    args = ap.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)
    raw_json_path = os.path.join(args.out_dir, "bandit_raw.json")

    cmd = [
        "bandit", "-r", args.data_root,
        "-f", "json", "-o", raw_json_path,
        "--severity-level", "high",
        "-q",
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    # Bandit exits 1 when findings are present - that is expected, not an error.
    if result.returncode not in (0, 1):
        print("Bandit failed:", result.stderr, file=sys.stderr)
        sys.exit(1)

    bandit_out = json.load(open(raw_json_path))
    parse_errors = {e["filename"] for e in bandit_out.get("errors", [])}
    if parse_errors:
        print("Bandit could not parse (consistent with GFR failures):")
        for pe in parse_errors:
            print(" ", pe)

    high_counts = {}
    for finding in bandit_out["results"]:
        fn = finding["filename"]
        high_counts[fn] = high_counts.get(fn, 0) + 1

    df = pd.read_csv(args.gfr_results)
    dfx = df[df.gfr_fail == 0].copy()

    def lookup(relpath):
        full = os.path.normpath(os.path.join(args.data_root, relpath))
        for k in high_counts:
            if os.path.normpath(k) == full:
                return high_counts[k]
        return 0

    dfx["sast_high"] = dfx["relpath"].apply(lookup)
    dfx["sast_ok"] = dfx["sast_high"] == 0
    dfx.to_csv(os.path.join(args.out_dir, "sast_per_artefact.csv"), index=False)

    print("\nSAST HIGH-severity violation rate (%) by corpus x paradigm:")
    summary = dfx.groupby(["corpus", "paradigm"]).agg(
        n=("sast_high", "size"),
        n_with_finding=("sast_ok", lambda s: (~s).sum()),
    )
    summary["violation_pct"] = summary["n_with_finding"] / summary["n"] * 100
    print(summary.round(3).to_string())
    summary.reset_index().to_csv(os.path.join(args.out_dir, "sast_summary.csv"), index=False)

    print(f"\nOutputs written to {args.out_dir}/")
    print("\nPearson chi-square (no continuity correction): paradigm x has-HIGH-finding, per corpus")
    from scipy import stats
    rows = []
    for corpus in sorted(dfx.corpus.unique()):
        sub = dfx[dfx.corpus == corpus]
        ct = pd.crosstab(sub.paradigm, sub.sast_ok)
        if ct.shape[1] < 2:
            print(f"  {corpus}: no HIGH findings in any paradigm -> not applicable")
            rows.append({"corpus": corpus, "chi2": None, "dof": None, "p": None, "note": "not applicable"})
            continue
        chi2, p, dof, _ = stats.chi2_contingency(ct, correction=False)
        print(f"  {corpus}: chi2({dof}) = {chi2:.3f}, p = {p:.3f}")
        rows.append({"corpus": corpus, "chi2": chi2, "dof": dof, "p": p, "note": ""})
    pd.DataFrame(rows).to_csv(os.path.join(args.out_dir, "sast_chisquare.csv"), index=False)

if __name__ == "__main__":
    main()
