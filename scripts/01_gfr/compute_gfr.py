#!/usr/bin/env python3
"""
Step 01 - Generation Failure Rate (GFR).

Metric definition (thesis Eq. 2.5):
    GFR = (N_fail / N_total) x 100

An artefact counts as a generation failure (gfr_fail = 1) when either
  (a) ast.parse() raises SyntaxError                      -> fail_reason "syntax_error", or
  (b) ast.parse() succeeds but the module contains no executable
      statement (empty file, or only a docstring)          -> fail_reason "no_executable_code".
Criterion (b) follows thesis Sub-bab 3.4.2: an empty file parses without
error, but it is not a usable artefact, and keeping it would give it a
spurious CC = 1 and MI = 100 in the downstream steps.

This step aggregates the binary outcome to a GFR percentage per
(corpus, paradigm) cell and tests paradigm x failure within each corpus
with Pearson's chi-square (no continuity correction). Because expected
cell counts are far below 5 here, it also reports the exact
Fisher-Freeman-Halton test, which is the decision test used in the thesis.
A corpus with no failures at all has a degenerate table and is reported
as not applicable.

Usage:
    python compute_gfr.py [--data-root ../../data/Dataset-Corpus]
                           [--inventory ../../outputs/00_inventory/inventory.csv]
                           [--out-dir ../../outputs/01_gfr]
"""
import argparse
import ast
import csv
import os

import math
from itertools import product

import pandas as pd
from scipy import stats


def has_executable_code(tree):
    """True if the module has at least one statement other than a docstring."""
    for node in tree.body:
        if isinstance(node, ast.Expr) and isinstance(getattr(node, "value", None), ast.Constant) \
                and isinstance(node.value.value, str):
            continue
        return True
    return False


def ffh_exact_p(table):
    """Exact Fisher-Freeman-Halton p-value for a 2 x k table (rows: fail / ok)."""
    fails = [int(x) for x in table[0]]
    cols = [int(a) + int(b) for a, b in zip(table[0], table[1])]
    r1 = sum(fails)
    n = sum(cols)

    def prob(t):
        return math.prod(math.comb(c, x) for c, x in zip(cols, t)) / math.comb(n, r1)

    p_obs = prob(fails)
    total = 0.0
    for t in product(*[range(min(c, r1) + 1) for c in cols]):
        if sum(t) == r1:
            pt = prob(t)
            if pt <= p_obs * (1 + 1e-9):
                total += pt
    return min(1.0, total)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data-root", default="../../data/Dataset-Corpus")
    ap.add_argument("--inventory", default="../../outputs/00_inventory/inventory.csv")
    ap.add_argument("--out-dir", default="../../outputs/01_gfr")
    args = ap.parse_args()

    inv = pd.read_csv(args.inventory)
    os.makedirs(args.out_dir, exist_ok=True)

    records = []
    for _, row in inv.iterrows():
        path = os.path.join(args.data_root, row["relpath"])
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            src = f.read()
        try:
            tree = ast.parse(src)
            if has_executable_code(tree):
                fail, reason = 0, ""
            else:
                fail, reason = 1, "no_executable_code"
        except SyntaxError:
            fail, reason = 1, "syntax_error"
        rec = row.to_dict()
        rec["gfr_fail"] = fail
        rec["fail_reason"] = reason
        records.append(rec)

    df = pd.DataFrame(records)
    df.to_csv(os.path.join(args.out_dir, "gfr_per_artefact.csv"), index=False)

    print("Artefacts counted as generation failures:")
    failed = df[df.gfr_fail == 1]
    if failed.empty:
        print("  (none)")
    else:
        print(failed[["paradigm", "corpus", "difficulty", "task", "iteration", "filename", "fail_reason"]].to_string(index=False))

    summary_rows = []
    agg = df.groupby(["corpus", "paradigm"])["gfr_fail"].agg(["sum", "count"]).reset_index()
    agg["gfr_pct"] = agg["sum"] / agg["count"] * 100
    agg = agg.rename(columns={"sum": "n_fail", "count": "n_total"})
    print("\nGFR (%) by corpus x paradigm:")
    print(agg.round(3).to_string(index=False))
    agg.to_csv(os.path.join(args.out_dir, "gfr_summary.csv"), index=False)

    print("\nGFR failures by corpus x difficulty x paradigm:")
    strat = df.groupby(["corpus", "difficulty", "paradigm"])["gfr_fail"].sum().unstack()
    print(strat.to_string())
    strat.reset_index().to_csv(os.path.join(args.out_dir, "gfr_by_difficulty.csv"), index=False)

    print("\nPearson chi-square and exact Fisher-Freeman-Halton test of paradigm x GFR-failure, per corpus:")
    chi_rows = []
    for corpus in sorted(df.corpus.unique()):
        sub = df[df.corpus == corpus]
        ct = pd.crosstab(sub.paradigm, sub.gfr_fail)
        if ct.shape[1] < 2 or (ct.values.sum(axis=0) == 0).any():
            print(f"  {corpus}: degenerate contingency table (no variance) -> chi-square not applicable")
            chi_rows.append({"corpus": corpus, "chi2": None, "dof": None, "p": None, "min_expected": None,
                             "ffh_exact_p": None, "note": "not applicable (degenerate table)"})
            continue
        chi2, p, dof, exp = stats.chi2_contingency(ct, correction=False)
        tab = [ct[1].tolist(), ct[0].tolist()]
        p_exact = ffh_exact_p(tab)
        note = "expected counts < 5: chi-square invalid, use exact test" if exp.min() < 5 else ""
        print(f"  {corpus}: chi2({dof}) = {chi2:.3f}, p = {p:.3f}; min expected = {exp.min():.2f}; "
              f"Fisher-Freeman-Halton exact p = {p_exact:.3f}")
        chi_rows.append({"corpus": corpus, "chi2": chi2, "dof": dof, "p": p, "min_expected": exp.min(),
                         "ffh_exact_p": p_exact, "note": note})

    with open(os.path.join(args.out_dir, "gfr_chisquare.csv"), "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["corpus", "chi2", "dof", "p", "min_expected", "ffh_exact_p", "note"])
        writer.writeheader()
        writer.writerows(chi_rows)

    print(f"\nOutputs written to {args.out_dir}/")


if __name__ == "__main__":
    main()
