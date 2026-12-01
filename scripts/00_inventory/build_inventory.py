#!/usr/bin/env python3
"""
Step 00 - Build dataset inventory.

Walks data/Dataset-Corpus and parses each artefact's filename into
structured metadata (paradigm, corpus, difficulty, task id, iteration).
This inventory is the single source of truth every later step reads from,
so paradigm/corpus/difficulty labels are parsed exactly once and stay
consistent across all downstream computations.

Usage:
    python build_inventory.py [--data-root ../../data/Dataset-Corpus] [--out ../../outputs/00_inventory/inventory.csv]
"""
import argparse
import csv
import os
import re
import sys

# Each (sub-folder name) maps to a (paradigm, corpus) pair exactly as organised
# in the dataset. Edit this map if the folder names in data/ ever change.
FOLDER_MAP = {
    "Soal-Algoritmic/Conversational - ChatGPT": ("Conversational", "Algorithmic"),
    "Soal-Algoritmic/Contextual - GithubCopilot": ("Contextual", "Algorithmic"),
    "Soal-Algoritmic/Agentic - Antigravity": ("Agentic", "Algorithmic"),
    "Soal-Practical/Conversational - GPT": ("Conversational", "Practical"),
    "Soal-Practical/Contextual - GithubCopilot": ("Contextual", "Practical"),
    "Soal-Practical/Agentic - Antigravity": ("Agentic", "Practical"),
}

DIFF_MAP = {"Easy": "Easy", "Med": "Medium", "Hard": "Hard"}
FNAME_PATTERN = re.compile(r".*_(Easy|Med|Hard)_S(\d+)_I(\d+)\.py$")


def build_inventory(data_root):
    rows = []
    problems = []
    for rel_folder, (paradigm, corpus) in FOLDER_MAP.items():
        full_folder = os.path.join(data_root, rel_folder)
        if not os.path.isdir(full_folder):
            problems.append(f"Missing folder: {full_folder}")
            continue
        for fn in sorted(os.listdir(full_folder)):
            if not fn.endswith(".py"):
                continue
            m = FNAME_PATTERN.match(fn)
            if not m:
                problems.append(f"Filename did not match expected pattern: {fn}")
                continue
            difficulty, task, iteration = m.group(1), int(m.group(2)), int(m.group(3))
            rows.append({
                "paradigm": paradigm,
                "corpus": corpus,
                "difficulty": DIFF_MAP[difficulty],
                "task": task,
                "iteration": iteration,
                "filename": fn,
                "relpath": os.path.join(rel_folder, fn),
            })
    return rows, problems


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data-root", default="../../data/Dataset-Corpus",
                     help="Path to the Dataset-Corpus folder")
    ap.add_argument("--out", default="../../outputs/00_inventory/inventory.csv",
                     help="Where to write the inventory CSV")
    args = ap.parse_args()

    rows, problems = build_inventory(args.data_root)

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["paradigm", "corpus", "difficulty", "task", "iteration", "filename", "relpath"])
        writer.writeheader()
        writer.writerows(rows)

    print(f"Inventory written to {args.out}")
    print(f"Total artefacts found: {len(rows)} (expected: 540)")

    from collections import Counter
    counts = Counter((r["paradigm"], r["corpus"]) for r in rows)
    print("\nCounts per paradigm x corpus (expected: 90 each):")
    for k, v in sorted(counts.items()):
        print(f"  {k}: {v}")

    if problems:
        print("\nWARNINGS:", file=sys.stderr)
        for p in problems:
            print(f"  - {p}", file=sys.stderr)

    if len(rows) != 540:
        print("\n*** WARNING: expected 540 artefacts (3 paradigms x 2 corpora x 3 difficulties x 10 tasks x 3 iterations). ***",
              file=sys.stderr)


if __name__ == "__main__":
    main()
