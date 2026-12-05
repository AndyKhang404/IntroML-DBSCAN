"""Synthesize an original, copyright-free ambient background track.

Produces a warm, minimalist felt-piano + soft-pad progression inspired by
3Blue1Brown's educational soundscapes, filtered below vocal presence frequencies
so it sits gently beneath the narration without competing with speech.

Owner: M5 (Manim video).
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

SR = 48000

# Calm educational chord progression (Cmaj9 -> Am9 -> Fmaj7 -> G6 -> Em7 -> Am7 -> Dm9 -> G13)
CHORDS_HZ: list[list[float]] = [
    [130.81, 196.00, 246.94, 293.66, 329.63],  # Cmaj9
    [110.00, 164.81, 196.00, 246.94, 261.63],  # Am9
    [87.31, 130.81, 174.61, 220.00, 261.63],  # Fmaj7
    [98.00, 146.83, 196.00, 246.94, 329.63],  # G6
    [82.41, 123.47, 164.81, 196.00, 293.66],  # Em7
    [110.00, 164.81, 220.00, 261.63, 329.63],  # Am7
    [146.83, 220.00, 261.63, 329.63, 392.00],  # Dm9
    [98.00, 146.83, 196.00, 246.94, 293.66],  # G6sus
]


def felt_note(freq: float, dur: float, sr: int = SR) -> np.ndarray:
    """Soft felt-piano / electric-piano voice with warm overtones."""
    n = int(dur * sr)
    t = np.arange(n, dtype=np.float64) / sr
    # Warm fundamental + gentle 2nd/3rd harmonics with fast harmonic decay
    wave = (
        1.00 * np.sin(2 * np.pi * freq * t)
        + 0.28 * np.sin(2 * np.pi * 2 * freq * t) * np.exp(-t * 2.2)
        + 0.08 * np.sin(2 * np.pi * 3 * freq * t) * np.exp(-t * 4.5)
    )
    attack = np.minimum(1.0, t / 0.035)
    decay = np.exp(-t * 1.15)
    release = np.clip((dur - t) / 0.15, 0.0, 1.0)
    return wave * attack * decay * release


def pad_chord(freqs: list[float], dur: float, sr: int = SR) -> tuple[np.ndarray, np.ndarray]:
    """Warm stereo pad with slight detune for spaciousness."""
    n = int(dur * sr)
    t = np.arange(n, dtype=np.float64) / sr
    left = np.zeros(n, dtype=np.float64)
    right = np.zeros(n, dtype=np.float64)
    for i, f in enumerate(freqs):
        detune = 1.0 + (0.0018 if i % 2 == 0 else -0.0018)
        left += np.sin(2 * np.pi * f * t) + 0.15 * np.sin(2 * np.pi * 2 * f * t)
        right += np.sin(2 * np.pi * f * detune * t) + 0.15 * np.sin(2 * np.pi * 2 * f * detune * t)
    env = np.minimum(1.0, t / 1.2) * np.clip((dur - t) / 1.4, 0.0, 1.0)
    scale = 0.14 / len(freqs)
    return left * env * scale, right * env * scale


def synthesize_bgm(duration_seconds: float, out_path: Path) -> None:
    total_samples = int(np.ceil((duration_seconds + 2.0) * SR))
    left = np.zeros(total_samples, dtype=np.float64)
    right = np.zeros(total_samples, dtype=np.float64)

    bar_sec = 4.8
    step_sec = bar_sec / 6.0  # Gentle 6/8 felt-piano pulse
    n_bars = int(np.ceil(duration_seconds / bar_sec)) + 1

    arp_pattern = (0, 2, 3, 4, 3, 2)

    for bar in range(n_bars):
        chord = CHORDS_HZ[bar % len(CHORDS_HZ)]
        bar_start = int(bar * bar_sec * SR)

        # Warm sustained pad
        pl, pr = pad_chord(chord, bar_sec + 0.6)
        end = min(total_samples, bar_start + pl.size)
        left[bar_start:end] += pl[: end - bar_start]
        right[bar_start:end] += pr[: end - bar_start]

        # Delicate arpeggiated felt-piano notes panned subtly across stereo
        for step_idx, note_idx in enumerate(arp_pattern):
            freq = chord[note_idx] * (2.0 if step_idx in (2, 3) else 1.0)
            note = felt_note(freq, 2.2) * (0.11 if step_idx == 0 else 0.075)
            pos = bar_start + int(step_idx * step_sec * SR)
            if pos >= total_samples:
                break
            n_end = min(total_samples, pos + note.size)
            pan = 0.5 + 0.18 * np.sin(step_idx * 1.1)
            left[pos:n_end] += note[: n_end - pos] * (1.0 - pan) * 1.4
            right[pos:n_end] += note[: n_end - pos] * pan * 1.4

    # Soft low-pass filter at 1400 Hz so speech clarity (2-5 kHz) is completely untouched
    sos = butter(3, 1400.0, btype="low", fs=SR, output="sos")
    left = sosfilt(sos, left)
    right = sosfilt(sos, right)

    # Trim to exact target duration and apply smooth 2.5s fade-in / 3.5s fade-out
    n_out = int(duration_seconds * SR)
    left = left[:n_out]
    right = right[:n_out]

    fade_in = min(n_out, int(2.5 * SR))
    fade_out = min(n_out, int(3.5 * SR))
    left[:fade_in] *= np.linspace(0.0, 1.0, fade_in)
    right[:fade_in] *= np.linspace(0.0, 1.0, fade_in)
    left[-fade_out:] *= np.linspace(1.0, 0.0, fade_out)
    right[-fade_out:] *= np.linspace(1.0, 0.0, fade_out)

    # Normalize gently to -24 dBFS peak (subtly supportive under -16 LUFS narration)
    stereo = np.stack([left, right], axis=1)
    peak = np.max(np.abs(stereo)) + 1e-12
    stereo = stereo / peak * 0.095
    pcm16 = np.clip(stereo * 32767.0, -32768, 32767).astype(np.int16)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    wavfile.write(out_path, SR, pcm16)
    print(f"Wrote original ambient BGM: {out_path} ({duration_seconds:.2f}s)")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--duration", type=float, required=True, help="Duration in seconds.")
    parser.add_argument(
        "--out",
        type=Path,
        default=Path("Manim/audio/bgm.wav"),
        help="Output WAV path.",
    )
    args = parser.parse_args()
    synthesize_bgm(args.duration, args.out)


if __name__ == "__main__":
    main()
