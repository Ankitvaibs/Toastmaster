"""Content checks: is the main point up front, how is the answer built, and a
stronger opening made only from the speaker's own words.

These are rule-based checks. They look for signals, they do not understand the
answer. The report also prints a ready-made prompt for a deeper review by Claude.
"""
from __future__ import annotations

import re

from .delivery import sentences
from .disfluency import FILLERS, norm

STOP = set("""a an the and or but so to of in on at for with by from as is are was were be been being
i me my we our you your he she they them it its this that these those there here what which who whom
whose when where why how do does did done have has had can could would should will shall may might
must not no yes if then than just also very really about into out up down over under again more most
some any all each both few other such only own same too s t don didn doesn isn wasn aren weren
um uh like well okay ok yeah let tell give question""".split())

PREAMBLE = ["great question", "good question", "interesting question", "let me think",
            "that's a tough one", "that is a tough one", "it depends", "there are many",
            "there are a lot", "before i answer", "to give some context", "to give you some context",
            "let me start by", "first of all let me", "how do i put this", "where do i start",
            "to be honest", "honestly speaking", "so basically", "basically", "well",
            "i would like to start", "i'd like to start", "thank you for the question"]

ANSWER_SIGNALS = ["my answer", "the answer", "in short", "the main", "the key", "the biggest",
                  "the most important", "the reason", "that's why", "which is why", "so the",
                  "i chose", "i decided", "i would", "i'd", "i led", "i built", "i think the",
                  "the result", "my view", "i believe", "i recommend", "we should", "yes", "no",
                  "the short answer", "bottom line", "my strength", "my weakness", "what i did"]

SIGNPOSTS = {"first": "first", "firstly": "first", "second": "second", "secondly": "second",
             "third": "third", "finally": "finally", "for example": "example",
             "for instance": "example", "because": "reason", "as a result": "result",
             "the result": "result", "so that": "result", "in short": "summary",
             "to sum up": "summary", "overall": "summary", "in summary": "summary",
             "that's why": "summary", "which is why": "summary"}

LEAD_INS = {"so", "and", "but", "well", "basically", "actually", "okay", "ok", "right", "yeah",
            "now", "see", "like", "um", "uh"}


def stem(w: str) -> str:
    for suf in ("ing", "ed", "es", "s", "ly"):
        if len(w) > len(suf) + 3 and w.endswith(suf):
            return w[: -len(suf)]
    return w


def keywords(text: str) -> set[str]:
    return {stem(t) for t in (norm(x) for x in text.split()) if t and t not in STOP and len(t) > 2}


def has(phrases, text_l: str):
    return [p for p in phrases if re.search(r"(^|\W)" + re.escape(p) + r"($|\W)", text_l)]


def clean_sentence(idx, words, marks) -> str:
    """The sentence as he said it, minus fillers, repeats and abandoned restarts."""
    keep = []
    for i in idx:
        kinds = marks.get(i, [])
        if "filler" in kinds or "restart" in kinds or "repeat" in kinds:
            continue
        if "soft" in kinds and norm(words[i].text) in {"like", "basically", "actually", "literally"}:
            continue
        keep.append(words[i].text)
    while keep and norm(keep[0]) in LEAD_INS:
        keep.pop(0)
    s = " ".join(keep)
    s = re.sub(r"\s+([,.?!])", r"\1", s)
    s = re.sub(r",\s*,", ",", s).strip(" ,")
    if s:
        s = s[0].upper() + s[1:]
        if s[-1] not in ".?!":
            s += "."
    return s


def analyse(question: str, words, marks) -> dict:
    groups = sentences(words)
    qk = keywords(question)
    yesno = bool(re.match(r"\s*(do|does|did|is|are|was|were|can|could|would|should|will|have|has)\b",
                          question.lower()))
    sents = []
    for n, g in enumerate(groups):
        raw = " ".join(words[i].text for i in g)
        cleaned = clean_sentence(g, words, marks)
        low = " " + cleaned.lower() + " "
        k = keywords(cleaned)
        overlap = len(k & qk) / max(1, min(len(qk), 6)) if qk else 0.0
        signals = has(ANSWER_SIGNALS, low)
        pre = has(PREAMBLE, " " + raw.lower() + " ")
        score = overlap + 0.6 * min(len(signals), 2)
        if yesno and re.match(r"\s*(yes|no|yeah|absolutely|definitely|not really)\b", low):
            score += 1.0
        if pre:
            score -= 0.8
        if len(k) < 2:
            score -= 0.5
        sents.append({"n": n + 1, "start": words[g[0]].start, "raw": raw, "clean": cleaned,
                      "overlap": round(overlap, 2), "signals": signals, "preamble": pre,
                      "score": round(score, 2), "words": len(g)})

    if not sents:
        return {"sentences": [], "main_point": None}

    best = max(sents, key=lambda s: (s["score"], -s["n"]))
    up_front = best["n"] <= 2
    preamble_first = bool(sents[0]["preamble"]) or sents[0]["score"] < 0.3
    first_on_topic = next((s for s in sents if s["overlap"] > 0 and not s["preamble"]), None)

    full_low = " " + " ".join(s["clean"].lower() for s in sents) + " "
    found = {}
    for p, kind in SIGNPOSTS.items():
        if re.search(r"(^|\W)" + re.escape(p) + r"($|\W)", full_low):
            found.setdefault(kind, []).append(p)
    last = sents[-1]
    wraps_up = bool(has(["in short", "to sum up", "overall", "so that's", "that's why",
                         "which is why", "in summary", "so yes", "so no"], " " + last["clean"].lower() + " ")) \
        or (len(sents) > 2 and len(keywords(last["clean"]) & keywords(best["clean"])) >= 2)

    # Stronger opening: his main-point sentence, cleaned, then his first reason or example.
    opening = [best["clean"]]
    for s in sents:
        if s["n"] != best["n"] and has(["because", "for example", "for instance", "the reason"],
                                       " " + s["clean"].lower() + " "):
            opening.append(s["clean"])
            break
    opening_text = " ".join(o for o in opening if o)
    his_words = {norm(w.text) for w in words}
    extra = [t for t in (norm(x) for x in opening_text.split()) if t and t not in his_words]

    return {
        "sentences": sents,
        "main_point": best,
        "main_point_up_front": up_front,
        "opens_with_preamble": preamble_first,
        "first_on_topic_at": first_on_topic["start"] if first_on_topic else None,
        "signposts": found,
        "wraps_up": wraps_up,
        "sentence_count": len(sents),
        "suggested_opening": opening_text,
        "opening_uses_only_his_words": not extra,
    }


def claude_prompt(question: str, transcript: str) -> str:
    return (
        "I answered a question out loud. Below is the question and a word-for-word transcript "
        "with fillers and restarts kept.\n\n"
        f"Question: {question}\n\nMy answer: {transcript}\n\n"
        "1. What is my main point, in one sentence? Did it come in my first two sentences?\n"
        "2. Where did I go back on what I said, contradict myself, or lose the thread?\n"
        "3. Rewrite my first two sentences so the main point comes first. Use only words and "
        "ideas I actually said; do not add facts.\n"
        "4. One thing to change next time."
    )
