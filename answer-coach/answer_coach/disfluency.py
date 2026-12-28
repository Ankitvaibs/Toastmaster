"""Find fillers, repeats, restarts and self-corrections in a timed word list."""
from __future__ import annotations

import re

FILLERS = {"um", "umm", "uh", "uhh", "uhm", "er", "erm", "ah", "ahh", "hmm", "hm", "mm", "eh"}
# Words that are fillers only sometimes. Counted separately, never as hard fillers.
SOFT_FILLERS = ["you know", "i mean", "sort of", "kind of", "basically", "actually",
                "literally", "like", "right", "okay so", "so yeah"]
SELF_CORRECTIONS = ["i mean", "sorry", "no wait", "let me rephrase", "or rather",
                    "what i mean is", "let me start again", "scratch that", "i should say",
                    "let me put it", "actually no"]
HEDGES = ["i think", "i guess", "maybe", "probably", "i'm not sure", "i am not sure",
          "kind of", "sort of", "i feel like", "i would say", "somewhat", "perhaps"]


def norm(t: str) -> str:
    return re.sub(r"[^a-z0-9']", "", t.lower())


def _phrase_hits(tokens: list[str], phrases: list[str]):
    hits = []
    for p in phrases:
        pt = p.split()
        k = len(pt)
        for i in range(len(tokens) - k + 1):
            if tokens[i:i + k] == pt:
                hits.append((i, p))
    return sorted(hits)


def _soft_like(words, tokens, i) -> bool:
    """'like' is a filler when set off by commas or a pause, not 'I like tea'."""
    prev = words[i - 1].text if i > 0 else ""
    cur = words[i].text
    if cur.endswith(",") or prev.endswith(","):
        return True
    if i > 0 and tokens[i - 1] in {"was", "is", "it's", "just", "and", "so", "um", "uh"}:
        return True
    return False


def analyse(words) -> dict:
    tokens = [norm(w.text) for w in words]
    marks: dict[int, list[str]] = {}

    def mark(i, kind):
        marks.setdefault(i, [])
        if kind not in marks[i]:
            marks[i].append(kind)

    fillers = []
    for i, t in enumerate(tokens):
        if t in FILLERS:
            fillers.append(i)
            mark(i, "filler")

    soft = []
    for i, p in _phrase_hits(tokens, SOFT_FILLERS):
        if p == "like" and not _soft_like(words, tokens, i):
            continue
        if p in ("right", "actually", "basically", "literally") and not words[i].text.endswith(","):
            # only when said as a tag: "right," / "basically,"
            if not (i == 0 or words[i - 1].text.endswith((".", ",", "?"))):
                continue
        soft.append((i, p))
        for j in range(i, i + len(p.split())):
            mark(j, "soft")

    # Repeats and restarts: the same 1-3 word run said again within a few words.
    content_idx = [i for i, t in enumerate(tokens) if t and t not in FILLERS]
    ct = [tokens[i] for i in content_idx]
    repeats, restarts = [], []
    used = set()
    for a in range(len(ct)):
        if a in used:
            continue
        found = False
        for k in (3, 2):
            if a + 2 * k > len(ct):
                continue
            for gap in range(0, 4):  # words in between (an abandoned fragment)
                b = a + k + gap
                if b + k > len(ct):
                    break
                if ct[a:a + k] == ct[b:b + k]:
                    first = [content_idx[x] for x in range(a, b)]
                    restarts.append({"at": words[content_idx[a]].start,
                                     "said": " ".join(words[i].text for i in first),
                                     "then": " ".join(words[content_idx[x]].text for x in range(b, b + k))})
                    for i in first:
                        mark(i, "restart")
                    used.update(range(a, b))
                    found = True
                    break
            if found:
                break
        if not found and a + 1 < len(ct) and ct[a] == ct[a + 1] and ct[a] not in {"that", "had", "very"}:
            repeats.append({"at": words[content_idx[a]].start, "word": words[content_idx[a]].text})
            mark(content_idx[a], "repeat")
            used.add(a)

    # "I was going to, I went to": a clause dropped at a comma and begun again
    # with the same opening word.
    OPENERS = {"i", "we", "they", "he", "she", "it", "you", "the", "my", "our", "this", "that", "so"}
    for a in range(len(ct) - 2):
        if a in used or ct[a] not in OPENERS:
            continue
        ia = content_idx[a]
        if ia > 0 and not words[ia - 1].text.endswith((".", ",", "?", "!")) and tokens[ia - 1] not in FILLERS:
            continue
        for b in range(a + 2, min(a + 7, len(ct))):
            ib = content_idx[b]
            if ct[b] == ct[a] and words[ib - 1].text.endswith((",", "-", "—")) and b not in used:
                if b + 1 < len(ct) and a + 1 < len(ct) and ct[a + 1] == ct[b + 1]:
                    break  # same words again: already counted as a repeat
                first = [content_idx[x] for x in range(a, b)]
                restarts.append({"at": words[ia].start,
                                 "said": " ".join(words[i].text for i in first),
                                 "then": " ".join(words[content_idx[x]].text for x in range(b, min(b + 3, len(ct))))})
                for i in first:
                    mark(i, "restart")
                used.update(range(a, b))
                break

    cutoffs = []
    for i, w in enumerate(words):
        if w.text.rstrip(",.").endswith(("-", "—")):
            cutoffs.append({"at": w.start, "word": w.text})
            mark(i, "restart")

    corrections = []
    for i, p in _phrase_hits(tokens, SELF_CORRECTIONS):
        corrections.append({"at": words[i].start, "phrase": p})
        for j in range(i, i + len(p.split())):
            mark(j, "correction")

    hedges = [{"at": words[i].start, "phrase": p} for i, p in _phrase_hits(tokens, HEDGES)]

    filler_counts: dict[str, int] = {}
    for i in fillers:
        filler_counts[tokens[i]] = filler_counts.get(tokens[i], 0) + 1
    soft_counts: dict[str, int] = {}
    for _, p in soft:
        soft_counts[p] = soft_counts.get(p, 0) + 1

    return {
        "fillers": [{"at": words[i].start, "word": words[i].text} for i in fillers],
        "filler_counts": filler_counts,
        "soft_fillers": [{"at": words[i].start, "phrase": p} for i, p in soft],
        "soft_counts": soft_counts,
        "repeats": repeats,
        "restarts": restarts + cutoffs,
        "self_corrections": corrections,
        "hedges": hedges,
        "marks": marks,
    }
