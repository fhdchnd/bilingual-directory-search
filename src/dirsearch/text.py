"""Tokenizer that works across scripts: Latin words, and CJK unigrams plus bigrams."""
from __future__ import annotations
import re
from .script import normalize, is_cjk

_WORD = re.compile(r"[a-z0-9]+")
STOP = {"a", "an", "the", "in", "near", "me", "for", "and", "or", "of", "to", "who", "with", "speaking", "speaks", "this", "week", "i", "need", "want", "find", "best", "good"}


def _stem(w: str) -> str:
    if len(w) > 4 and w.endswith("ies"):
        return w[:-3] + "y"
    if len(w) > 3 and w.endswith("s") and not w.endswith("ss"):
        return w[:-1]
    return w


def tokens(text: str) -> list[str]:
    t = normalize(text)
    out: list[str] = []
    run: list[str] = []

    def flush():
        if run:
            out.extend(run)
            out.extend(a + b for a, b in zip(run, run[1:]))
            run.clear()

    i = 0
    while i < len(t):
        ch = t[i]
        if is_cjk(ch):
            run.append(ch)
            i += 1
            continue
        flush()
        m = _WORD.match(t, i)
        if m:
            w = m.group(0)
            if w not in STOP:
                out.append(_stem(w))
            i = m.end()
        else:
            i += 1
    flush()
    return out
