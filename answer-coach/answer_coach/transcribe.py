"""Speech to words with timestamps, keeping ums, uhs and repeats.

Engines:
  whisper  faster-whisper with a prompt written in disfluent style, which nudges
           Whisper to keep fillers instead of tidying them away (default).
  align    you supply the exact words; PocketSphinx only finds when each was said.
           Used for testing, or to time a transcript you corrected by hand.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, asdict

# Written in the style we want back: fillers, a cut-off word, a repeat.
VERBATIM_PROMPT = ("Umm, so, uh, I- I was, like, thinking... hmm, you know, er, "
                   "let me, uh, let me see. Yeah, so, um, the the main thing is,")


@dataclass
class Word:
    text: str          # as written, with punctuation ("Um," / "great.")
    start: float
    end: float
    prob: float = 1.0

    def as_dict(self):
        return asdict(self)


def words_from_segments(segments) -> list[Word]:
    """Flatten faster-whisper segments (with word_timestamps=True) into Words."""
    out: list[Word] = []
    for seg in segments:
        for w in (seg.words or []):
            t = w.word.strip()
            if t:
                out.append(Word(t, float(w.start), float(w.end), float(getattr(w, "probability", 1.0))))
    return out


def whisper(path: str, model: str = "small.en", device: str = "cpu") -> list[Word]:
    from faster_whisper import WhisperModel  # imported lazily: heavy

    m = WhisperModel(model, device=device, compute_type="int8" if device == "cpu" else "float16")
    segments, _info = m.transcribe(
        path,
        language="en",
        word_timestamps=True,
        initial_prompt=VERBATIM_PROMPT,
        condition_on_previous_text=False,
        vad_filter=False,          # VAD trimming tends to drop short fillers
        temperature=0.0,
        beam_size=5,
    )
    return words_from_segments(segments)


def _norm(t: str) -> str:
    return re.sub(r"[^a-z0-9']", "", t.lower())


def align(wav_path: str, text: str) -> list[Word]:
    """Forced alignment of known text with PocketSphinx (model ships inside the pip wheel)."""
    from pocketsphinx import Decoder
    from .audio import read_wav

    tokens = text.split()
    clean = [_norm(t) for t in tokens]
    keep = [(t, c) for t, c in zip(tokens, clean) if c]
    samples = read_wav(wav_path)
    pcm = (samples * 32767).astype("<i2").tobytes()
    # Wide beams so long pauses and odd voices do not make the alignment give up.
    d = Decoder(samprate=16000, bestpath=False, beam=1e-100, pbeam=1e-100, wbeam=1e-80)
    d.set_align_text(" ".join(c for _, c in keep))
    d.start_utt()
    d.process_raw(pcm, full_utt=True)
    d.end_utt()
    if d.hyp() is None:
        raise RuntimeError("Could not line the transcript up with the audio. Check it matches what was said.")
    seq = [s for s in d.seg() if not s.word.startswith(("<", "[", "+"))]
    out = []
    for (orig, _), s in zip(keep, seq):
        out.append(Word(orig, s.start_frame / 100.0, (s.end_frame + 1) / 100.0))
    return out
