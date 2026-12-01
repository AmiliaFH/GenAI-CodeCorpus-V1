#!/usr/bin/env python3
"""
Step 05 - ISO/IEC 25010:2023 compliance synthesis.

Merges the CC (step 02), MI (step 03) and SAST (step 04) results and
evaluates each artefact against the three thresholds derived from
ISO/IEC 25010:2023 (thesis Sub-bab 2.8 and Tabel 3.8):
    CC max < 10   (Maintainability)
    MI >= 65      (Maintainability)
    SAST High = 0 (Security)
"Full" compliance requires all three simultaneously.

Produces:
  - table6_compliance.csv   per-criterion and Full compliance rate (%) by
                             corpus x paradigm (thesis Tabel 4.10)
  - compliance_chisquare.csv  chi-square test of each criterion and of
                             Full compliance by paradigm, per corpus
  - failure_breakdown.csv   how many artefacts fail each criterion, and what
                             share of all criterion-failures each one
                             represents (thesis Sub-bab 4.6.2).

Usage:
    python compute_compliance.py [--cc ../../outputs/02_cc/cc_per_artefact.csv]
                                  [--mi ../../outputs/03_mi/mi_per_artefact.csv]
                                  [--sast ../../outputs/04_sast/sast_per_artefact.csv]
                                  [--out-dir ../../outputs/05_iso_compliance]
"""
import argparse
import os

import pandas as pd
from scipy import stats

KEY = ["paradigm", "corpus", "difficulty", "task", "iteration", "filename", "relpath"]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--cc", default="../../outputs/02_cc/cc_per_artefact.csv")
    ap.add_argument("--mi", default="../../outputs/03_mi/mi_per_artefact.csv")
    ap.add_argument("--sast", default="../../outputs/04_sast/sast_per_artefact.csv")
    ap.add_argument("--out-dir", default="../../outputs/05_iso_compliance")
    args = ap.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)

    cc = pd.read_csv(args.cc)[KEY + ["cc_max"]]
    mi = pd.read_csv(args.mi)[KEY + ["mi"]]
    sast = pd.read_csv(args.sast)[KEY + ["sast_high"]]

    df = cc.merge(mi, on=KEY).merge(sast, on=KEY)

    df["cc_ok"] = df["cc_max"] < 10
    df["mi_ok"] = df["mi"] >= 65
    df["sast_ok"] = df["sast_high"] == 0
    df["full_ok"] = df["cc_ok"] & df["mi_ok"] & df["sast_ok"]
    df.to_csv(os.path.join(args.out_dir, "compliance_per_artefact.csv"), index=False)

    print("ISO/IEC 25010:2023 compliance rate (%) by corpus x paradigm (thesis Tabel 4.10)")
    rows = []
    for corpus in ["Algorithmic", "Practical"]:
        for paradigm in ["Conversational", "Contextual", "Agentic"]:
            sub = df[(df.corpus == corpus) & (df.paradigm == paradigm)]
            n = len(sub)
            row = {
                "corpus": corpus, "paradigm": paradigm, "n": n,
                "cc_pct": round(sub.cc_ok.mean() * 100, 2),
                "mi_pct": round(sub.mi_ok.mean() * 100, 2),
                "sast_pct": round(sub.sast_ok.mean() * 100, 2),
                "full_pct": round(sub.full_ok.mean() * 100, 2),
            }
            rows.append(row)
            print(f"  {corpus:12s} {paradigm:15s} N={n:3d}  CC={row['cc_pct']:6.2f}%  "
                  f"MI={row['mi_pct']:6.2f}%  SAST={row['sast_pct']:6.2f}%  Full={row['full_pct']:6.2f}%")
    pd.DataFrame(rows).to_csv(os.path.join(args.out_dir, "table6_compliance.csv"), index=False)

    print("\nPearson chi-square: each criterion and Full compliance by paradigm, per corpus")
    chi_rows = []
    for corpus in ["Algorithmic", "Practical"]:
        sub = df[df.corpus == corpus]
        for crit in ["cc_ok", "mi_ok", "sast_ok", "full_ok"]:
            ct = pd.crosstab(sub.paradigm, sub[crit])
            if ct.shape[1] < 2:
                print(f"  {corpus:12s} {crit:8s}: all artefacts in one category -> not testable")
                chi_rows.append({"corpus": corpus, "criterion": crit, "chi2": None, "dof": None, "p": None})
                continue
            chi2, p, dof, _ = stats.chi2_contingency(ct, correction=False)
            print(f"  {corpus:12s} {crit:8s}: chi2({dof}) = {chi2:.3f}, p = {p:.4f}")
            chi_rows.append({"corpus": corpus, "criterion": crit, "chi2": chi2, "dof": dof, "p": p})
    pd.DataFrame(chi_rows).to_csv(os.path.join(args.out_dir, "compliance_chisquare.csv"), index=False)

    print("\nFailure breakdown: how many artefacts fail each criterion, and each\n"
          "criterion's share of ALL criterion-failures (CC-fail + MI-fail + SAST-fail)")
    cc_fail = int((~df.cc_ok).sum())
    mi_fail = int((~df.mi_ok).sum())
    sast_fail = int((~df.sast_ok).sum())
    total_fail = cc_fail + mi_fail + sast_fail
    breakdown = [
        {"criterion": "CC", "n_fail": cc_fail, "pct_of_all_failures": round(cc_fail / total_fail * 100, 1)},
        {"criterion": "MI", "n_fail": mi_fail, "pct_of_all_failures": round(mi_fail / total_fail * 100, 1)},
        {"criterion": "SAST", "n_fail": sast_fail, "pct_of_all_failures": round(sast_fail / total_fail * 100, 1)},
    ]
    for b in breakdown:
        print(f"  {b['criterion']}: {b['n_fail']} failures ({b['pct_of_all_failures']}% of all {total_fail} criterion-failures)")
    pd.DataFrame(breakdown).to_csv(os.path.join(args.out_dir, "failure_breakdown.csv"), index=False)

    print("\nWhere CC failures occur, by corpus x paradigm:")
    cc_fail_dist = df[~df.cc_ok].groupby(["corpus", "paradigm"]).size().rename("n_cc_fail")
    print(cc_fail_dist.to_string())
    cc_fail_dist.reset_index().to_csv(os.path.join(args.out_dir, "cc_failure_distribution.csv"), index=False)

    print(f"\nOutputs written to {args.out_dir}/")


if __name__ == "__main__":
    main()
