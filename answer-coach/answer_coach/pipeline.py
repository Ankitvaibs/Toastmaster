"""Run the whole analysis on one recorded answer."""
from __future__ import annotations

import csv
import datetime as dt
import json
import os

from . import audio, content, delivery, disfluency, report, transcribe

HOME = os.path.expanduser(os.environ.get("ANSWER_COACH_HOME", "~/.answer-coach"))


def analyse(path: str, question: str, engine: str = "whisper", model: str = "small.en",
            transcript: str | None = None, out_dir: str | None = None) -> dict:
    wav = audio.to_wav(path)
    try:
        samples = audio.read_wav(wav)
        total = len(samples) / audio.SR
        sil = audio.silences(samples)
        if engine == "align":
            if not transcript:
                raise SystemExit("--engine align needs --transcript with the exact words spoken")
            words = transcribe.align(wav, transcript)
            engine_name = "PocketSphinx forced alignment of a supplied transcript"
        else:
            words = transcribe.whisper(wav, model=model)
            engine_name = f"faster-whisper {model} (verbatim prompt)"
        if not words:
            raise SystemExit("No speech found in the recording.")
        dis = disfluency.analyse(words)
        dl = delivery.measure(words, wav, sil, total)
        ct = content.analyse(question, words, dis["marks"])
        rep = report.build(question, words, dis, dl, ct, engine_name)
    finally:
        audio.cleanup(wav)

    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    out_dir = out_dir or os.path.join(HOME, "reports", stamp)
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "report.md"), "w") as f:
        f.write(rep["markdown"])
    with open(os.path.join(out_dir, "report.html"), "w") as f:
        f.write(rep["html"])
    data = {"question": question, "audio": os.path.basename(path), "engine": engine_name,
            "words": [w.as_dict() for w in words], "disfluency": {k: v for k, v in dis.items() if k != "marks"},
            "delivery": dl, "content": ct, "summary": rep["summary"]}
    with open(os.path.join(out_dir, "report.json"), "w") as f:
        json.dump(data, f, indent=1, default=float)
    _history(stamp, question, dl, dis, ct, rep, out_dir)
    return {"dir": out_dir, "markdown": rep["markdown"], "html": rep["html"], "data": data}


def _history(stamp, question, dl, dis, ct, rep, out_dir):
    os.makedirs(HOME, exist_ok=True)
    path = os.path.join(HOME, "history.csv")
    new = not os.path.exists(path)
    with open(path, "a", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["when", "question", "main_point_sentence", "up_front", "wpm", "fillers_per_min",
                        "restarts", "self_corrections", "long_pauses", "pitch_range_st",
                        "rising_statements", "report"])
        mp = ct.get("main_point") or {}
        w.writerow([stamp, question[:80], mp.get("n"), ct.get("main_point_up_front"), dl["wpm"],
                    rep["fillers_per_min"], len(dis["restarts"]), len(dis["self_corrections"]),
                    len(dl["long_pauses"]), dl["pitch"].get("range_st"), len(dl["rising_statements"]),
                    out_dir])
