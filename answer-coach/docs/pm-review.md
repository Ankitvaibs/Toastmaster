# Product review: does Answer Coach solve the problem?

A candid review of version 0.1, written the way a demanding senior product manager would review it.
Dated 2026-12-28.

## Verdict

**Partly. It diagnoses the problem well, but on its own it will not change how the next real answer
goes, and it fails the most important requirement: coaching on the go, not only grading afterwards.** It makes the invisible visible (the main point arrived in sentence 5, the restart at 0:07,
the rising ending) which is a real step up from dictation tools that hide all of it. But knowing
where you stumbled after the fact is not the same as answering better under pressure, and today it
is too hard to use from a phone to become a habit.

## Requirement: coach on the go, not only evaluate

Added after review, from the user: "It just not has to evaluate also coach me on the go."

**v0.1 does not meet this.** It is a grader: answer, wait, read a report. A coach intervenes while
you practise: it asks, listens, gives one nudge, makes you try again, and pushes back with a
follow-up. There are three ways to get there, from cheapest to hardest.

| Level | What it feels like | What it takes | Limits |
|---|---|---|---|
| **A. Live coach in Claude voice mode** | Claude asks a question, you answer out loud, it gives **one** nudge ("your point came in your fourth sentence; say it again, starting with it"), you retry, then it probes ("why?", "give me an example"). Works anywhere on the phone. | No code. A coaching script (prompt) saved in a Claude project, plus a question bank. Ready the same day. | Voice mode passes Claude your words as text, not sound, so it can coach structure and content but cannot hear tone, and may tidy away ums. |
| **B. Voice memo, instant nudge, retake** | Record a take, send it in chat, get three lines back in about a minute (when your point landed, the biggest stumble, the suggested opening), retake, see the gap. | This repo's analyser plus a short chat flow and a "nudge" summary. Needs the speech model reachable from the workspace (huggingface.co allowed) or a hosted speech-to-text service. | Not live during the answer; a short wait between takes. Covers delivery and tone proxies that A cannot. |
| **C. Live cues while you speak** | A phone web page listens as you answer and shows a few cues in the moment: a timer that turns amber at 20 s if you haven't landed a point, a filler counter, a "pause" cue on a long mid-sentence gap. | An installable phone web page with live audio analysis, plus streaming speech-to-text (a paid streaming service or an on-device model). Several days of work. | Live cues split attention, so they suit drills, not real conversations. "Have you made your point yet" can't be judged reliably live, so cues stay simple (time, fillers, pauses). |

**Recommendation:** start with A now, because it delivers the coaching experience with no build and
tests whether live nudges change take 1. Add B as the scoreboard that A cannot provide (ums, pauses,
tone). Build C only if A and B show that in-the-moment cues are what's missing. A daily "question of
the day" sent to the phone would make practice happen without having to remember it.

## Is the problem framed right?

The stated problem is a list: weak first answer, stumbling, restarts, going back on words, tone.
These are most likely **one problem with several symptoms**: the speaker finds the answer while
speaking. The first answer is the draft and the second is the edit, which is why the second is
better. Restarts, self-corrections, mid-sentence pauses and an unsure rising tone are what thinking
out loud sounds like.

So the product should be built around one outcome: **say the main point first, on the first try.**
Everything else is secondary and should be shown as supporting evidence, not as equal headlines.

## Does it change behaviour or only measure?

Mostly measures. The one feature aimed at change is the suggested opening, and it arrives after
the moment has passed. Behaviour changes through repetition with fast feedback: answer, see where
the point landed, answer again straight away with the point first, and see the difference. v0.1 has
no second take, no comparison and no prompt to try again.

## Friction

The real workflow today: record a voice memo on the phone, move the file to a laptop, run Python,
open a long report. That is five steps and a computer for one practice answer. Practice tools die
from friction long before they die from missing features. Two specific blockers:

- **It cannot run from the phone yet.** The workspace that would analyse a voice memo sent in chat
  cannot download the speech model.
- **The report is long.** About 15 measures, an unsorted transcript, and a prompt to copy into
  another app. Someone between meetings will read the first two lines.

## Risks not yet retired

- **The speech-to-text step is untested on real speech.** If Whisper tidies away the ums and
  restarts, the delivery half of the product is blind. This must be checked on 3 to 5 real voice
  memos before anything else is built.
- **The content check is rule-based.** It finds the sentence sharing the most words with the
  question. That worked on test scripts written for it, so the passing tests prove the plumbing,
  not that it judges real answers correctly. Real answers that paraphrase the question will fool it.
- **Tone is barely covered.** Pitch range and rising endings are proxies. A listener's sense of
  confidence also comes from pace changes, emphasis and conviction, which the tool does not measure.

## What is missing

- A **second take and a comparison**: the gap between take 1 and take 2 is the whole problem.
- A **question bank** across Q&A types (opinion, tell-me-about-a-time, explain-a-concept, Table Topics).
- **Follow-up probes** ("Why?", "Give me an example", "So what?") that simulate the pressure of a real room.
- **Progress over time** that he can see. History is logged to a file but never shown.
- **A real content judge**: Claude reading the transcript, instead of rules plus a copy-paste prompt.

## What to cut or hide

Move to a "details" section: volume variation, median pitch, words between pauses, the soft-filler
list, the hedge list, pace while talking. Keep on the first screen: when the main point arrived,
restarts and self-corrections, long mid-sentence pauses, rising endings on statements, and the
suggested opening.

## Top 3 changes, ranked by impact

Revised for the coach-on-the-go requirement.

1. **Live coaching sessions in Claude voice mode (level A).** A coaching script and question bank:
   one question, one nudge, a retry, a follow-up probe. Works from the phone the same day and
   attacks the core habit (point first) while practising, not after.
2. **Voice memo to instant nudge and retake (level B, includes the two-take loop).** Three lines
   back within about a minute, then a retake and the gap between takes. First check on 3 to 5 real
   memos that the transcript keeps the ums and restarts; switch to a verbatim model such as
   CrisperWhisper if not.
3. **A one-screen report and a visible progress line.** Cut the report to the main-point timing,
   restarts, long mid-sentence pauses, rising endings and the suggested opening; show take-1 timing
   week by week. Live cues while speaking (level C) wait until 1 and 2 show they're needed.

## How to tell it is working

- **Usage first:** at least 3 practice sessions a week for 2 weeks. If not, the friction is the problem.
- **Leading measure:** in take 1, the main point lands in sentence 1 or 2 in 8 of 10 answers within
  4 weeks (today's baseline still needs measuring on real memos). Restarts per answer fall.
- **The gap closes:** time to main point in take 1 approaches take 2.
- **Real-world check:** fewer "can you clarify?" follow-ups in real interviews and meetings, and
  Toastmasters evaluators stop flagging a buried point.
