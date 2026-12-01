#!/usr/bin/env python3
"""
Step 03 - Maintainability Index (MI).

Metric definition (thesis Eq. 2.2): four-component MI on the Microsoft
0-100 scale, computed with Radon's mi_visit(code, multi=True), i.e.
    MI = max(0, (171 - 5.2 ln V - 0.23 G - 16.2 ln L + 50 sin(sqrt(2.4 C))) * 100 / 171)
with V = Halstead volume, G = total cyclomatic complexity, L = logical
lines of code, and C = comment ratio (docstrings counted as comments,
in radians). Step 06 recomputes MI with C = 0 for the decomposition
analysis (thesis Sub-bab 4.3.3).

IMPORTANT: run with Python 3.11. Radon 6.0.1 counts logical lines from the
interpreter's tokenizer, and from Python 3.12 onwards (PEP 701) a format
spec inside an f-string (e.g. f"{x:.4f}") is tokenized differently, which
raises LLOC and lowers MI by up to about 0.6 points on 38 Corpus B artefacts.

Artefacts counted as generation failures in step 01 are excluded.

Produces:
  - mi_per_artefact.csv        per-artefact MI values
  - mi_descriptive.csv         mean/SD/N by corpus x paradigm             (thesis Tabel 4.4)
  - mi_by_difficulty.csv       mean MI by corpus x difficulty x paradigm   (thesis Tabel 4.6)
  - mi_kruskalwallis.csv       omnibus H-test by corpus
  - mi_dunn_cliffsdelta.csv    pairwise Dunn (Bonferroni) + Cliff's delta (thesis Tabel 4.5)

Usage:
    python compute_mi.py [--data-root ../../data/Dataset-Corpus]
                          [--gfr-results ../../outputs/01_gfr/gfr_per_artefact.csv]
                          [--out-dir ../../outputs/03_mi]
"""
import argparse
import itertools
import os

import numpy as np
import pandas as pd
from scipy import stats
import scikit_posthocs as sp
from radon.metrics import mi_visit


def cliffs_delta(x, y):
    """Cliff's delta effect size: P(x > y) - P(x < y)."""
    x = np.asarray(x)
    y = np.asarray(y)
    gt = sum(np.sum(xv > y) for xv in x)
    lt = sum(np.sum(xv < y) for xv in x)
    return (gt - lt) / (len(x) * len(y))


def effect_label(d):
    ad = abs(d)
    if ad < 0.148:
        return "Negligible"
    elif ad < 0.330:
        return "Small"
    elif ad < 0.474:
        return "Medium"
    return "Large"


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data-root", default="../../data/Dataset-Corpus")
    ap.add_argument("--gfr-results", default="../../outputs/01_gfr/gfr_per_artefact.csv")
    ap.add_argument("--out-dir", default="../../outputs/03_mi")
    args = ap.parse_args()

    df = pd.read_csv(args.gfr_results)
    os.makedirs(args.out_dir, exist_ok=True)
    dfx = df[df.gfr_fail == 0].copy()

    mi_vals = []
    for _, row in dfx.iterrows():
        path = os.path.join(args.data_root, row["relpath"])
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            src = f.read()
        try:
            mi_vals.append(mi_visit(src, True))
        except Exception:
            mi_vals.append(np.nan)
    dfx["mi"] = mi_vals
    dfx.to_csv(os.path.join(args.out_dir, "mi_per_artefact.csv"), index=False)

    print("Descriptive statistics: MI by corpus x paradigm")
    desc = dfx.groupby(["corpus", "paradigm"])["mi"].agg(["mean", "std", "count"]).round(3)
    print(desc.to_string())
    desc.reset_index().to_csv(os.path.join(args.out_dir, "mi_descriptive.csv"), index=False)

    print("\nMean MI by corpus x difficulty x paradigm (winner per cell):")
    strat_rows = []
    for (corpus, diff), sub in dfx.groupby(["corpus", "difficulty"]):
        means = sub.groupby("paradigm")["mi"].mean()
        winner = means.idxmax()
        print(f"  {corpus}-{diff}: {dict(means.round(2))} -> winner: {winner}")
        for paradigm, m in means.items():
            strat_rows.append({"corpus": corpus, "difficulty": diff, "paradigm": paradigm, "mean_mi": round(m, 2), "winner": winner})
    pd.DataFrame(strat_rows).to_csv(os.path.join(args.out_dir, "mi_by_difficulty.csv"), index=False)

    print("\nKruskal-Wallis H-test: MI by paradigm, per corpus")
    kw_rows = []
    for corpus in sorted(dfx.corpus.unique()):
        sub = dfx[dfx.corpus == corpus]
        groups = [sub[sub.paradigm == p]["mi"].values for p in ["Conversational", "Contextual", "Agentic"]]
        H, p = stats.kruskal(*groups)
        print(f"  {corpus}: H(2) = {H:.3f}, p = {p:.3f}")
        kw_rows.append({"corpus": corpus, "H": H, "p": p})
    pd.DataFrame(kw_rows).to_csv(os.path.join(args.out_dir, "mi_kruskalwallis.csv"), index=False)

    print("\nDunn post-hoc (Bonferroni) + Cliff's delta: MI pairwise, per corpus  [thesis Tabel 4.5]")
    dunn_rows = []
    for corpus in sorted(dfx.corpus.unique()):
        sub = dfx[dfx.corpus == corpus]
        dunn = sp.posthoc_dunn(sub, val_col="mi", group_col="paradigm", p_adjust="bonferroni")
        for a, b in itertools.combinations(["Conversational", "Contextual", "Agentic"], 2):
            xa = sub[sub.paradigm == a]["mi"].values
            xb = sub[sub.paradigm == b]["mi"].values
            d = cliffs_delta(xa, xb)
            pval = dunn.loc[a, b]
            sig = "***" if pval < 0.001 else "**" if pval < 0.01 else "*" if pval < 0.05 else "ns"
            print(f"  {corpus}: {a} vs {b}: Dunn p={pval:.4g} ({sig}), Cliff's d={d:.3f} ({effect_label(d)})")
            dunn_rows.append({
                "corpus": corpus, "comparison": f"{a} vs {b}",
                "dunn_p_bonferroni": pval, "sig": sig,
                "cliffs_d": round(d, 3), "effect_size": effect_label(d),
            })
    pd.DataFrame(dunn_rows).to_csv(os.path.join(args.out_dir, "mi_dunn_cliffsdelta.csv"), index=False)

    print(f"\nOutputs written to {args.out_dir}/")


if __name__ == "__main__":
    main()
