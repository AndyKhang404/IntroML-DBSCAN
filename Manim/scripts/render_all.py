"""Render all 6 Manim scenes and assemble the final narrated, subtitled video.

Supports fast preview (`--quality l`) and production 1080p30 (`--quality h`),
mixes the beat-synchronized neural voiceover with the original copyright-free
ambient background track, and produces both burned-in (`final.mp4`) and
soft-subtitle (`final_soft.mp4`) deliverables.

Owner: M5 (Manim video).
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import subprocess
import sys
from datetime import timedelta
from pathlib import Path

import srt

ROOT = Path(__file__).resolve().parents[2]
MANIM_DIR = ROOT / "Manim"
SCENES_DIR = MANIM_DIR / "scenes"
AUDIO_DIR = MANIM_DIR / "audio"
SUBTITLE_DIR = MANIM_DIR / "subtitles"
MEDIA_DIR = MANIM_DIR / "media"
MANIFEST_PATH = SCENES_DIR / "manifest.json"

QUALITY_SPECS = {
    "l": ("-ql", "480p15"),
    "m": ("-qm", "720p30"),
    "h": ("-qh", "1080p30"),
}


def probe_duration(path: Path) -> float:
    out = subprocess.run(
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
    return float(out.stdout.strip())


def render_one_scene(scene: dict, quality: str) -> tuple[str, Path]:
    flag, folder = QUALITY_SPECS[quality]
    scene_file = SCENES_DIR / scene["file"]
    class_name = scene["class"]
    cmd = [
        sys.executable,
        "-m",
        "manim",
        flag,
        "--media_dir",
        str(MEDIA_DIR),
        "--disable_caching",
    ]
    if quality == "h":
        cmd.extend(["--fps", "30"])
    cmd.extend([str(scene_file), class_name])

    print(f"[render] Scene {scene['id']} ({class_name}) starting...", flush=True)
    subprocess.run(cmd, check=True)
    clip = MEDIA_DIR / "videos" / scene_file.stem / folder / f"{class_name}.mp4"
    if not clip.is_file():
        raise FileNotFoundError(f"Expected rendered clip not found: {clip}")
    dur = probe_duration(clip)
    print(f"[render] Scene {scene['id']} done ({dur:.2f}s) -> {clip.name}", flush=True)
    return scene["id"], clip


def mux_scene_with_audio(scene_id: str, video_clip: Path, out_clip: Path) -> float:
    """Pair a rendered scene video with its exact beat-synced WAV track."""
    audio_wav = AUDIO_DIR / f"scene{scene_id}.wav"
    if not audio_wav.is_file():
        raise FileNotFoundError(f"Missing scene audio: {audio_wav}")
    v_dur = probe_duration(video_clip)
    a_dur = probe_duration(audio_wav)

    # Pad the last frame slightly if video is a fraction shorter than audio,
    # or trim cleanly to audio duration so every scene stays locked to narration.
    pad_s = max(0.0, a_dur - v_dur + 0.05)
    vf = f"tpad=stop_mode=clone:stop_duration={pad_s:.3f}" if pad_s > 0.01 else "null"
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-v",
            "error",
            "-i",
            str(video_clip),
            "-i",
            str(audio_wav),
            "-vf",
            vf,
            "-t",
            f"{a_dur:.3f}",
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-c:v",
            "libx264",
            "-preset",
            "medium",
            "-crf",
            "18",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "pcm_s16le",
            str(out_clip),
        ],
        check=True,
    )
    return probe_duration(out_clip)


def rebuild_full_srt(scene_durations: dict[str, float]) -> Path:
    merged: list[srt.Subtitle] = []
    offset = 0.0
    for scene_id in ("01", "02", "03", "04", "05", "06"):
        sub_path = AUDIO_DIR / f"scene{scene_id}.srt"
        cues = list(srt.parse(sub_path.read_text(encoding="utf-8")))
        for cue in cues:
            merged.append(
                srt.Subtitle(
                    index=0,
                    start=cue.start + timedelta(seconds=offset),
                    end=cue.end + timedelta(seconds=offset),
                    content=cue.content,
                )
            )
        offset += scene_durations[scene_id]
    SUBTITLE_DIR.mkdir(parents=True, exist_ok=True)
    full_srt = SUBTITLE_DIR / "full.srt"
    full_srt.write_text(srt.compose(merged, reindex=True), encoding="utf-8")
    return full_srt


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--quality",
        choices=("l", "m", "h"),
        default="h",
        help="Manim quality preset (l=480p15 preview, m=720p30, h=1080p30 final).",
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=1,
        help="Number of scenes to render concurrently (1 avoids Manim TeX cache races).",
    )
    parser.add_argument(
        "--skip-render",
        action="store_true",
        help="Skip Manim rendering and assemble from already-rendered clips.",
    )
    args = parser.parse_args()

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    scenes = manifest["scenes"]
    _, folder = QUALITY_SPECS[args.quality]

    clips: dict[str, Path] = {}
    if args.skip_render:
        for scene in scenes:
            stem = Path(scene["file"]).stem
            clips[scene["id"]] = MEDIA_DIR / "videos" / stem / folder / f"{scene['class']}.mp4"
    else:
        with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
            futs = [pool.submit(render_one_scene, s, args.quality) for s in scenes]
            for fut in concurrent.futures.as_completed(futs):
                sid, clip = fut.result()
                clips[sid] = clip

    muxed_dir = MEDIA_DIR / "muxed"
    muxed_dir.mkdir(parents=True, exist_ok=True)
    concat_file = MEDIA_DIR / "concat_scenes.txt"
    concat_lines: list[str] = []
    actual_durations: dict[str, float] = {}

    for scene in scenes:
        sid = scene["id"]
        out_clip = muxed_dir / f"scene{sid}_muxed.mkv"
        dur = mux_scene_with_audio(sid, clips[sid], out_clip)
        actual_durations[sid] = round(dur, 3)
        concat_lines.append(f"file '{out_clip.resolve()}'")

    concat_file.write_text("\n".join(concat_lines) + "\n", encoding="utf-8")
    full_srt = rebuild_full_srt(actual_durations)

    merged_raw = MEDIA_DIR / "merged_raw.mkv"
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
            str(concat_file),
            "-c",
            "copy",
            str(merged_raw),
        ],
        check=True,
    )

    total_dur = probe_duration(merged_raw)
    bgm_path = AUDIO_DIR / "bgm.wav"
    if not bgm_path.is_file():
        subprocess.run(
            [
                sys.executable,
                str(MANIM_DIR / "scripts" / "generate_bgm.py"),
                "--duration",
                f"{total_dur + 1.0:.2f}",
                "--out",
                str(bgm_path),
            ],
            check=True,
        )

    # Mix voiceover + soft copyright-free ambient music -> clean mastered video
    master_no_sub = MEDIA_DIR / "master_nosub.mp4"
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-v",
            "error",
            "-i",
            str(merged_raw),
            "-i",
            str(bgm_path),
            "-filter_complex",
            "[0:a]volume=1.0[vo];[1:a]volume=0.85[bg];[vo][bg]amix=inputs=2:duration=first:dropout_transition=2[aout]",
            "-map",
            "0:v:0",
            "-map",
            "[aout]",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-movflags",
            "+faststart",
            str(master_no_sub),
        ],
        check=True,
    )

    # 1) Soft-subtitle MP4
    final_soft = MEDIA_DIR / "final_soft.mp4"
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-v",
            "error",
            "-i",
            str(master_no_sub),
            "-i",
            str(full_srt),
            "-map",
            "0:v",
            "-map",
            "0:a",
            "-map",
            "1:0",
            "-c:v",
            "copy",
            "-c:a",
            "copy",
            "-c:s",
            "mov_text",
            "-metadata:s:s:0",
            "language=eng",
            "-movflags",
            "+faststart",
            str(final_soft),
        ],
        check=True,
    )

    # 2) Burned-in subtitle MP4 with sleek 3B1B dark-pill styling in the bottom safe zone
    final_burn = MEDIA_DIR / "final.mp4"
    srt_escaped = str(full_srt.resolve()).replace("\\", "/").replace(":", "\\:")
    style = (
        "FontName=Noto Sans,FontSize=13,PrimaryColour=&H00F2F5FA,"
        "BackColour=&HB00B0F19,BorderStyle=4,Outline=0,Shadow=0,"
        "MarginV=12,Alignment=2"
    )
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-v",
            "error",
            "-i",
            str(master_no_sub),
            "-vf",
            f"subtitles='{srt_escaped}':force_style='{style}'",
            "-c:v",
            "libx264",
            "-preset",
            "medium",
            "-crf",
            "18",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "copy",
            "-movflags",
            "+faststart",
            str(final_burn),
        ],
        check=True,
    )

    # Update manifest & durations.json
    (SCENES_DIR / "durations.json").write_text(
        json.dumps(actual_durations, indent=2) + "\n", encoding="utf-8"
    )
    for scene in scenes:
        scene["actual_seconds"] = actual_durations[scene["id"]]
        scene["status"] = "assembled"
    MANIFEST_PATH.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    print(f"\nDone! Total duration: {total_dur:.2f}s ({total_dur / 60:.2f} min)")
    print(f"  Burned-in final : {final_burn}")
    print(f"  Soft-sub final  : {final_soft}")
    print(f"  Subtitles       : {full_srt}")


if __name__ == "__main__":
    main()
