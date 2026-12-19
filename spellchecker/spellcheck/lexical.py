"""Character-level (lexical) evidence: edit distance, edit operations, phonetics.

The distance used is the Optimal String Alignment (restricted
Damerau-Levenshtein) distance.  It counts the four classic error types of
Damerau (1964) as one edit each:

    insertion      "recceive" -> "receive"   (an extra letter was typed)
    deletion       "recive"   -> "receive"   (a letter was left out)
    substitution   "receide"  -> "receive"   (a wrong letter was typed)
    transposition  "recieve"  -> "receive"   (two adjacent letters swapped)

The back-trace of the dynamic-programming table is kept, so the explanation
component can say *which* letters were changed instead of only quoting a number.
"""
from __future__ import annotations

from functools import lru_cache
from typing import List, Tuple

try:  # jellyfish gives Metaphone; a built-in Soundex is the fallback.
    import jellyfish

    _HAVE_JELLYFISH = True
except Exception:  # pragma: no cover - depends on the environment
    jellyfish = None
    _HAVE_JELLYFISH = False


def osa_alignment(source: str, target: str) -> Tuple[int, List[dict]]:
    """Return (distance, operations) turning the typed word into the candidate.

    Operations describe the *error the writer made*, e.g. for
    source="recieve", target="receive" -> one transposition of "ie".
    """
    n, m = len(source), len(target)
    d = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        d[i][0] = i
    for j in range(m + 1):
        d[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            cost = 0 if source[i - 1] == target[j - 1] else 1
            best = min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + cost)
            if (i > 1 and j > 1 and source[i - 1] == target[j - 2]
                    and source[i - 2] == target[j - 1]
                    and source[i - 1] != source[i - 2]):
                best = min(best, d[i - 2][j - 2] + 1)
            d[i][j] = best

    ops: List[dict] = []
    i, j = n, m
    while i > 0 or j > 0:
        if (i > 1 and j > 1 and source[i - 1] == target[j - 2]
                and source[i - 2] == target[j - 1]
                and source[i - 1] != source[i - 2]
                and d[i][j] == d[i - 2][j - 2] + 1):
            ops.append({"type": "transposition", "typed": source[i - 2:i],
                        "intended": target[j - 2:j], "position": i - 2})
            i, j = i - 2, j - 2
        elif i > 0 and j > 0 and source[i - 1] == target[j - 1] and d[i][j] == d[i - 1][j - 1]:
            i, j = i - 1, j - 1
        elif i > 0 and j > 0 and d[i][j] == d[i - 1][j - 1] + 1:
            ops.append({"type": "substitution", "typed": source[i - 1],
                        "intended": target[j - 1], "position": i - 1})
            i, j = i - 1, j - 1
        elif i > 0 and d[i][j] == d[i - 1][j] + 1:
            # the writer typed a letter that is not in the intended word
            ops.append({"type": "insertion", "typed": source[i - 1],
                        "intended": "", "position": i - 1})
            i -= 1
        else:
            # the writer left out a letter of the intended word
            ops.append({"type": "deletion", "typed": "",
                        "intended": target[j - 1], "position": i})
            j -= 1
    ops.reverse()
    return d[n][m], ops


@lru_cache(maxsize=200000)
def osa_distance(source: str, target: str) -> int:
    return osa_alignment(source, target)[0]


def lexical_similarity(source: str, target: str) -> float:
    """1 - distance / length of the longer word, in [0, 1]."""
    if not source and not target:
        return 1.0
    return 1.0 - osa_distance(source, target) / float(max(len(source), len(target)))


_SOUNDEX = {c: str(d) for d, letters in enumerate(
    ["", "bfpv", "cgjkqsxz", "dt", "l", "mn", "r"]) for c in letters}


def soundex(word: str) -> str:
    word = "".join(c for c in word.lower() if c.isalpha())
    if not word:
        return ""
    out, last = word[0].upper(), _SOUNDEX.get(word[0], "")
    for c in word[1:]:
        code = _SOUNDEX.get(c, "")
        if code and code != last:
            out += code
        if c not in "hw":
            last = code
    return (out + "000")[:4]


@lru_cache(maxsize=200000)
def phonetic_code(word: str) -> str:
    """Metaphone code (pronunciation key); Soundex when jellyfish is missing."""
    word = "".join(c for c in word.lower() if c.isalpha())
    if not word:
        return ""
    if _HAVE_JELLYFISH:
        try:
            return jellyfish.metaphone(word)
        except Exception:
            pass
    return soundex(word)


def phonetic_similarity(source: str, target: str) -> float:
    """1.0 same pronunciation key, 0.5 keys one edit apart, else 0."""
    a, b = phonetic_code(source), phonetic_code(target)
    if not a or not b:
        return 0.0
    if a == b:
        return 1.0
    if osa_distance(a, b) == 1:
        return 0.5
    return 0.0


def describe_operations(ops: List[dict]) -> str:
    """Plain-English description of the edit operations."""
    if not ops:
        return "no character changes"
    parts = []
    for op in ops:
        t = op["type"]
        if t == "transposition":
            parts.append("the adjacent letters '%s' were swapped (should be '%s')"
                         % (op["typed"], op["intended"]))
        elif t == "substitution":
            parts.append("'%s' was typed in place of '%s'" % (op["typed"], op["intended"]))
        elif t == "insertion":
            parts.append("an extra '%s' was typed" % op["typed"])
        else:
            parts.append("the letter '%s' was left out" % op["intended"])
    return "; ".join(parts)
