# Answer Coach

**Record yourself answering a question out loud. Get back what you actually said, how you said it,
and a stronger way to open.**

Built for practice in any spoken Q&A: interviews, Toastmasters Table Topics, meetings, panels.

## The problem

My first answer to a question is often weaker than my second. The point arrives late, I go back on
my words, and the listener has to ask again. I couldn't see why, because the tools I used hid it:
dictation apps such as Wispr Flow clean up speech, and voice chat with an AI turns my voice into tidy
text. The ums, restarts, pauses and tone are exactly what gets removed.

Answer Coach works from the **raw recording**, so nothing is smoothed away.

## What the report shows

| Part | What it tells you |
|---|---|
| **In short** | Did the main point come early? Filler, restart and pause counts. Rising endings. |
| **Suggested opening** | Your clearest sentence on the question, moved to the front and cleaned of fillers, with your first reason or example after it. Built **only from words you said**, and checked for that. |
| **Content** | Which sentence actually answers the question, whether you open with a lead-in ("good question", "it depends"), signposts used (first / because / for example / in short), whether you wrap up. |
| **Delivery numbers** | Time to first word, words per minute (with and without pauses), words between pauses, pause counts and where they fall, fillers per minute, soft fillers (like, you know), hedges (I think, maybe), pitch range in semitones, volume variation. |
| **Where you went back on your words** | Restarts ("I was going to, I went to"), repeats ("we we"), cut-off words, self-corrections ("sorry, I mean"), each with a timestamp. |
| **Sentence endings** | Pitch rise or fall at the end of each sentence. A rise on a statement can sound unsure. |
| **Verbatim transcript** | Every word with fillers, restarts and pauses marked. |
| **Ask Claude** | A ready-made prompt to paste into Claude for a deeper review of the content. |

See [`examples/late-answer-report.md`](examples/late-answer-report.md) for a full report.

Every answer is also logged to `~/.answer-coach/history.csv`, so progress can be tracked over weeks.

## How it works

```
audio (m4a, mp3, wav, webm...)
   │ ffmpeg → 16 kHz mono
   ├─► faster-whisper, prompted in a disfluent style so it keeps ums and repeats ─► words + timings
   ├─► silence measured from the audio itself ────────────────┐
   └─► Praat (Parselmouth): pitch and loudness tracks ─────┐  │
                                                           ▼  ▼
   disfluency.py  fillers, repeats, restarts, self-corrections, hedges
   delivery.py    pace, pauses (longer of word gap vs. measured silence), pitch range, sentence endings
   content.py     sentence that best answers the question, lead-ins, signposts, wrap-up, opening rewrite
   report.py      Markdown + HTML + JSON report
```

Everything runs on your own computer. Nothing is uploaded.

## Run it

Needs Python 3.10+ and [ffmpeg](https://ffmpeg.org/download.html).

```bash
git clone https://github.com/Ankitvaibs/Toastmaster.git
cd Toastmaster/answer-coach
pip install -r requirements.txt
```

**Web page** (record in the browser or upload a voice memo):

```bash
python -m answer_coach serve
# open http://127.0.0.1:8765
```

**Command line:**

```bash
python -m answer_coach analyze my-answer.m4a --question "Why did you leave your last job?"
python -m answer_coach history
```

The first run downloads the Whisper `small.en` model (about 500 MB). Use `--model base.en` for a
faster, rougher pass or `--model medium.en` for better accuracy.

A practice routine that works: answer one question once, no retakes, read the report, then record
the suggested opening and compare.

## Tests

```bash
pip install pytest
python -m pytest tests
```

`examples/` holds two synthetic recordings made with a speech synthesizer from scripts with
**known** pauses, fillers and one statement spoken with a question's rising tone (`*.ssml`). The
tests check the tool finds exactly those: the two long pauses (planted 1.1 s and 1.3 s, measured
1.2 s and 1.4 s), the four fillers, the one rising statement, and that the main point is sentence 5
in the weak answer and sentence 1 in the strong one. The tests use PocketSphinx forced alignment
(`--engine align`) instead of Whisper, so they run offline.

## Limits

- It measures signals, not impressions. It cannot tell you how confident you sound to a person;
  a human listener (a Toastmasters evaluator, a friend) is still the judge.
- Whisper sometimes still drops a filler or tidies a restart, even with the verbatim prompt. The
  filler count is a floor, not an exact figure. CrisperWhisper would be truer (see the survey).
- The content check is rule-based: it finds the sentence that shares the most with the question and
  carries answer signals ("the main reason", "because", "in short"). It does not understand meaning.
  Use the Claude prompt at the end of the report for judgement.
- Pitch reference points ("under 4 semitones can sound flat", "120-160 wpm") are rough guides, not
  targets. Compare yourself with yourself over time.
- English only for now.

## Why build instead of reuse

About 40 open-source projects were checked; none combines delivery measurement with a check
against an arbitrary question. Details in [`docs/survey.md`](docs/survey.md). A candid product review with the next three changes is in [`docs/pm-review.md`](docs/pm-review.md).

## Credits

[faster-whisper](https://github.com/SYSTRAN/faster-whisper) (MIT),
[Parselmouth](https://github.com/YannickJadoul/Parselmouth) / Praat (GPL-3.0),
[PocketSphinx](https://github.com/cmusphinx/pocketsphinx) (BSD), and the pause-measuring idea from
[verbatim](https://github.com/Rez-Shok/verbatim).
