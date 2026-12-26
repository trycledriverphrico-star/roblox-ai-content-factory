"""Render a vertical MP4 from a content pack, with optional user-supplied media."""
import shutil
import subprocess
import tempfile
import textwrap
from pathlib import Path

_FONT_CANDIDATES = (
    "/system/fonts/Roboto-Regular.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
)


class VideoRenderError(RuntimeError):
    """Raised when a playable MP4 cannot be rendered."""


def _filter_path(path: Path) -> str:
    return str(path.resolve()).replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")


def render_content_pack(
    pack,
    output: Path | str,
    ffmpeg: str = "ffmpeg",
    footage: Path | str | None = None,
    audio: Path | str | None = None,
    voice: bool = False,
) -> Path:
    """Create a 720x1280 MP4; optionally add local footage/audio or offline eSpeak narration."""
    executable = shutil.which(ffmpeg)
    if not executable:
        raise VideoRenderError("FFmpeg is not installed. On Termux run: pkg install ffmpeg")
    font = next((Path(p) for p in _FONT_CANDIDATES if Path(p).is_file()), None)
    if font is None:
        raise VideoRenderError("No supported font found. Install a system font, then try again.")
    footage_path = Path(footage) if footage else None
    audio_path = Path(audio) if audio else None
    for label, media_path in (("Gameplay footage", footage_path), ("Audio", audio_path)):
        if media_path is not None and (not media_path.is_file() or media_path.stat().st_size == 0):
            raise VideoRenderError(f"{label} file not found or empty: {media_path}")
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    duration = int(pack.duration_seconds)
    beats = pack.script
    if not beats:
        raise VideoRenderError("The content pack has no script beats.")

    with tempfile.TemporaryDirectory(prefix="roblox-video-") as temp:
        temp_dir = Path(temp)
        if voice:
            speaker = shutil.which("espeak-ng") or shutil.which("espeak")
            if not speaker:
                raise VideoRenderError(
                    "Offline voice needs eSpeak NG. Install it in Termux with: pkg install espeak-ng"
                )
            narration_text = " ".join(
                [pack.title, pack.hook] + [beat.narration for beat in beats]
            )
            generated_audio = temp_dir / "narration.wav"
            try:
                spoken = subprocess.run(
                    [speaker, "-s", "155", "-w", str(generated_audio), narration_text],
                    capture_output=True, text=True, timeout=180,
                )
            except subprocess.TimeoutExpired as exc:
                raise VideoRenderError("Offline voice generation timed out.") from exc
            if spoken.returncode != 0 or not generated_audio.is_file() or generated_audio.stat().st_size == 0:
                detail = (spoken.stderr or "eSpeak could not create narration audio.").strip()
                raise VideoRenderError(f"Offline voice generation failed: {detail[-500:]}")
            audio_path = generated_audio
        title_file = temp_dir / "title.txt"
        hook_file = temp_dir / "hook.txt"
        title_file.write_text(textwrap.fill(pack.title, 24), encoding="utf-8")
        hook_file.write_text(textwrap.fill(pack.hook, 25), encoding="utf-8")
        filters = []
        if footage_path:
            filters.append(
                "[0:v]scale=720:1280:force_original_aspect_ratio=increase,"
                f"crop=720:1280,fps=30,trim=duration={duration},setpts=PTS-STARTPTS[base]"
            )
        else:
            filters.append(
                f"color=c=0x172554:s=720x1280:r=30:d={duration}[base]"
            )
        filters.extend([
            f"[base]drawtext=fontfile='{_filter_path(font)}':textfile='{_filter_path(title_file)}':fontcolor=white:fontsize=54:x=(w-text_w)/2:y=150:line_spacing=18:box=1:boxcolor=black@0.55:boxborderw=28:enable='between(t,0,4)'[v1]",
            f"[v1]drawtext=fontfile='{_filter_path(font)}':textfile='{_filter_path(hook_file)}':fontcolor=yellow:fontsize=38:x=(w-text_w)/2:y=390:line_spacing=16:box=1:boxcolor=black@0.50:boxborderw=22:enable='between(t,3,8)'[v2]",
        ])
        previous = "v2"
        slot = max(1.0, (duration - 8) / len(beats))
        for index, beat in enumerate(beats):
            start = 8 + index * slot
            end = duration if index == len(beats) - 1 else min(duration, start + slot)
            card = temp_dir / f"beat-{index}.txt"
            card.write_text(
                textwrap.fill(f"{beat.narration}\n\nVISUAL: {beat.visual}", 30),
                encoding="utf-8",
            )
            current = f"v{index + 3}"
            filters.append(
                f"[{previous}]drawtext=fontfile='{_filter_path(font)}':textfile='{_filter_path(card)}':"
                f"fontcolor=white:fontsize=34:x=(w-text_w)/2:y=570:line_spacing=16:"
                f"box=1:boxcolor=black@0.58:boxborderw=26:"
                f"enable='between(t,{start:.2f},{end:.2f})'[{current}]"
            )
            previous = current

        command = [executable, "-hide_banner", "-loglevel", "error", "-y"]
        if footage_path:
            command.extend(["-stream_loop", "-1", "-i", str(footage_path)])
        else:
            command.extend(["-f", "lavfi", "-i", f"color=c=0x172554:s=720x1280:r=30:d={duration}"])
        if audio_path:
            command.extend(["-i", str(audio_path)])
        command.extend([
            "-filter_complex", ";".join(filters),
            "-map", f"[{previous}]",
            "-t", str(duration),
            "-c:v", "mpeg4", "-q:v", "5", "-pix_fmt", "yuv420p",
        ])
        if audio_path:
            audio_input_index = 1 if footage_path else 1
            command.extend(["-map", f"{audio_input_index}:a:0", "-c:a", "aac", "-b:a", "128k", "-af", "apad"])
        else:
            command.append("-an")
        command.extend(["-movflags", "+faststart", str(output)])
        try:
            completed = subprocess.run(command, capture_output=True, text=True, timeout=600)
        except subprocess.TimeoutExpired as exc:
            raise VideoRenderError("Video rendering timed out. Try a shorter duration.") from exc
        if completed.returncode != 0 or not output.is_file() or output.stat().st_size == 0:
            detail = (completed.stderr or "FFmpeg could not create the MP4.").strip()
            raise VideoRenderError(f"Video rendering failed: {detail[-700:]}")
    return output
