#!/usr/bin/env python3
"""
Step 06 - Supplementary analyses reported in thesis Bab 4 and Lampiran 5-6.

Reads the per-artefact outputs of steps 01-05 (and the raw artefacts where a
metric component is needed) and writes:

  shapiro_wilk.csv                 normality test per corpus x paradigm (Tabel 4.3, Lampiran 5.1)
  descriptive_median_iqr.csv       mean, SD, median, Q1, Q3, max/min of CC and MI (Tabel 4.4)
  cc_dunn_cliffsdelta.csv          pairwise Dunn (Bonferroni) + Cliff's delta for CC (Sub-bab 4.3.1)
  kw_by_stratum.csv                Kruskal-Wallis across paradigms within each corpus x difficulty (Lampiran 5.2)
  dunn_cliff_by_stratum.csv        pairwise MI comparisons within each corpus x difficulty (Lampiran 5.3)
  difficulty_effect.csv            effect of difficulty within each paradigm (Kruskal-Wallis + Spearman)
  stratification_verification.csv  LLOC, Halstead volume and CC max by difficulty (Sub-bab 4.1.1)
  mi_decomposition_per_artefact.csv / mi_decomposition_summary.csv / mi_decomposition_tests.csv
                                   MI with and without the comment term (Tabel 4.7, Sub-bab 4.3.3)
  cc_sensitivity.csv               CC re-measured with the module body wrapped in a function (Sub-bab 4.9)
  deviation.csv                    deviation of violating artefacts from the thresholds (Tabel 4.12)
  mi_deficit_kw.csv                Kruskal-Wallis on MI deficit (compliant artefacts = 0)
  violations_per_artefact.csv      number of criteria violated per artefact (Tabel 4.11)
  bandit_high_by_rule.csv          HIGH findings by Bandit rule and task (Tabel 4.8, Lampiran 6.1)
  bandit_all_severity_summary.csv  Corpus B findings at every severity level (Lampiran 6.2)
  tradeoff_map.csv                 coordinates of the trade-off map (Gambar 4.7, Tabel 4.13)

Usage:
    python compute_supplementary.py [--data-root ../../data/Dataset-Corpus] [--outputs ../../outputs]
"""
import argparse
import itertools
import json
import os
import subprocess
import sys

import numpy as np
import pandas as pd
import scikit_posthocs as sp
from scipy import stats
from radon.complexity import cc_visit
from radon.metrics import mi_compute, mi_parameters

P = ["Conversational", "Contextual", "Agentic"]
D = ["Easy", "Medium", "Hard"]
DMAP = {"Easy": 1, "Medium": 2, "Hard": 3}


def cliff(x, y):
    x, y = np.asarray(x), np.asarray(y)
    return (sum((v > y).sum() for v in x) - sum((v < y).sum() for v in x)) / (len(x) * len(y))


def magnitude(d):
    a = abs(d)
    return "negligible" if a < 0.147 else "small" if a < 0.33 else "medium" if a < 0.474 else "large"


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data-root", default="../../data/Dataset-Corpus")
    ap.add_argument("--outputs", default="../../outputs")
    args = ap.parse_args()
    O = args.outputs
    out = os.path.join(O, "06_supplementary")
    os.makedirs(out, exist_ok=True)

    comp = pd.read_csv(f"{O}/05_iso_compliance/compliance_per_artefact.csv")
    cc = pd.read_csv(f"{O}/02_cc/cc_per_artefact.csv")
    gfr = pd.read_csv(f"{O}/01_gfr/gfr_summary.csv")

    def save(df, name):
        df.to_csv(os.path.join(out, name), index=False)
        print(f"\n== {name}\n{df.round(4).to_string(index=False)}")

    # 1. Shapiro-Wilk
    rows = []
    for (c, p), s in comp.groupby(["corpus", "paradigm"]):
        for m in ["cc_max", "mi"]:
            W, pv = stats.shapiro(s[m])
            rows.append(dict(corpus=c, paradigm=p, metric=m, n=len(s), W=W, p=pv))
    save(pd.DataFrame(rows), "shapiro_wilk.csv")

    # 2. Descriptive statistics with median and IQR
    desc = comp.groupby(["corpus", "paradigm"]).agg(
        n=("mi", "size"),
        cc_mean=("cc_max", "mean"), cc_sd=("cc_max", "std"), cc_median=("cc_max", "median"),
        cc_q1=("cc_max", lambda s: s.quantile(.25)), cc_q3=("cc_max", lambda s: s.quantile(.75)), cc_highest=("cc_max", "max"),
        mi_mean=("mi", "mean"), mi_sd=("mi", "std"), mi_median=("mi", "median"),
        mi_q1=("mi", lambda s: s.quantile(.25)), mi_q3=("mi", lambda s: s.quantile(.75)), mi_lowest=("mi", "min")).reset_index()
    save(desc, "descriptive_median_iqr.csv")

    # 3. CC pairwise comparisons
    rows = []
    for c, s in comp.groupby("corpus"):
        dunn = sp.posthoc_dunn(s, val_col="cc_max", group_col="paradigm", p_adjust="bonferroni")
        for a, b in itertools.combinations(P, 2):
            d = cliff(s[s.paradigm == a].cc_max, s[s.paradigm == b].cc_max)
            rows.append(dict(corpus=c, comparison=f"{a} vs {b}", dunn_p_bonferroni=dunn.loc[a, b], cliffs_delta=d, magnitude=magnitude(d)))
    save(pd.DataFrame(rows), "cc_dunn_cliffsdelta.csv")

    # 4. Kruskal-Wallis per stratum and pairwise MI per stratum
    rows, prs = [], []
    for (c, dif), s in comp.groupby(["corpus", "difficulty"]):
        for m in ["cc_max", "mi"]:
            H, pv = stats.kruskal(*[s[s.paradigm == p][m] for p in P])
            rows.append(dict(corpus=c, difficulty=dif, metric=m, H=H, p=pv,
                             **{f"mean_{p}": s[s.paradigm == p][m].mean() for p in P}))
        dunn = sp.posthoc_dunn(s, val_col="mi", group_col="paradigm", p_adjust="bonferroni")
        for a, b in itertools.combinations(P, 2):
            d = cliff(s[s.paradigm == a].mi, s[s.paradigm == b].mi)
            prs.append(dict(corpus=c, difficulty=dif, comparison=f"{a} vs {b}", dunn_p_bonferroni=dunn.loc[a, b], cliffs_delta=d, magnitude=magnitude(d)))
    save(pd.DataFrame(rows), "kw_by_stratum.csv")
    save(pd.DataFrame(prs), "dunn_cliff_by_stratum.csv")

    # 5. Effect of difficulty within each paradigm
    rows = []
    for (c, p), s in comp.groupby(["corpus", "paradigm"]):
        for m in ["cc_max", "mi"]:
            H, pv = stats.kruskal(*[s[s.difficulty == d][m] for d in D])
            rho, prho = stats.spearmanr(s.difficulty.map(DMAP), s[m])
            rows.append(dict(corpus=c, paradigm=p, metric=m, H=H, p=pv, spearman_rho=rho, p_rho=prho))
    save(pd.DataFrame(rows), "difficulty_effect.csv")

    # 6. MI decomposition (also gives LLOC and Halstead volume for step 7)
    rows = []
    for _, r in comp.iterrows():
        with open(os.path.join(args.data_root, r.relpath), encoding="utf-8", errors="replace") as f:
            src = f.read()
        V, G, L, C = mi_parameters(src, True)
        rows.append(dict(halstead_volume=V, total_cc=G, lloc=L, comment_pct=C,
                         mi_recomputed=mi_compute(V, G, L, C), mi_no_comment=mi_compute(V, G, L, 0)))
    dec = pd.concat([comp.reset_index(drop=True), pd.DataFrame(rows)], axis=1)
    dec.to_csv(os.path.join(out, "mi_decomposition_per_artefact.csv"), index=False)
    summ = dec.groupby(["corpus", "paradigm"]).agg(
        comment_pct=("comment_pct", "mean"), lloc=("lloc", "mean"), halstead_volume=("halstead_volume", "mean"),
        total_cc=("total_cc", "mean"), mi=("mi", "mean"), mi_no_comment=("mi_no_comment", "mean"),
        pct_mi_no_comment_ge_65=("mi_no_comment", lambda x: (x >= 65).mean() * 100)).reset_index()
    save(summ, "mi_decomposition_summary.csv")
    rows = []
    for c, s in dec.groupby("corpus"):
        H0, p0 = stats.kruskal(*[s[s.paradigm == p].mi_no_comment for p in P])
        Hc, pc = stats.kruskal(*[s[s.paradigm == p].comment_pct for p in P])
        rho, prho = stats.spearmanr(s.comment_pct, s.mi)
        rows.append(dict(corpus=c, H_mi_no_comment=H0, p_mi_no_comment=p0, H_comment=Hc, p_comment=pc,
                         spearman_comment_vs_mi=rho, p_spearman=prho,
                         delta_conv_vs_agentic_no_comment=cliff(s[s.paradigm == "Conversational"].mi_no_comment, s[s.paradigm == "Agentic"].mi_no_comment),
                         delta_ctx_vs_agentic_no_comment=cliff(s[s.paradigm == "Contextual"].mi_no_comment, s[s.paradigm == "Agentic"].mi_no_comment)))
    save(pd.DataFrame(rows), "mi_decomposition_tests.csv")

    # 7. Stratification verification
    rows = []
    for c, s in dec.groupby("corpus"):
        for m in ["lloc", "halstead_volume", "cc_max"]:
            H, pv = stats.kruskal(*[s[s.difficulty == d][m] for d in D])
            rho, prho = stats.spearmanr(s.difficulty.map(DMAP), s[m])
            rows.append(dict(corpus=c, measure=m, n=len(s), **{f"median_{d}": s[s.difficulty == d][m].median() for d in D},
                             H=H, p=pv, spearman_rho=rho, p_rho=prho))
    save(pd.DataFrame(rows), "stratification_verification.csv")

    # 8. CC sensitivity: wrap module-level artefacts in a synthetic function
    fb = cc[cc.no_function_fallback]
    alt = comp.set_index("filename").cc_max.copy()
    for _, r in fb.iterrows():
        with open(os.path.join(args.data_root, r.relpath), encoding="utf-8", errors="replace") as f:
            src = f.read()
        wrapped = "def _module_body():\n" + "".join("    " + ln if ln.strip() else ln for ln in src.splitlines(True))
        blocks = cc_visit(wrapped)
        alt[r.filename] = max(b.complexity for b in blocks) if blocks else 1
    comp_alt = comp.assign(cc_wrapped=comp.filename.map(alt))
    rows = []
    for c, s in comp_alt.groupby("corpus"):
        H, pv = stats.kruskal(*[s[s.paradigm == p].cc_wrapped for p in P])
        rows.append(dict(corpus=c, n_fallback=int(fb[fb.corpus == c].shape[0]), H_wrapped=H, p_wrapped=pv))
    save(pd.DataFrame(rows), "cc_sensitivity.csv")

    # 9. Deviation, MI deficit test, violations per artefact
    rows = []
    for (c, p), s in comp.groupby(["corpus", "paradigm"]):
        ccv, miv = s[s.cc_max >= 10].cc_max, 65 - s[s.mi < 65].mi
        rows.append(dict(corpus=c, paradigm=p, n=len(s), cc_violators=len(ccv),
                         cc_max_mean_violators=ccv.mean() if len(ccv) else np.nan, cc_max_highest=ccv.max() if len(ccv) else np.nan,
                         mi_violators=len(miv), mi_deficit_mean=miv.mean() if len(miv) else np.nan,
                         mi_deficit_median=miv.median() if len(miv) else np.nan, mi_deficit_max=miv.max() if len(miv) else np.nan))
    save(pd.DataFrame(rows), "deviation.csv")
    rows = []
    for c, s in comp.groupby("corpus"):
        H, pv = stats.kruskal(*[(65 - s[s.paradigm == p].mi).clip(lower=0) for p in P])
        rows.append(dict(corpus=c, H=H, p=pv))
    save(pd.DataFrame(rows), "mi_deficit_kw.csv")
    comp["n_violated"] = (~comp.cc_ok).astype(int) + (~comp.mi_ok).astype(int) + (~comp.sast_ok).astype(int)
    save(comp.groupby(["corpus", "paradigm"]).n_violated.value_counts().unstack(fill_value=0).reset_index(), "violations_per_artefact.csv")

    # 10. Bandit rule breakdown (HIGH) and all-severity scan of Corpus B
    raw = json.load(open(f"{O}/04_sast/bandit_raw.json"))
    hi = pd.DataFrame([dict(file=os.path.basename(r["filename"]), test_id=r["test_id"], test_name=r["test_name"],
                            cwe=r.get("issue_cwe", {}).get("id")) for r in raw["results"] if r["issue_severity"] == "HIGH"])
    valid = set(comp.filename)
    hi = hi[hi.file.isin(valid)]
    hi["task"] = hi.file.str.extract(r"_(Easy|Med|Hard)_(S\d+)_").agg(" ".join, axis=1).str.replace("Med", "Medium")
    save(hi.groupby(["test_id", "test_name", "cwe", "task"]).size().rename("n_findings").reset_index(), "bandit_high_by_rule.csv")
    prac = comp[comp.corpus == "Practical"]
    files = [os.path.join(args.data_root, r) for r in prac.relpath]
    res = subprocess.run(["bandit", "-f", "json", "-q"] + files, capture_output=True, text=True)
    if res.returncode not in (0, 1):
        print("Bandit failed:", res.stderr, file=sys.stderr); sys.exit(1)
    allf = pd.DataFrame([dict(severity=r["issue_severity"], test_id=r["test_id"], test_name=r["test_name"])
                         for r in json.loads(res.stdout)["results"]])
    save(allf.groupby(["severity", "test_id", "test_name"]).size().rename("n_findings").reset_index()
         .sort_values(["severity", "n_findings"], ascending=[True, False]), "bandit_all_severity_summary.csv")
    print("\nCorpus B findings by severity:", allf.severity.value_counts().to_dict())

    # 11. Trade-off map
    tm = comp.groupby(["corpus", "paradigm"]).agg(mi_mean=("mi", "mean"), sast_high_total=("sast_high", "sum"),
                                                  full_compliance_pct=("full_ok", lambda x: x.mean() * 100)).reset_index()
    tm = tm.merge(gfr[["corpus", "paradigm", "gfr_pct"]], on=["corpus", "paradigm"])
    tm["reliability_pct"] = 100 - tm.gfr_pct
    save(tm, "tradeoff_map.csv")
    print(f"\nOutputs written to {out}/")


if __name__ == "__main__":
    main()
