"""Generate beat-synchronized neural voiceover clips, timings, and subtitles.

Uses Microsoft Edge Neural TTS (`en-US-AndrewMultilingualNeural`) via `uvx edge-tts`,
trims dead silence, measures exact durations, concatenates per-scene audio with
consistent inter-beat breathing pauses, and writes `Manim/audio/beats.json`,
`Manim/audio/sceneXX.{mp3,srt,txt}`, and `Manim/scenes/durations.json`.

Owner: M5 (Manim video).
"""

from __future__ import annotations

import concurrent.futures
import json
import re
import subprocess
from datetime import timedelta
from pathlib import Path

import srt
from narration_script import (
    BEAT_GAP_SECONDS,
    RATE,
    SCENE_TAIL_SECONDS,
    SCENES,
    VOICE,
)

ROOT = Path(__file__).resolve().parents[2]
AUDIO_DIR = ROOT / "Manim" / "audio"
BEATS_DIR = AUDIO_DIR / "beats"
SCENES_DIR = ROOT / "Manim" / "scenes"
SUBTITLE_DIR = ROOT / "Manim" / "subtitles"


def probe_duration(path: Path) -> float:
    result = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=nw=1:nk=1",
            str(path),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    return float(result.stdout.strip())


def tts_pronunciation(text: str) -> str:
    """Normalize technical acronyms for clear TTS pronunciation while keeping captions intact."""
    text = re.sub(r"\bHDBSCAN\b", "H dee-bee-scan", text)
    text = re.sub(r"\bDBSCAN\b", "dee-bee-scan", text)
    text = re.sub(r"\bk-dist\b", "k distance", text)
    text = re.sub(r"\b4-dist\b", "4 distance", text)
    text = re.sub(r"\bk-th\b", "kayth", text)
    text = re.sub(r"\bMinPts\b", "min points", text)
    return text


def synth_beat(beat_id: str, text: str) -> tuple[str, float, Path]:
    """Synthesize a single beat, normalize/trim silence, and return duration."""
    raw_mp3 = BEATS_DIR / f"{beat_id}_raw.mp3"
    clean_wav = BEATS_DIR / f"{beat_id}.wav"

    if clean_wav.is_file() and clean_wav.stat().st_size > 4000:
        return beat_id, probe_duration(clean_wav), clean_wav

    spoken_text = tts_pronunciation(text)
    last_err: Exception | None = None
    for attempt in range(4):
        try:
            subprocess.run(
                [
                    "uvx",
                    "edge-tts",
                    "--voice",
                    VOICE,
                    f"--rate={RATE}",
                    "--text",
                    spoken_text,
                    "--write-media",
                    str(raw_mp3),
                ],
                check=True,
                capture_output=True,
                text=True,
                timeout=45,
            )
            last_err = None
            break
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as exc:
            last_err = exc
            import time

            time.sleep(1.5 * (attempt + 1))
    if last_err is not None:
        raise last_err

    # Trim dead leading/trailing silence and convert to uniform 48kHz stereo PCM WAV
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-v",
            "error",
            "-i",
            str(raw_mp3),
            "-af",
            (
                "silenceremove=start_periods=1:start_silence=0.05:start_threshold=-45dB,"
                "areverse,"
                "silenceremove=start_periods=1:start_silence=0.08:start_threshold=-45dB,"
                "areverse,"
                "apad=pad_dur=0.04"
            ),
            "-ar",
            "48000",
            "-ac",
            "2",
            str(clean_wav),
        ],
        check=True,
    )
    raw_mp3.unlink(missing_ok=True)
    duration = probe_duration(clean_wav)
    return beat_id, duration, clean_wav


def split_words(text: str, max_chars: int = 50) -> list[str]:
    chunks: list[str] = []
    current: list[str] = []
    for word in text.split():
        candidate = " ".join([*current, word])
        if current and len(candidate) > max_chars:
            chunks.append(" ".join(current))
            current = [word]
        else:
            current.append(word)
    if current:
        chunks.append(" ".join(current))
    return chunks


def format_caption_chunks(text: str, width: int = 50) -> list[str]:
    """Break a beat into crisp 1–2 line subtitle cards at natural punctuation."""
    clauses = re.split(r"(?<=[,;:.!?—])\s+", text.strip())
    groups: list[str] = []
    current = ""
    for clause in clauses:
        candidate = f"{current} {clause}".strip()
        if current and len(split_words(candidate, width)) > 2:
            groups.append(current)
            current = clause
        else:
            current = candidate
    if current:
        groups.append(current)

    result: list[str] = []
    for group in groups:
        lines = split_words(group, width)
        for i in range(0, len(lines), 2):
            result.append("\n".join(lines[i : i + 2]))
    return result


def make_silence_wav(path: Path, seconds: float) -> None:
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-v",
            "error",
            "-f",
            "lavfi",
            "-i",
            "anullsrc=r=48000:cl=stereo",
            "-t",
            f"{seconds:.4f}",
            str(path),
        ],
        check=True,
    )


def main() -> None:
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    BEATS_DIR.mkdir(parents=True, exist_ok=True)
    SUBTITLE_DIR.mkdir(parents=True, exist_ok=True)

    all_beats = [(bid, txt) for beats in SCENES.values() for bid, txt in beats]
    print(f"Synthesizing {len(all_beats)} narration beats with {VOICE} (rate={RATE})...")

    durations_map: dict[str, float] = {}
    wav_map: dict[str, Path] = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(synth_beat, bid, txt) for bid, txt in all_beats]
        for fut in concurrent.futures.as_completed(futures):
            bid, dur, wav_path = fut.result()
            durations_map[bid] = dur
            wav_map[bid] = wav_path
            print(f"  {bid}: {dur:.2f}s", flush=True)

    gap_wav = BEATS_DIR / "_gap.wav"
    tail_wav = BEATS_DIR / "_tail.wav"
    make_silence_wav(gap_wav, BEAT_GAP_SECONDS)
    make_silence_wav(tail_wav, SCENE_TAIL_SECONDS)

    beats_meta: dict[str, dict] = {}
    scene_durations: dict[str, float] = {}
    full_subs: list[srt.Subtitle] = []
    global_offset = 0.0

    for scene_id, beats in SCENES.items():
        concat_list = BEATS_DIR / f"concat_{scene_id}.txt"
        concat_lines: list[str] = []
        scene_subs: list[srt.Subtitle] = []
        scene_text_parts: list[str] = []
        cursor = 0.0
        scene_beats_info: list[dict] = []

        for idx, (bid, text) in enumerate(beats):
            speech_dur = durations_map[bid]
            is_last = idx == len(beats) - 1
            pad = SCENE_TAIL_SECONDS if is_last else BEAT_GAP_SECONDS
            slot_dur = speech_dur + pad

            concat_lines.append(f"file '{wav_map[bid].resolve()}'")
            concat_lines.append(f"file '{(tail_wav if is_last else gap_wav).resolve()}'")

            # Build subtitle cards proportional to character length within speech_dur
            cards = format_caption_chunks(text)
            total_chars = max(1, sum(len(c) for c in cards))
            card_cursor = cursor
            for card in cards:
                card_dur = speech_dur * (len(card) / total_chars)
                scene_subs.append(
                    srt.Subtitle(
                        index=0,
                        start=timedelta(seconds=card_cursor),
                        end=timedelta(seconds=card_cursor + card_dur),
                        content=card,
                    )
                )
                full_subs.append(
                    srt.Subtitle(
                        index=0,
                        start=timedelta(seconds=global_offset + card_cursor),
                        end=timedelta(seconds=global_offset + card_cursor + card_dur),
                        content=card,
                    )
                )
                card_cursor += card_dur

            scene_beats_info.append(
                {
                    "id": bid,
                    "start": round(cursor, 4),
                    "speech_duration": round(speech_dur, 4),
                    "slot_duration": round(slot_dur, 4),
                    "text": text,
                }
            )
            scene_text_parts.append(text)
            cursor += slot_dur

        concat_list.write_text("\n".join(concat_lines) + "\n", encoding="utf-8")
        scene_wav = AUDIO_DIR / f"scene{scene_id}.wav"
        scene_mp3 = AUDIO_DIR / f"scene{scene_id}.mp3"

        # Concat WAV losslessly, then encode clean MP3 (192 kbps) with gentle broadcast polish
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-v",
                "error",
                "-f",
                "concat",
                "-safe",
                "0",
                "-i",
                str(concat_list),
                "-af",
                "highpass=f=80,loudnorm=I=-16:TP=-1.5:LRA=11",
                str(scene_wav),
            ],
            check=True,
        )
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-v",
                "error",
                "-i",
                str(scene_wav),
                "-c:a",
                "libmp3lame",
                "-b:a",
                "192k",
                str(scene_mp3),
            ],
            check=True,
        )
        exact_scene_dur = round(probe_duration(scene_wav), 3)
        scene_durations[scene_id] = exact_scene_dur
        beats_meta[scene_id] = {
            "duration": exact_scene_dur,
            "beats": scene_beats_info,
        }

        (AUDIO_DIR / f"scene{scene_id}.txt").write_text(
            " ".join(scene_text_parts) + "\n", encoding="utf-8"
        )
        (AUDIO_DIR / f"scene{scene_id}.srt").write_text(
            srt.compose(scene_subs, reindex=True), encoding="utf-8"
        )
        global_offset += exact_scene_dur
        print(f"Scene {scene_id}: {exact_scene_dur:.2f}s ({len(beats)} beats)")

    (AUDIO_DIR / "beats.json").write_text(json.dumps(beats_meta, indent=2) + "\n", encoding="utf-8")
    (SCENES_DIR / "durations.json").write_text(
        json.dumps(scene_durations, indent=2) + "\n", encoding="utf-8"
    )
    (SUBTITLE_DIR / "full.srt").write_text(srt.compose(full_subs, reindex=True), encoding="utf-8")

    total = sum(scene_durations.values())
    print(f"\nTotal narration duration: {total:.2f}s ({total / 60:.2f} min)")
    print(
        f"Wrote {AUDIO_DIR / 'beats.json'} and {SUBTITLE_DIR / 'full.srt'} ({len(full_subs)} cues)"
    )


if __name__ == "__main__":
    main()
