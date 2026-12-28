"""End to end on the bundled synthetic recordings, whose pauses, fillers and
rising ending are known because they were written into the speech script."""
import os
import pytest

pytest.importorskip("pocketsphinx")
from answer_coach.pipeline import analyse

HERE = os.path.join(os.path.dirname(__file__), "..", "examples")
Q = "Why did you leave your last job?"


def run(name, tmp_path, monkeypatch):
    monkeypatch.setenv("ANSWER_COACH_HOME", str(tmp_path))
    text = open(os.path.join(HERE, name + ".txt")).read()
    return analyse(os.path.join(HERE, name + ".m4a"), Q, engine="align", transcript=text,
                   out_dir=str(tmp_path / name))["data"]


def test_late_answer(tmp_path, monkeypatch):
    d = run("late-answer", tmp_path, monkeypatch)
    dl, ct = d["delivery"], d["content"]
    long_p = sorted(p["dur"] for p in dl["long_pauses"])
    assert len(long_p) == 2 and 1.0 <= long_p[0] <= 1.5 and 1.2 <= long_p[1] <= 1.6  # planted 1.1s and 1.3s
    assert len(d["disfluency"]["fillers"]) == 4
    assert [e["sentence_end"] for e in dl["rising_statements"]] == ["myself."]  # spoken with a "?"
    assert ct["main_point"]["n"] == 5 and not ct["main_point_up_front"]


def test_good_answer(tmp_path, monkeypatch):
    d = run("good-answer", tmp_path, monkeypatch)
    assert d["content"]["main_point_up_front"] and d["content"]["wraps_up"]
    assert not d["disfluency"]["fillers"] and not d["delivery"]["rising_statements"]
