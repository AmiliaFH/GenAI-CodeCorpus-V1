#!/usr/bin/env python3
"""
Step 02 - Cyclomatic Complexity (CC).

Metric definition (thesis Eq. 2.1): CC = E - N + 2P, reported per artefact
as cc_max, the highest complexity among all functions, methods and classes
in the file, computed with Radon's cc_visit().

Module-level convention: cc_visit() only measures function/method/class
bodies and returns nothing for a file whose logic sits entirely at module
level. Such artefacts (24 of the 537 valid artefacts, all in Corpus B:
16 Conversational, 2 Contextual, 6 Agentic) are assigned cc_max = 1 and
flagged in the "no_function_fallback" column. Step 06 reports a
sensitivity check that wraps the module body in a synthetic function;
it does not change the conclusion that CC does not differ by paradigm.

Artefacts counted as generation failures in step 01 are excluded.

Usage:
    python compute_cc.py [--data-root ../../data/Dataset-Corpus]
                          [--inventory ../../outputs/00_inventory/inventory.csv]
                          [--gfr-results ../../outputs/01_gfr/gfr_per_artefact.csv]
                          [--out-dir ../../outputs/02_cc]
"""
import argparse
import os

import pandas as pd
from scipy import stats
from radon.complexity import cc_visit


def compute_cc_max(src):
    blocks = cc_visit(src)
    if blocks:
        return max(b.complexity for b in blocks), False
    return 1, True  # no function/class found -> fallback (see module docstring)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data-root", default="../../data/Dataset-Corpus")
    ap.add_argument("--inventory", default="../../outputs/00_inventory/inventory.csv")
    ap.add_argument("--gfr-results", default="../../outputs/01_gfr/gfr_per_artefact.csv")
    ap.add_argument("--out-dir", default="../../outputs/02_cc")
    args = ap.parse_args()

    df = pd.read_csv(args.gfr_results) if os.path.exists(args.gfr_results) else pd.read_csv(args.inventory).assign(gfr_fail=0)
    os.makedirs(args.out_dir, exist_ok=True)

    dfx = df[df.gfr_fail == 0].copy()

    cc_vals, fallback_flags = [], []
    for _, row in dfx.iterrows():
        path = os.path.join(args.data_root, row["relpath"])
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            src = f.read()
        cc, fell_back = compute_cc_max(src)
        cc_vals.append(cc)
        fallback_flags.append(fell_back)

    dfx["cc_max"] = cc_vals
    dfx["no_function_fallback"] = fallback_flags
    dfx.to_csv(os.path.join(args.out_dir, "cc_per_artefact.csv"), index=False)

    n_fallback = sum(fallback_flags)
    print(f"Artefacts with no function/class detected (cc_max fallback = 1): {n_fallback}")
    if n_fallback:
        print(dfx[dfx.no_function_fallback].groupby(["corpus", "paradigm"]).size().to_string())

    print("\nDescriptive statistics: CC max by corpus x paradigm")
    desc = dfx.groupby(["corpus", "paradigm"])["cc_max"].agg(["mean", "std", "count"]).round(3)
    print(desc.to_string())
    desc.reset_index().to_csv(os.path.join(args.out_dir, "cc_descriptive.csv"), index=False)

    print("\nKruskal-Wallis H-test: CC by paradigm, per corpus")
    kw_rows = []
    for corpus in sorted(dfx.corpus.unique()):
        sub = dfx[dfx.corpus == corpus]
        groups = [sub[sub.paradigm == p]["cc_max"].values for p in ["Conversational", "Contextual", "Agentic"]]
        H, p = stats.kruskal(*groups)
        print(f"  {corpus}: H(2) = {H:.3f}, p = {p:.3f}")
        kw_rows.append({"corpus": corpus, "H": H, "p": p})
    pd.DataFrame(kw_rows).to_csv(os.path.join(args.out_dir, "cc_kruskalwallis.csv"), index=False)

    # Mean CC per difficulty stratum (thesis Sub-bab 4.3.1)
    print("\nMean CC by corpus x difficulty x paradigm:")
    strat = dfx.groupby(["corpus", "difficulty", "paradigm"])["cc_max"].mean().round(2)
    print(strat.to_string())
    strat.reset_index().to_csv(os.path.join(args.out_dir, "cc_by_difficulty.csv"), index=False)

    print(f"\nOutputs written to {args.out_dir}/")


if __name__ == "__main__":
    main()
