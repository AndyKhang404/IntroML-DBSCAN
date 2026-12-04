"""Build timing metadata and a merged subtitle file for the final video.

Owner: M5 (Manim video). Run this after generating the per-scene TTS clips and
before rendering the final scenes. It does not import Manim.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
from datetime import timedelta
from pathlib import Path

import srt

ROOT = Path(__file__).resolve().parents[2]
AUDIO_DIR = ROOT / "Manim" / "audio"
SUBTITLE_DIR = ROOT / "Manim" / "subtitles"
SCENES_DIR = ROOT / "Manim" / "scenes"
MANIFEST_PATH = SCENES_DIR / "manifest.json"
PAD_SECONDS = 0.30
MIN_TOTAL_SECONDS = 300.0
SCENE_IDS = ("01", "02", "03", "04", "05", "06")
VIDEO_DIR = ROOT / "Manim" / "media" / "videos"


def media_duration(path: Path) -> float:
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


def split_words(text: str, max_chars: int) -> list[str]:
    """Split text into chunks of at most ``max_chars`` characters."""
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


def cue_groups(text: str, width: int = 56) -> list[str]:
    """Group clauses into cues of at most two visual lines.

    Splitting on punctuation first keeps most cues from ending mid-clause.
    """
    clauses = re.split(r"(?<=[,;:.!?])\s+", text)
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

    merged: list[str] = []
    for group in groups:
        if merged and len(group.split()) <= 3:
            candidate = f"{merged[-1]} {group}"
            if len(split_words(candidate, width)) <= 2:
                merged[-1] = candidate
                continue
        merged.append(group)

    result: list[str] = []
    for group in merged:
        lines = split_words(group, width)
        result.extend(
            "\n".join(lines[index : index + 2]) for index in range(0, len(lines), 2)
        )
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--from-video",
        action="store_true",
        help="Use the rendered 1080p30 clips instead of audio durations.",
    )
    args = parser.parse_args()

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    if args.from_video:
        durations = {}
        for scene in manifest["scenes"]:
            video = (
                VIDEO_DIR
                / Path(scene["file"]).stem
                / "1080p30"
                / f"{scene['class']}.mp4"
            )
            durations[scene["id"]] = media_duration(video)
    else:
        durations = {
            scene_id: media_duration(AUDIO_DIR / f"scene{scene_id}.mp3") + PAD_SECONDS
            for scene_id in SCENE_IDS
        }
    total = sum(durations.values())
    if total < MIN_TOTAL_SECONDS:
        bonus = (MIN_TOTAL_SECONDS - total) / len(SCENE_IDS)
        durations = {scene_id: value + bonus for scene_id, value in durations.items()}
        total = sum(durations.values())

    durations = {scene_id: round(value, 3) for scene_id, value in durations.items()}
    (SCENES_DIR / "durations.json").write_text(
        json.dumps(durations, indent=2) + "\n", encoding="utf-8"
    )

    for scene in manifest["scenes"]:
        scene["actual_seconds"] = durations[scene["id"]]
        scene["status"] = "rendered"
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    merged: list[srt.Subtitle] = []
    offset = 0.0
    last_end = timedelta(0)
    for scene_id in SCENE_IDS:
        subtitle_path = AUDIO_DIR / f"scene{scene_id}.srt"
        cues = list(srt.parse(subtitle_path.read_text(encoding="utf-8")))
        for cue in cues:
            cue.start += timedelta(seconds=offset)
            cue.end += timedelta(seconds=offset)
            if cue.start < last_end:
                cue.start = last_end
            if cue.end <= cue.start:
                cue.end = cue.start + timedelta(milliseconds=200)
            text = " ".join(cue.content.split())
            chunks = cue_groups(text)
            total_chars = max(1, sum(len(chunk) for chunk in chunks))
            cursor = cue.start
            total_seconds = (cue.end - cue.start).total_seconds()
            for chunk in chunks:
                share = len(chunk) / total_chars
                start = cursor
                end = cursor + timedelta(seconds=total_seconds * share)
                merged.append(
                    srt.Subtitle(
                        index=0,
                        start=start,
                        end=end,
                        content=chunk,
                    )
                )
                cursor = end
                last_end = end
        offset += durations[scene_id]

    SUBTITLE_DIR.mkdir(parents=True, exist_ok=True)
    (SUBTITLE_DIR / "full.srt").write_text(
        srt.compose(merged, reindex=True), encoding="utf-8"
    )
    print(f"total video duration: {total:.3f}s ({total / 60.0:.2f} min)")
    print(f"wrote {SCENES_DIR / 'durations.json'}")
    print(f"wrote {SUBTITLE_DIR / 'full.srt'} ({len(merged)} cues)")



if __name__ == "__main__":
    main()
