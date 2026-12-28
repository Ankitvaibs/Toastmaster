"""Checks that need no audio: fillers, restarts and the content check."""
from answer_coach.transcribe import Word
from answer_coach import disfluency, content


def words(text, step=0.4):
    return [Word(t, i * step, i * step + 0.3) for i, t in enumerate(text.split())]


def test_fillers_repeats_restarts_corrections():
    w = words("Um, I was going to, I went to the lead and, uh, we we talked. Sorry, I mean the date.")
    d = disfluency.analyse(w)
    assert d["filler_counts"] == {"um": 1, "uh": 1}
    assert len(d["repeats"]) == 1
    assert any(r.get("said", "").startswith("I was going to") for r in d["restarts"])
    assert {c["phrase"] for c in d["self_corrections"]} >= {"sorry", "i mean"}


def test_like_is_only_a_filler_when_set_off():
    assert not disfluency.analyse(words("I like tea."))["soft_fillers"]
    assert disfluency.analyse(words("It was, like, huge."))["soft_fillers"]


def test_main_point_late_vs_early():
    q = "Why did you leave your last job?"
    late = words("Good question. There are many things. So the main reason I left my last job is growth.")
    early = words("I left my last job because I wanted growth. For example, no roadmap. That's why.")
    cl = content.analyse(q, late, disfluency.analyse(late)["marks"])
    ce = content.analyse(q, early, disfluency.analyse(early)["marks"])
    assert not cl["main_point_up_front"] and cl["opens_with_preamble"]
    assert ce["main_point_up_front"] and not ce["opens_with_preamble"]
    assert cl["suggested_opening"].startswith("The main reason I left my last job")
    assert cl["opening_uses_only_his_words"]
