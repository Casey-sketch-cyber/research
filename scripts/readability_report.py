#!/usr/bin/env python3
"""Readability report for a Markdown manuscript (prose only).

Usage: python scripts/readability_report.py paper/plos_one/manuscript.md [--section "3."]

Reports per section: words, mean and max sentence length, share of sentences
over 35 words, numbers per 100 words, and counts of technical labels in prose.
Tables, figure/table captions, display equations and list markers are skipped.
"""
import re, sys, statistics

LABELS = [r"\bS0\b", r"\bS1\b", r"\bS2\b", r"\\Delta\\text\{EA\}|ΔEA", r"A_\{\\min\}|A_min",
          r"\bFCI\b", r"FCI\}_q|FCI_q", r"\bTB\b", r"\bD[1-6]\b", r"\bidentified\b",
          r"\bbound-only\b", r"\bsupport\b", r"\bshells?\b"]

def prose_blocks(text):
    body = text.split("## 1. Introduction", 1)[-1]
    body = re.split(r"\n## Acknowledg|\n---\n", body)[0]
    sec = "Introduction"
    for blk in body.split("\n\n"):
        b = blk.strip()
        if not b:
            continue
        if b.startswith("#"):
            sec = b.lstrip("# ").splitlines()[0]
            continue
        if b.startswith(("|", "**Figure", "**Table", "$$")):
            continue
        yield sec, b

def sentences(b):
    b = re.sub(r"\[@[^\]]+\]", "", b)
    b = re.sub(r"\$[^$]*\$", "X", b)
    b = re.sub(r"^\s*(\d+\.|-)\s+", "", b, flags=re.M)
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z(])", b)
    return [p for p in parts if len(p.split()) > 2]

def main():
    path = sys.argv[1]
    only = sys.argv[sys.argv.index("--section") + 1] if "--section" in sys.argv else None
    text = open(path, encoding="utf-8").read()
    rows, allL = {}, []
    for sec, b in prose_blocks(text):
        if only and not sec.startswith(only):
            continue
        key = sec.split(" ")[0].rstrip(".")
        top = key.split(".")[0]
        r = rows.setdefault(top, {"w": 0, "L": [], "n": 0, "lab": 0})
        S = sentences(b)
        L = [len(s.split()) for s in S]
        r["L"] += L; allL += L
        clean = re.sub(r"\[@[^\]]+\]", "", b)
        r["w"] += len(clean.split())
        r["n"] += len(re.findall(r"(?<![\w.])\d[\d,]*\.?\d*", clean))
        r["lab"] += sum(len(re.findall(p, clean)) for p in LABELS)
    print(f"{'Section':10s} {'words':>6s} {'meanSL':>7s} {'maxSL':>6s} {'>35w':>6s} {'num/100w':>9s} {'labels/100w':>12s}")
    for k, r in rows.items():
        if not r["L"]:
            continue
        print(f"{k:10s} {r['w']:6d} {statistics.mean(r['L']):7.1f} {max(r['L']):6d} "
              f"{sum(x > 35 for x in r['L']) / len(r['L']):6.0%} {100 * r['n'] / r['w']:9.1f} {100 * r['lab'] / r['w']:12.1f}")
    if allL:
        print(f"{'ALL':10s} {sum(r['w'] for r in rows.values()):6d} {statistics.mean(allL):7.1f} {max(allL):6d} "
              f"{sum(x > 35 for x in allL) / len(allL):6.0%}")

if __name__ == "__main__":
    main()
