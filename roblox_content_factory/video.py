"""Render a silent vertical MP4 slideshow from a content pack using FFmpeg."""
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


def render_content_pack(pack, output: Path | str, ffmpeg: str = "ffmpeg") -> Path:
    """Create a 720x1280 silent MP4 with title, hook, and timed script cards."""
    executable = shutil.which(ffmpeg)
    if not executable:
        raise VideoRenderError("FFmpeg is not installed. On Termux run: pkg install ffmpeg")
    font = next((Path(p) for p in _FONT_CANDIDATES if Path(p).is_file()), None)
    if font is None:
        raise VideoRenderError("No supported font found. Install a system font, then try again.")
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    duration = int(pack.duration_seconds)
    beats = pack.script
    if not beats:
        raise VideoRenderError("The content pack has no script beats.")

    with tempfile.TemporaryDirectory(prefix="roblox-video-") as temp:
        temp_dir = Path(temp)
        title_file = temp_dir / "title.txt"
        hook_file = temp_dir / "hook.txt"
        title_file.write_text(textwrap.fill(pack.title, 24), encoding="utf-8")
        hook_file.write_text(textwrap.fill(pack.hook, 25), encoding="utf-8")
        filters = [
            f"drawtext=fontfile='{_filter_path(font)}':textfile='{_filter_path(title_file)}':fontcolor=white:fontsize=54:x=(w-text_w)/2:y=150:line_spacing=18:box=1:boxcolor=black@0.45:boxborderw=28:enable='between(t,0,4)'",
            f"drawtext=fontfile='{_filter_path(font)}':textfile='{_filter_path(hook_file)}':fontcolor=yellow:fontsize=38:x=(w-text_w)/2:y=390:line_spacing=16:box=1:boxcolor=black@0.40:boxborderw=22:enable='between(t,3,8)'",
        ]
        slot = max(1.0, (duration - 8) / len(beats))
        for index, beat in enumerate(beats):
            start = 8 + index * slot
            end = duration if index == len(beats) - 1 else min(duration, start + slot)
            card = temp_dir / f"beat-{index}.txt"
            card.write_text(textwrap.fill(f"{beat.narration}\n\nVISUAL: {beat.visual}", 30), encoding="utf-8")
            filters.append(
                f"drawtext=fontfile='{_filter_path(font)}':textfile='{_filter_path(card)}':fontcolor=white:fontsize=34:x=(w-text_w)/2:y=570:line_spacing=16:box=1:boxcolor=black@0.48:boxborderw=26:enable='between(t,{start:.2f},{end:.2f})'"
            )
        command = [
            executable, "-hide_banner", "-loglevel", "error", "-y",
            "-f", "lavfi", "-i", f"color=c=0x172554:s=720x1280:r=30:d={duration}",
            "-vf", ",".join(filters), "-an", "-c:v", "mpeg4", "-q:v", "5",
            "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(output),
        ]
        try:
            completed = subprocess.run(command, capture_output=True, text=True, timeout=600)
        except subprocess.TimeoutExpired as exc:
            raise VideoRenderError("Video rendering timed out. Try a shorter duration.") from exc
        if completed.returncode != 0 or not output.is_file() or output.stat().st_size == 0:
            detail = (completed.stderr or "FFmpeg could not create the MP4.").strip()
            raise VideoRenderError(f"Video rendering failed: {detail[-700:]}")
    return output
