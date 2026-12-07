"""Retrieval eval on a fixed query set: recall@3 and MRR.

    python eval/run_eval.py            # prints a table and the summary
The queries mix English, Traditional and Simplified Chinese on purpose. A change
that helps one script and hurts another shows up here before it ships."""
from __future__ import annotations
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from dirsearch import DirectoryIndex, load_listings  # noqa: E402


def evaluate(k: int = 3, verbose: bool = False) -> dict:
    idx = DirectoryIndex(load_listings(ROOT / "data/listings.json"))
    rows = [json.loads(l) for l in (ROOT / "eval/queries.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    recalls, rr, fails = [], [], []
    for r in rows:
        got = [h.listing.id for h in idx.search(r["q"], k=10)]
        rel = set(r["relevant"])
        top = got[:k]
        recall = len(rel & set(top)) / min(len(rel), k)
        first = next((i for i, g in enumerate(got, 1) if g in rel), None)
        recalls.append(recall); rr.append(1 / first if first else 0.0)
        if recall < 1: fails.append((r["q"], top, sorted(rel)))
        if verbose:
            print(f"{recall:4.2f}  {r['q']:<40} top{k}={top}")
    out = {"queries": len(rows), f"recall@{k}": round(sum(recalls) / len(rows), 3), "mrr": round(sum(rr) / len(rows), 3), "misses": fails}
    return out


if __name__ == "__main__":
    res = evaluate(verbose=True)
    print(json.dumps({k: v for k, v in res.items() if k != "misses"}))
    for m in res["misses"]:
        print("miss:", m)
