# Replication Package

**GenAI-CodeCorpus V1** is a dataset of 540 Python code artefacts generated entirely by Generative AI systems (ChatGPT-4, GitHub Copilot, and Google Antigravity), covering 60 algorithmic and practical programming tasks across three difficulty levels and three generation iterations each. It was built as the empirical corpus for the thesis below, to evaluate and compare the structural code quality produced by different AI interaction paradigms.

Amilia Fatimatul Hamidah, Master's thesis, Departemen Teknik Informatika, Institut Teknologi Sepuluh Nopember (ITS), 2026.

This package reproduces every quantitative result in the thesis from the 540 raw Python artefacts in `data/Dataset-Corpus/`:
3 interaction paradigms × 2 corpora × 3 difficulty strata × 10 tasks × 3 generation iterations.
Each metric has its own numbered step under `scripts/`. Each step reads the CSV output of the previous step, never a reported number, so the chain from raw `.py` files to every table can be checked one metric at a time.

## Repository structure

```
.
├── data/
│   ├── Dataset-Corpus/                 # the 540 raw generated artefacts (unmodified)
│   │   ├── Soal-Algoritmic/            # Corpus A: 30 LeetCode problems
│   │   │   ├── Conversational - ChatGPT/
│   │   │   ├── Contextual - GithubCopilot/
│   │   │   └── Agentic - Antigravity/
│   │   └── Soal-Practical/             # Corpus B: 30 practical system-level tasks
│   │       ├── Conversational - GPT/
│   │       ├── Contextual - GithubCopilot/
│   │       └── Agentic - Antigravity/
│   └── prompts/
│       ├── CorpusA_problem_catalog.csv # the 30 LeetCode problems (thesis Lampiran 1)
│       ├── CorpusB_task_catalog.csv    # the 30 practical tasks, domain, target pattern, CWE (thesis Lampiran 2)
│       └── CorpusB_Tasks_and_Prompts.docx  # full specification and the three paradigm prompts of every Corpus B task
├── scripts/
│   ├── 00_inventory/        # filenames -> structured metadata
│   ├── 01_gfr/              # Generation Failure Rate (Eq. 2.5)
│   ├── 02_cc/               # Cyclomatic Complexity (Eq. 2.1)
│   ├── 03_mi/               # Maintainability Index (Eq. 2.2), Dunn + Cliff's delta
│   ├── 04_sast/             # Bandit HIGH-severity findings (Eq. 2.4)
│   ├── 05_iso_compliance/   # compliance with the ISO/IEC 25010:2023-derived thresholds
│   └── 06_supplementary/    # normality, stratum tests, stratification check, MI decomposition, deviation, trade-off map
├── outputs/                 # CSVs produced by run_all.sh, one folder per step
├── requirements.txt
├── run_all.sh
└── README.md
```

Artefact file names follow `[Paradigm]_[Difficulty]_S[task]_I[iteration].py`, with the prefix `Practical_` for Corpus B
(`GPT`/`GC`/`AG` = Conversational/Contextual/Agentic in Corpus B; `GPT`/`Cop`/`Antigravity` in Corpus A; `Med` = Medium).

## Environment

```bash
python3.11 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

**Use Python 3.11.** Radon 6.0.1 counts logical lines (LLOC) from the interpreter's tokenizer. From Python 3.12 onwards (PEP 701), a format specification inside an f-string, such as `f"{x:.4f}"`, is tokenized differently and Radon counts extra logical lines. On Python 3.13 this lowers MI by up to 0.62 points on 38 Corpus B artefacts and changes the Corpus B Kruskal-Wallis statistic for MI from H = 30.05 to H = 29.31. No compliance status and no test conclusion changes, but the exact numbers in the thesis require Python 3.11. `run_all.sh` prints a warning on any other version.

Bandit is pinned to 1.8.6, because a newer release can add or remove rules and shift which findings are classified HIGH.

## Running

```bash
./run_all.sh
```

or one step at a time, e.g. `cd scripts/03_mi && python3 compute_mi.py` (every script accepts `--help`).

## Measurement conventions

1. **Generation failure.** An artefact counts as a generation failure when `ast.parse()` raises `SyntaxError`, or when it parses but contains no executable statement (an empty file or a docstring only). Three Corpus B Contextual artefacts fail: `Practical_GC_Med_S5_I3.py` (syntax error) and `Practical_GC_Hard_S2_I2.py`, `Practical_GC_Hard_S2_I3.py` (empty files). They are counted in GFR and excluded from CC, MI, SAST and compliance, which therefore use 537 artefacts (Corpus B Contextual n = 87).
2. **GFR test.** Expected counts in the Corpus B failure table are 1 per paradigm, so Pearson's chi-square (χ²(2) = 6.07, p = 0.048) is invalid. The decision test is the exact Fisher-Freeman-Halton test (p = 0.109), computed in step 01.
3. **CC of module-level scripts.** Radon's `cc_visit()` measures only function, method and class bodies. The 24 valid artefacts written as module-level scripts (all in Corpus B: 16 Conversational, 2 Contextual, 6 Agentic) receive `cc_max = 1` and are flagged in `no_function_fallback`. Wrapping their module body in a synthetic function gives H(2) = 0.73, p = 0.695 for Corpus B (`06_supplementary/cc_sensitivity.csv`), so the conclusion that CC does not differ by paradigm holds either way.
4. **MI comment term.** Radon's four-component MI includes a comment term, and docstrings count as comments. Step 06 recomputes MI with the comment term set to zero to separate documentation from code structure.
5. **MI threshold scale.** The MI ≥ 65 threshold comes from the original 0–171 scale, whereas Radon normalises MI to 0–100. Applying 65 on the normalised scale is stricter than the original meaning, so MI compliance is read as a relative comparison between paradigms.
6. **Statistical tests.** All proportion tests use Pearson's chi-square without continuity correction. Pairwise comparisons use Dunn's test with Bonferroni correction and Cliff's delta (|δ| < 0.147 negligible, < 0.33 small, < 0.474 medium, ≥ 0.474 large).

## Where each thesis result comes from

| Thesis result | Output file |
|---|---|
| Tabel 4.1, artefact counts | `outputs/00_inventory/inventory.csv`, `outputs/01_gfr/gfr_per_artefact.csv` |
| Sub-bab 4.1.1, verifikasi stratifikasi (LLOC, Halstead volume, CC max by difficulty) | `outputs/06_supplementary/stratification_verification.csv` |
| Tabel 4.3, Shapiro-Wilk | `outputs/06_supplementary/shapiro_wilk.csv` |
| Tabel 4.4, descriptive CC and MI | `outputs/02_cc/cc_descriptive.csv`, `outputs/03_mi/mi_descriptive.csv`, `outputs/06_supplementary/descriptive_median_iqr.csv` |
| Sub-bab 4.3.1, CC tests | `outputs/02_cc/cc_kruskalwallis.csv`, `outputs/06_supplementary/cc_dunn_cliffsdelta.csv`, `difficulty_effect.csv` |
| Tabel 4.5, MI Dunn and Cliff's delta | `outputs/03_mi/mi_kruskalwallis.csv`, `outputs/03_mi/mi_dunn_cliffsdelta.csv` |
| Tabel 4.6, MI by difficulty | `outputs/03_mi/mi_by_difficulty.csv`, `outputs/06_supplementary/kw_by_stratum.csv` |
| Tabel 4.7, MI decomposition | `outputs/06_supplementary/mi_decomposition_summary.csv`, `mi_decomposition_tests.csv` |
| Sub-bab 4.4, SAST and Tabel 4.8 | `outputs/04_sast/sast_summary.csv`, `sast_chisquare.csv`, `outputs/06_supplementary/bandit_high_by_rule.csv` |
| Tabel 4.9, GFR | `outputs/01_gfr/gfr_summary.csv`, `gfr_by_difficulty.csv`, `gfr_chisquare.csv` |
| Tabel 4.10, compliance | `outputs/05_iso_compliance/table6_compliance.csv`, `compliance_chisquare.csv` |
| Sub-bab 4.6.2, sources of violations and Tabel 4.11 | `outputs/05_iso_compliance/failure_breakdown.csv`, `outputs/06_supplementary/violations_per_artefact.csv` |
| Tabel 4.12, deviation | `outputs/06_supplementary/deviation.csv`, `mi_deficit_kw.csv` |
| Gambar 4.7 and Tabel 4.13, trade-off map | `outputs/06_supplementary/tradeoff_map.csv` |
| Sub-bab 4.9, CC sensitivity | `outputs/06_supplementary/cc_sensitivity.csv` |
| Lampiran 5 | `shapiro_wilk.csv`, `kw_by_stratum.csv`, `dunn_cliff_by_stratum.csv` (all in `outputs/06_supplementary/`) |
| Lampiran 6 | `outputs/06_supplementary/bandit_high_by_rule.csv`, `bandit_all_severity_summary.csv` |

## Key results for a quick check

| Result | Value |
|---|---|
| Generation failures | 3 of 540 (Corpus B Contextual 3/90 = 3.33%); exact p = 0.109 |
| CC, Kruskal-Wallis | Corpus A H(2) = 5.87, p = 0.053; Corpus B H(2) = 0.66, p = 0.719 |
| MI, Kruskal-Wallis | Corpus A H(2) = 15.80; Corpus B H(2) = 30.05; both p < 0.001 |
| MI, Conversational vs Agentic, Corpus B | Cliff's δ = −0.494 (large) |
| MI without comment term | Corpus A H(2) = 2.01, p = 0.366; Corpus B H(2) = 36.30, p < 0.001 (Agentic lowest) |
| SAST HIGH, Corpus B | 18.89% / 20.69% / 20.00%; χ²(2) = 0.092, p = 0.955 |
| Bandit findings, Corpus B, all severities | 62 HIGH, 121 MEDIUM, 108 LOW |
| Full compliance | Corpus A 22.22% / 13.33% / 32.22%; Corpus B 26.67% / 41.38% / 60.00% |
| Share of the 489 criterion violations | MI 67.7%, CC 21.5%, SAST 10.8% |
| Stratification check, Corpus B | LLOC H(2) = 38.37; Halstead volume H(2) = 19.19; CC max H(2) = 13.00 (p = 0.0015) |

Percentages are listed as Conversational / Contextual / Agentic.

## Notes on the data

- The artefacts are stored exactly as generated, without edits.
- Corpus A problem statements are LeetCode content and are not redistributed here; `CorpusA_problem_catalog.csv` lists the problems so they can be retrieved from the platform. Every Corpus A paradigm received the same prompt (thesis Sub-bab 3.3.3).
- Corpus B tasks were written by the researcher. `CorpusB_Tasks_and_Prompts.docx` contains the full specification and the exact prompt given to each paradigm, and `CorpusB_task_catalog.csv` maps each task to its target insecure pattern and CWE category. Most Corpus B specifications state the insecure construct explicitly, so SAST results compare paradigms under identical specifications and do not estimate how often AI code is vulnerable in general.

## Citation

If you use this package, please cite the thesis:

Hamidah, A. F. (2026). *Evaluasi Empiris Kualitas Kode Generative AI: Studi Komparatif Multidimensi Antarparadigma Interaksi* [Master's thesis, Institut Teknologi Sepuluh Nopember].

## License and copyright

This corpus and its accompanying analysis code (GenAI-CodeCorpus V1) are registered as Hak Cipta (copyright) in Indonesia and transferred to **Institut Teknologi Sepuluh Nopember (ITS)** via a Surat Pengalihan Hak Cipta, for recordal at the Direktorat Jenderal Kekayaan Intelektual (DJKI), Ministry of Law and Human Rights of the Republic of Indonesia.

This repository is published publicly **for transparency and independent verification/replication of the thesis results only** (the purpose stated as "Link Ciptaan" on the copyright registration form). Publication here does not grant any license to reuse, redistribute, or modify the contents. All rights are reserved by ITS and the authors. For any use beyond viewing and running the scripts to verify the reported results, please contact Kantor Transfer Teknologi, Direktorat Inovasi dan Kawasan Sains Teknologi, ITS, or the corresponding author.

Corpus A problem statements originate from LeetCode and remain the property of their respective owner; they are not redistributed here (see "Notes on the data" above).
