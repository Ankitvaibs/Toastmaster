"""Pace, pauses, pitch and volume from the audio and the word timings."""
from __future__ import annotations

import numpy as np

from .disfluency import FILLERS, norm


def pauses(words, sil, total: float, min_pause: float = 0.3):
    """Pauses between words. Two sources, the longer wins: the gap between word
    timestamps, and silence measured straight from the audio inside that gap."""
    out = []
    for i in range(len(words) - 1):
        a, b = words[i].end, words[i + 1].start
        gap = max(0.0, b - a)
        lo, hi = a - 0.15, b + 0.15
        s = sum(max(0.0, min(e, hi) - max(st, lo)) for st, e in sil if e > lo and st < hi)
        dur = max(gap, min(s, b - words[i].start)) if gap > 0.05 else gap
        if dur >= min_pause:
            after_sentence = words[i].text.endswith((".", "?", "!"))
            out.append({"at": round(a, 2), "dur": round(dur, 2), "before": words[i + 1].text,
                        "after_word": words[i].text,
                        "where": "between sentences" if after_sentence else "mid-sentence"})
    return out


def pitch_track(wav_path: str):
    import parselmouth

    snd = parselmouth.Sound(wav_path)
    p = snd.to_pitch_ac(time_step=0.01, pitch_floor=70, pitch_ceiling=450)
    t = p.xs()
    f = p.selected_array["frequency"]
    inten = snd.to_intensity(minimum_pitch=70, time_step=0.01)
    return t, f, inten.xs(), inten.values[0]


def st(hz):
    return 12 * np.log2(np.asarray(hz) / 100.0)


def sentences(words):
    """Group word indices into sentences using the transcript's punctuation."""
    groups, cur = [], []
    for i, w in enumerate(words):
        cur.append(i)
        if w.text.endswith((".", "?", "!")):
            groups.append(cur)
            cur = []
    if cur:
        groups.append(cur)
    return groups


def endings(words, t, f, window: float = 0.45):
    """For each sentence, does the pitch rise at the end? A rise on a statement can
    sound unsure; on a real question it is normal."""
    voiced = f > 0
    if voiced.sum() < 10:
        return []
    med = np.median(st(f[voiced]))
    out = []
    for g in sentences(words):
        content = [i for i in g if norm(words[i].text) not in FILLERS]
        if len(content) < 3:
            continue
        last = words[content[-1]]
        lo, hi = last.end - window, last.end + 0.05
        sel = voiced & (t >= lo) & (t <= hi)
        if sel.sum() < 6:
            continue
        x, y = t[sel], st(f[sel])
        if len(y) >= 3:  # light smoothing against pitch-tracker jitter
            y = np.array([np.median(y[max(0, i - 1):i + 2]) for i in range(len(y))])
        end = float(np.median(y[-3:]))
        body_y, body_x = y[:-3], x[:-3]
        lo_i, hi_i = int(np.argmin(body_y)), int(np.argmax(body_y))
        up = end - float(body_y[lo_i])      # climb from the lowest point to the end
        down = end - float(body_y[hi_i])    # drop from the highest point to the end
        is_q = last.text.endswith("?")
        if up >= 2.5 and x[-1] - body_x[lo_i] >= 0.08:
            kind, rise = "rise", up
        elif down <= -2.0:
            kind, rise = "fall", down
        else:
            kind, rise = "level", end - float(y[0])
        end_level = end - med
        out.append({"at": round(last.end, 2), "sentence_end": last.text, "kind": kind,
                    "change_st": round(rise, 1), "end_vs_median_st": round(end_level, 1),
                    "question": is_q,
                    "flag": kind == "rise" and not is_q})
    return out


def measure(words, wav_path: str, sil, total: float) -> dict:
    content = [w for w in words if norm(w.text) not in FILLERS]
    n_words = len(content)
    if words:
        span = words[-1].end - words[0].start
        first_word = words[0].start
    else:
        span, first_word = 0.0, 0.0
    ps = pauses(words, sil, total)
    paused = sum(p["dur"] for p in ps)
    speaking = max(span - paused, 1e-6)
    t, f, ti, iv = pitch_track(wav_path)
    voiced = f[f > 0]
    pitch = {}
    if len(voiced) > 20:
        s = st(voiced)
        pitch = {
            "median_hz": round(float(np.median(voiced)), 1),
            "range_st": round(float(np.percentile(s, 90) - np.percentile(s, 10)), 1),
            "variation_st": round(float(np.std(s)), 2),
        }
    loud = iv[iv > np.percentile(iv, 30)] if len(iv) else iv
    volume = {"variation_db": round(float(np.std(loud)), 1)} if len(loud) > 10 else {}
    ends = endings(words, t, f)
    runs, cur = [], 0
    pause_after = {round(p["at"], 2) for p in ps}
    for w in words:
        if norm(w.text) not in FILLERS:
            cur += 1
        if round(w.end, 2) in pause_after:
            runs.append(cur)
            cur = 0
    runs.append(cur)
    return {
        "duration_s": round(total, 1),
        "first_word_s": round(first_word, 2),
        "speech_span_s": round(span, 1),
        "words": n_words,
        "wpm": round(n_words / span * 60, 0) if span > 0 else 0,
        "articulation_wpm": round(n_words / speaking * 60, 0) if span > 0 else 0,
        "pauses": ps,
        "pause_count": len(ps),
        "long_pauses": [p for p in ps if p["dur"] >= 1.0],
        "midsentence_long_pauses": [p for p in ps if p["dur"] >= 1.0 and p["where"] == "mid-sentence"],
        "pause_total_s": round(paused, 1),
        "mean_run_words": round(float(np.mean([r for r in runs if r] or [0])), 1),
        "pitch": pitch,
        "volume": volume,
        "endings": ends,
        "rising_statements": [e for e in ends if e["flag"]],
    }
