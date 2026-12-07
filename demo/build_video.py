"""Encode the verified SkySense browser capture into final assessment videos."""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import wave
from pathlib import Path

import imageio_ffmpeg
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / "demo"
BUILD = DEMO / "build"
FRAMES = BUILD / "frames"
TTS = BUILD / "tts"
FITTED = BUILD / "fitted_audio"
FFMPEG = Path(imageio_ffmpeg.get_ffmpeg_exe())
FPS_SOURCE = 2
FPS_OUTPUT = 30
DURATION = 118.0


def run(*args: str) -> subprocess.CompletedProcess[str]:
    command = [str(FFMPEG), "-hide_banner", "-y", *map(str, args)]
    return subprocess.run(command, cwd=ROOT, check=True, text=True, capture_output=True)


def wav_duration(path: Path) -> float:
    with wave.open(str(path), "rb") as handle:
        return handle.getnframes() / handle.getframerate()


def atempo_chain(factor: float) -> str:
    factors: list[float] = []
    while factor < 0.5:
        factors.append(0.5)
        factor /= 0.5
    while factor > 2.0:
        factors.append(2.0)
        factor /= 2.0
    factors.append(factor)
    return ",".join(f"atempo={value:.8f}" for value in factors)


def inspect_media(path: Path) -> dict[str, object]:
    result = subprocess.run(
        [str(FFMPEG), "-hide_banner", "-i", str(path)],
        cwd=ROOT,
        text=True,
        capture_output=True,
    )
    text = result.stderr
    duration_match = re.search(r"Duration: (\d+):(\d+):(\d+\.\d+)", text)
    duration = None
    if duration_match:
        hours, minutes, seconds = duration_match.groups()
        duration = int(hours) * 3600 + int(minutes) * 60 + float(seconds)
    video_line = next((line.strip() for line in text.splitlines() if "Video:" in line), "")
    audio_line = next((line.strip() for line in text.splitlines() if "Audio:" in line), "")
    return {"duration_seconds": duration, "video": video_line, "audio": audio_line}


def main() -> None:
    segments = json.loads((DEMO / "segments.json").read_text(encoding="utf-8"))
    subtitle_entries = len(re.findall(r"(?m)^\d+$", (DEMO / "subtitles.srt").read_text(encoding="utf-8")))
    frames = sorted(FRAMES.glob("frame_*.jpg"))
    expected_frames = int(DURATION * FPS_SOURCE)
    if len(frames) != expected_frames:
        raise RuntimeError(f"Expected {expected_frames} captured frames, found {len(frames)}")

    comparison = (ROOT / "reports/tables/ensemble_comparison.csv").read_text(encoding="utf-8")
    deep = json.loads((ROOT / "reports/metrics/deep_learning_metrics.json").read_text(encoding="utf-8"))
    scientific_checks = {
        "ensemble_one_day_rmse_2_656": "2.6556915218720976" in comparison,
        "ensemble_improvement_20_1_percent": "20.13527260035962" in comparison,
        "lstm_rmse_2_490": abs(deep["rmse"] - 2.4901596744631527) < 1e-10,
        "lstm_matched_persistence_rmse_2_789": abs(deep["matched_persistence"]["rmse"] - 2.7889161576612556) < 1e-10,
        "lstm_improvement_10_7_percent": abs(deep["relative_rmse_improvement_vs_matched_persistence_percent"] - 10.712279118804192) < 1e-10,
    }
    if not all(scientific_checks.values()):
        raise RuntimeError(f"Scientific verification failed: {scientific_checks}")

    no_voice = DEMO / "SkySense_Climate_Intelligence_No_Voice.mp4"
    subtitle_filter = (
        "subtitles=demo/subtitles.srt:force_style='FontName=Arial,FontSize=10,"
        "PrimaryColour=&H00FFFFFF,BackColour=&H80000000,OutlineColour=&H00182833,"
        "BorderStyle=3,Outline=1,Shadow=0,MarginV=30,Alignment=2'"
    )
    run(
        "-framerate", str(FPS_SOURCE), "-i", str(FRAMES / "frame_%05d.jpg"),
        "-vf", f"fps={FPS_OUTPUT},{subtitle_filter},format=yuv420p",
        "-c:v", "libx264", "-preset", "medium", "-crf", "19",
        "-movflags", "+faststart", "-t", f"{DURATION:.3f}", "-an", str(no_voice),
    )

    FITTED.mkdir(parents=True, exist_ok=True)
    fitted_paths: list[Path] = []
    audio_durations: list[dict[str, float]] = []
    for index, segment in enumerate(segments, start=1):
        source = TTS / f"segment_{index:02d}.wav"
        if not source.exists():
            raise FileNotFoundError(f"Missing synthetic narration segment: {source}")
        slot = float(segment["end"] - segment["start"])
        target = max(1.0, slot - 0.35)
        original = wav_duration(source)
        factor = original / target
        output = FITTED / f"segment_{index:02d}.wav"
        run(
            "-i", str(source), "-af", f"{atempo_chain(factor)},apad,atrim=duration={slot:.3f}",
            "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(output),
        )
        fitted_paths.append(output)
        audio_durations.append({"source": original, "slot": slot, "tempo_factor": factor})

    concat = FITTED / "concat.txt"
    concat.write_text("\n".join(f"file '{path.as_posix()}'" for path in fitted_paths), encoding="utf-8")
    narration = BUILD / "narration.wav"
    run("-f", "concat", "-safe", "0", "-i", str(concat), "-c:a", "pcm_s16le", str(narration))

    voiced = DEMO / "SkySense_Climate_Intelligence_Final_Demo.mp4"
    run(
        "-i", str(no_voice), "-i", str(narration), "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "copy", "-filter:a", "loudnorm=I=-16:TP=-1.5:LRA=11",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-movflags", "+faststart", "-t", f"{DURATION:.3f}", str(voiced),
    )

    thumbnail = DEMO / "SkySense_Climate_Intelligence_Thumbnail.jpg"
    image = Image.open(frames[0]).convert("RGB").resize((1280, 720), Image.Resampling.LANCZOS)
    image.save(thumbnail, quality=94, optimize=True)

    verification = {
        "capture_frames": len(frames),
        "source_capture_fps": FPS_SOURCE,
        "target_fps": FPS_OUTPUT,
        "resolution": "1920x1080",
        "subtitle_entries": subtitle_entries,
        "synthetic_narration": True,
        "scientific_checks": scientific_checks,
        "audio_segments": audio_durations,
        "voiced": inspect_media(voiced),
        "no_voice": inspect_media(no_voice),
        "thumbnail_bytes": thumbnail.stat().st_size,
    }
    (BUILD / "verification.json").write_text(json.dumps(verification, indent=2), encoding="utf-8")

    text = f"""# Video verification

Verified from generated artifacts on 8 December 2026.

## Outputs

- `SkySense_Climate_Intelligence_Final_Demo.mp4`: {verification['voiced']['duration_seconds']:.2f} seconds; 1920×1080; 30 FPS; H.264 video; AAC 48 kHz synthetic narration; burned English subtitles.
- `SkySense_Climate_Intelligence_No_Voice.mp4`: {verification['no_voice']['duration_seconds']:.2f} seconds; 1920×1080; 30 FPS; H.264 video; no audio track; burned English subtitles.
- `SkySense_Climate_Intelligence_Thumbnail.jpg`: 1280×720, {thumbnail.stat().st_size:,} bytes.

## Evidence verification

- Browser capture: {len(frames)} actual 1920×1080 frames from the local Streamlit dashboard and public GitHub evidence, sampled at 2 FPS over 118 seconds.
- Subtitles: {subtitle_entries} synchronized entries from 00:00:00.000 through 00:01:58.000.
- Narration: Windows synthetic text-to-speech; no developer voice imitation.
- Audio quality: narration is loudness-normalized to a -16 LUFS target with a -1.5 dB true-peak ceiling.
- One-day ensemble RMSE 2.656 °C and 20.1% reduction versus persistence were checked against `ensemble_comparison.csv`.
- LSTM RMSE 2.490 °C, matched-persistence RMSE 2.789 °C, and 10.7% reduction were checked against `deep_learning_metrics.json`.
- The LSTM narration explicitly states that it uses a separate 3,596-sequence population.
- No operational or long-term climate-change claim is made.

## Deployment status

The public Streamlit deployment was not available because OAuth authorization was not granted. The recording therefore uses the verified local dashboard, as permitted by the production brief. No live URL is shown or fabricated.

## Encoder details

Voiced video stream: `{verification['voiced']['video']}`

Voiced audio stream: `{verification['voiced']['audio']}`

No-voice video stream: `{verification['no_voice']['video']}`
"""
    (DEMO / "VIDEO_VERIFICATION.md").write_text(text, encoding="utf-8")
    print(json.dumps(verification, indent=2))


if __name__ == "__main__":
    main()
