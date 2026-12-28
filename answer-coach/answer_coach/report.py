"""Build the Markdown and HTML reports."""
from __future__ import annotations

import html

from .content import claude_prompt

GUIDE = {
    "wpm": "Conversational answers usually sit around 120-160 words a minute including pauses.",
    "fillers_per_min": "Practised speakers often keep hard fillers (um, uh) under about 3 a minute.",
    "range_st": "Under about 4 semitones across the middle of your voice tends to sound flat.",
}


def ts(sec: float) -> str:
    m, s = divmod(max(sec, 0), 60)
    return f"{int(m)}:{s:04.1f}"


def verbatim_text(words, marks, pauses, rich: bool) -> str:
    pmap = {round(p["at"], 2): p["dur"] for p in pauses}
    parts = []
    for i, w in enumerate(words):
        kinds = marks.get(i, [])
        t = html.escape(w.text) if rich else w.text
        if rich and kinds:
            t = f'<span class="{" ".join(kinds)}" title="{", ".join(kinds)} at {ts(w.start)}">{t}</span>'
        elif not rich and kinds:
            if "filler" in kinds:
                t = f"[{t}]"
            elif "restart" in kinds or "repeat" in kinds:
                t = f"~~{t}~~"
            elif "correction" in kinds:
                t = f"*{t}*"
        parts.append(t)
        d = pmap.get(round(w.end, 2))
        if d:
            if rich:
                cls = "p3" if d >= 1.0 else ("p2" if d >= 0.6 else "p1")
                parts.append(f'<span class="pause {cls}">({d:.1f}s)</span>')
            else:
                parts.append(f"({d:.1f}s)" + (" ⟵ long" if d >= 1.0 else ""))
    return " ".join(parts)


def build(question, words, dis, dl, ct, engine) -> dict:
    mins = max(dl["speech_span_s"], 1) / 60
    n_fill = len(dis["fillers"])
    fpm = round(n_fill / mins, 1)
    plain = " ".join(w.text for w in words)
    summary = []
    mp = ct.get("main_point")
    if mp:
        if ct["main_point_up_front"]:
            summary.append(f"Main point came early (sentence {mp['n']}).")
        else:
            summary.append(f"Main point came late: sentence {mp['n']} of {ct['sentence_count']}, "
                           f"at {ts(mp['start'])}.")
    summary.append(f"{n_fill} fillers ({fpm}/min), {len(dis['restarts'])} restarts, "
                   f"{len(dis['self_corrections'])} self-corrections, {len(dis['repeats'])} repeats.")
    summary.append(f"{dl['wpm']:.0f} words/min, {len(dl['long_pauses'])} pauses over 1s "
                   f"({len(dl['midsentence_long_pauses'])} mid-sentence).")
    if dl["rising_statements"]:
        summary.append(f"{len(dl['rising_statements'])} statement(s) ended with a rising pitch.")

    # ---------- Markdown ----------
    L = []
    L.append("# Answer report\n")
    L.append(f"**Question:** {question}\n")
    L.append("## In short\n")
    L += [f"- {s}" for s in summary]
    L.append("\n## Suggested opening (your own words, reordered and cleaned)\n")
    L.append(f"> {ct.get('suggested_opening') or '(not enough speech to suggest one)'}\n")
    if ct.get("suggested_opening") and not ct.get("opening_uses_only_his_words"):
        L.append("_Check: this opening contains a word you did not say._\n")
    L.append("## Content\n")
    if mp:
        L.append(f"- Clearest answer to the question: sentence {mp['n']}: \"{mp['clean']}\"")
        L.append(f"- Opens with a lead-in before answering: {'yes' if ct['opens_with_preamble'] else 'no'}")
        if ct["first_on_topic_at"] is not None:
            L.append(f"- First words on the topic of the question at: {ts(ct['first_on_topic_at'])}")
        L.append(f"- Signposts used: {', '.join(sorted(ct['signposts'])) or 'none'}")
        L.append(f"- Wraps up at the end: {'yes' if ct['wraps_up'] else 'no'}")
        L.append(f"- Sentences: {ct['sentence_count']}\n")
    L.append("## Delivery numbers\n")
    p = dl["pitch"]
    rows = [
        ("Time to first word", f"{dl['first_word_s']:.1f}s"),
        ("Speaking time", f"{dl['speech_span_s']:.1f}s"),
        ("Words", f"{dl['words']}"),
        ("Pace (incl. pauses)", f"{dl['wpm']:.0f} wpm"),
        ("Pace while talking", f"{dl['articulation_wpm']:.0f} wpm"),
        ("Words between pauses (avg)", f"{dl['mean_run_words']}"),
        ("Pauses ≥0.3s", f"{dl['pause_count']} ({dl['pause_total_s']}s total)"),
        ("Pauses ≥1s", f"{len(dl['long_pauses'])} ({len(dl['midsentence_long_pauses'])} mid-sentence)"),
        ("Hard fillers", f"{n_fill} ({fpm}/min) " + ", ".join(f"{k}×{v}" for k, v in dis['filler_counts'].items())),
        ("Soft fillers", ", ".join(f"{k}×{v}" for k, v in dis['soft_counts'].items()) or "0"),
        ("Hedges", f"{len(dis['hedges'])} " + ", ".join(sorted({h['phrase'] for h in dis['hedges']}))),
        ("Pitch, median", f"{p.get('median_hz', '-')} Hz"),
        ("Pitch range (10th-90th pct)", f"{p.get('range_st', '-')} semitones"),
        ("Volume variation", f"{dl['volume'].get('variation_db', '-')} dB"),
        ("Rising endings on statements", f"{len(dl['rising_statements'])} of {len(dl['endings'])} sentences"),
    ]
    L.append("| Measure | Value |\n|---|---|")
    L += [f"| {a} | {b} |" for a, b in rows]
    L.append("\nRough guides, not targets: " + " ".join(GUIDE.values()) + "\n")
    if dis["restarts"] or dis["self_corrections"]:
        L.append("## Where you went back on your words\n")
        for r in dis["restarts"]:
            if "said" in r:
                L.append(f"- {ts(r['at'])}: \"{r['said']}\" then \"{r['then']}\"")
            else:
                L.append(f"- {ts(r['at'])}: cut off \"{r['word']}\"")
        for c in dis["self_corrections"]:
            L.append(f"- {ts(c['at'])}: \"{c['phrase']}\"")
        L.append("")
    if dl["long_pauses"]:
        L.append("## Long pauses\n")
        L += [f"- {ts(x['at'])}: {x['dur']:.1f}s {x['where']}, before \"{x['before']}\"" for x in dl["long_pauses"]]
        L.append("")
    if dl["endings"]:
        L.append("## Sentence endings (pitch)\n")
        for e in dl["endings"]:
            flag = "  ⟵ rises on a statement" if e["flag"] else ""
            L.append(f"- {ts(e['at'])} \"{e['sentence_end']}\": {e['kind']} ({e['change_st']:+.1f} st){flag}")
        L.append("")
    L.append("## Verbatim transcript\n")
    L.append("[um] = filler, ~~word~~ = restart or repeat, *word* = self-correction, (1.2s) = pause\n")
    L.append(verbatim_text(words, dis["marks"], dl["pauses"], rich=False) + "\n")
    L.append("## Ask Claude for a deeper content review\n")
    L.append("Paste this into a Claude chat:\n")
    L.append("```\n" + claude_prompt(question, plain) + "\n```\n")
    L.append(f"_Transcribed with: {engine}. These numbers measure signals in the audio. "
             "They cannot judge how confident you sound to a listener._\n")
    md = "\n".join(L)

    # ---------- HTML ----------
    css = """body{font:16px/1.55 system-ui,sans-serif;max-width:820px;margin:2rem auto;padding:0 1rem;color:#222}
h1{font-size:1.5rem}h2{font-size:1.15rem;margin-top:1.8rem;border-bottom:1px solid #ddd}
table{border-collapse:collapse;width:100%}td{border-bottom:1px solid #eee;padding:.3rem .4rem}
blockquote{background:#f3f7ff;border-left:4px solid #4a7cff;margin:0;padding:.6rem 1rem}
.filler{background:#ffe58a}.soft{background:#fff4cc}.restart,.repeat{background:#ffc9b8;text-decoration:line-through}
.correction{background:#e2d4ff}.pause{color:#888;font-size:.85em}.p2{color:#c77d00}.p3{color:#d0021b;font-weight:600}
.verb{line-height:2}pre{white-space:pre-wrap;background:#f6f6f6;padding:.8rem}.key span{padding:0 .3rem;margin-right:.4rem}"""
    H = [f"<!doctype html><meta charset=utf-8><title>Answer report</title><style>{css}</style>",
         "<h1>Answer report</h1>", f"<p><b>Question:</b> {html.escape(question)}</p>",
         "<h2>In short</h2><ul>" + "".join(f"<li>{html.escape(s)}</li>" for s in summary) + "</ul>",
         "<h2>Suggested opening</h2><p>Your own words, reordered and cleaned:</p>",
         f"<blockquote>{html.escape(ct.get('suggested_opening') or '')}</blockquote>",
         "<h2>Verbatim transcript</h2><p class=key><span class=filler>filler</span><span class=soft>soft filler</span>"
         "<span class=restart>restart/repeat</span><span class=correction>self-correction</span>"
         "<span class='pause p3'>(1.2s) long pause</span></p>",
         f"<p class=verb>{verbatim_text(words, dis['marks'], dl['pauses'], rich=True)}</p>",
         "<h2>Delivery numbers</h2><table>" + "".join(f"<tr><td>{html.escape(a)}</td><td>{html.escape(str(b))}</td></tr>" for a, b in rows) + "</table>",
         "<p><small>Rough guides, not targets: " + html.escape(" ".join(GUIDE.values())) + "</small></p>"]
    if mp:
        H.append("<h2>Content</h2><ul>"
                 f"<li>Clearest answer: sentence {mp['n']}: “{html.escape(mp['clean'])}”</li>"
                 f"<li>Opens with a lead-in: {'yes' if ct['opens_with_preamble'] else 'no'}</li>"
                 f"<li>Signposts: {html.escape(', '.join(sorted(ct['signposts'])) or 'none')}</li>"
                 f"<li>Wraps up at the end: {'yes' if ct['wraps_up'] else 'no'}</li></ul>")
    if dl["endings"]:
        H.append("<h2>Sentence endings</h2><ul>" + "".join(
            f"<li>{ts(e['at'])} “{html.escape(e['sentence_end'])}”: {e['kind']} ({e['change_st']:+.1f} st)"
            + (" <b>rises on a statement</b>" if e["flag"] else "") + "</li>" for e in dl["endings"]) + "</ul>")
    H.append("<h2>Ask Claude for a deeper content review</h2><pre>" + html.escape(claude_prompt(question, plain)) + "</pre>")
    H.append(f"<p><small>Transcribed with {html.escape(engine)}. These numbers measure signals in the audio; "
             "they cannot judge how confident you sound to a listener.</small></p>")
    return {"markdown": md, "html": "\n".join(H), "summary": summary, "fillers_per_min": fpm}
