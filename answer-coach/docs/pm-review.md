# Product review: does Answer Coach solve the problem?

A candid review of version 0.1, written the way a demanding senior product manager would review it.
Dated 2026-12-28.

## Verdict

**Partly. It diagnoses the problem well, but on its own it will not change how the next real answer
goes.** It makes the invisible visible (the main point arrived in sentence 5, the restart at 0:07,
the rising ending) which is a real step up from dictation tools that hide all of it. But knowing
where you stumbled after the fact is not the same as answering better under pressure, and today it
is too hard to use from a phone to become a habit.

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

1. **Make it work from the phone in under two minutes, with a one-screen report.** Send a voice memo
   in the Claude chat, get back three numbers and the suggested opening. Validate on 3 to 5 real
   memos that the transcript keeps the ums and restarts; if it doesn't, switch to a verbatim model
   such as CrisperWhisper. Nothing else matters if he doesn't use it.
2. **Build the two-take loop.** Question, take 1, report shows where the point landed and the
   suggested opening, take 2 immediately, then the gap: "main point at 0:16 in take 1, 0:02 in
   take 2". The goal is to make take 1 look like take 2 over time.
3. **Add live pressure.** A question bank plus follow-up probes, with Claude judging the content.
   Practise in Claude's voice mode as the interviewer while the phone records for the delivery report.

## How to tell it is working

- **Usage first:** at least 3 practice sessions a week for 2 weeks. If not, the friction is the problem.
- **Leading measure:** in take 1, the main point lands in sentence 1 or 2 in 8 of 10 answers within
  4 weeks (today's baseline still needs measuring on real memos). Restarts per answer fall.
- **The gap closes:** time to main point in take 1 approaches take 2.
- **Real-world check:** fewer "can you clarify?" follow-ups in real interviews and meetings, and
  Toastmasters evaluators stop flagging a buried point.
