# Survey: is there an open-source tool that already does this?

Checked on 2026-12-28. About 40 GitHub projects came up across searches for speech coaching,
interview practice, filler-word detection, verbatim transcription and prosody analysis.
The 10 closest were read in detail. Star counts and dates are from GitHub search on that day.

## What was needed

One spoken answer to any question, recorded as raw audio, turned into:

- a word-for-word transcript that **keeps** fillers, repeats and restarts (dictation tools remove them),
- delivery numbers: pace, pauses, pitch range, rising endings on statements,
- a content check against the question: is the main point in the first two sentences,
- a stronger opening built only from the speaker's own words.

## Building blocks (mature, reused)

| Project | What it gives | License | Activity |
|---|---|---|---|
| [SYSTRAN/faster-whisper](https://github.com/SYSTRAN/faster-whisper) | Fast Whisper speech-to-text on CPU, word timestamps | MIT | ~28k stars, active |
| [m-bain/whisperX](https://github.com/m-bain/whisperX) | Whisper with sharper word alignment | BSD-2 | ~27k stars, active |
| [YannickJadoul/Parselmouth](https://github.com/YannickJadoul/Parselmouth) | Praat (the standard phonetics tool) from Python: pitch, intensity | GPL-3.0 | ~1.3k stars, active |
| [nyrahealth/CrisperWhisper](https://github.com/nyrahealth/CrisperWhisper) | Whisper fine-tuned to transcribe verbatim: every um, stutter and pause | Code: see repo. Model weights: CC BY-NC 4.0 (non-commercial) | ~1.5k stars; v1 superseded by 2.0 |

## Closest complete apps

| Project | Covers | Gaps for this use |
|---|---|---|
| [Lulzx/intro-coach](https://github.com/Lulzx/intro-coach) (MIT, new) | Pace, pauses, fillers, pitch, structure, local web page | Built for self-introductions only, with fixed "shapes"; no check against an arbitrary question |
| [Rez-Shok/verbatim](https://github.com/Rez-Shok/verbatim) (MIT, new) | Keeps pauses and ums, measures fluency | Measures only by design: no content check, no pitch, no rewrite |
| [FabianIMV/voice-coach-mcp](https://github.com/FabianIMV/voice-coach-mcp) (MIT) | WPM, pauses, fillers, monotony, for Claude Code | Records from a desktop mic inside Claude Code; no answer-first check |
| [ninadnaik10/speaksure](https://github.com/ninadnaik10/speaksure) (no license) | Interview confidence score, WPM, fillers | Built for hiring managers; needs paid AssemblyAI and Gemini keys plus MongoDB; no license, so it can't be reused |
| [RickFt/pitch-coach](https://github.com/RickFt/pitch-coach) (MIT) | Content and delivery rubric for investor pitches | Needs an OpenAI key for transcription; pitch-deck rubric, not Q&A |
| [amar-chheda/InterviewWarmupLocal](https://github.com/amar-chheda/InterviewWarmupLocal) (Apache-2.0) | Local interview question practice with AI feedback | Content only; no activity since Sept 2024 |
| Others (SpeakSure-desktop, umtracker, SpeechDoctor, Vocal-Vista, speechCoach, Orator...) | Filler counts or hackathon demos | Small, unmaintained, or no license |

## Recommendation: build a small tool, reuse the proven parts

No project combines delivery measurement with a content check against **any** question. The two
closest (intro-coach, verbatim) are weeks old with one author each, and each covers half the job.
So this repo builds a small, readable tool on the mature parts: faster-whisper for words and
timings, Praat (via Parselmouth) for pitch, and the pause method from `verbatim` (take the
longer of the word-timestamp gap and silence measured straight from the audio, because Whisper's
timestamps alone under-report pauses).

Possible upgrades later: CrisperWhisper as an optional engine for truer verbatim transcripts
(fine for personal practice; its weights are non-commercial), and an optional Claude API call for
the content review.
