"""Build a frame-matched 16:9 thumbnail from the final rendered episode video.

This uses an actual frame from the episode, not a separately illustrated substitute.
It remains a draft asset and never uploads or publishes anything.
"""
from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont


def _font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = (
        ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
         "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf"]
        if bold else
        ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
         "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf"]
    )
    for candidate in candidates:
        if Path(candidate).is_file():
            return ImageFont.truetype(candidate, size=size)
    return ImageFont.load_default()


def compose_thumbnail(frame: Image.Image, output: Path, headline: str, subline: str) -> None:
    """Compose a 1280x720 thumbnail with the real rendered frame as its hero image."""
    output.parent.mkdir(parents=True, exist_ok=True)
    frame = frame.convert("RGB")
    # Cinematic blurred full-bleed backdrop, then a crisp portrait crop from the
    # exact same rendered frame to make the thumbnail visibly match the episode.
    background = Image.new("RGB", (1280, 720), (8, 16, 38))
    cover_scale = max(1280 / frame.width, 720 / frame.height)
    cover = frame.resize((round(frame.width * cover_scale), round(frame.height * cover_scale)), Image.Resampling.LANCZOS)
    left = (cover.width - 1280) // 2
    top = (cover.height - 720) // 2
    background.paste(cover.crop((left, top, left + 1280, top + 720)), (0, 0))
    background = background.filter(ImageFilter.GaussianBlur(24))
    background = ImageEnhance.Brightness(background).enhance(0.28)
    background = ImageEnhance.Color(background).enhance(0.65)

    # Actual 9:16 episode frame is kept intact in a tall, rounded panel.
    panel = frame.copy()
    panel.thumbnail((440, 680), Image.Resampling.LANCZOS)
    panel_bg = Image.new("RGB", (456, 696), (37, 220, 255))
    px = (456 - panel.width) // 2
    py = (696 - panel.height) // 2
    panel_bg.paste(panel, (px, py))
    mask = Image.new("L", panel_bg.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, 455, 695), radius=28, fill=255)
    background.paste(panel_bg, (36, 12), mask)

    draw = ImageDraw.Draw(background)
    # Contrast panel is deliberately separate from the real-frame area.
    draw.rounded_rectangle((520, 54, 1240, 650), radius=34, fill=(7, 16, 40), outline=(37, 220, 255), width=5)
    draw.text((570, 104), "ROBLOX CHALLENGE PH", font=_font(27), fill=(130, 238, 255), stroke_width=1, stroke_fill=(4, 10, 28))
    # Fit and wrap long headlines inside the text panel; never allow clipping.
    headline_lines = []
    words = headline.split()
    current = ""
    headline_font = _font(66)
    max_text_width = 620
    for word in words:
        candidate = f"{current} {word}".strip()
        if draw.textbbox((0, 0), candidate, font=headline_font, stroke_width=3)[2] <= max_text_width:
            current = candidate
        else:
            if current:
                headline_lines.append(current)
            current = word
    if current:
        headline_lines.append(current)
    while headline_font.size > 42 and any(
        draw.textbbox((0, 0), line, font=headline_font, stroke_width=3)[2] > max_text_width
        for line in headline_lines
    ):
        headline_font = _font(headline_font.size - 2)
    draw.multiline_text((570, 205), "\\n".join(headline_lines), font=headline_font, fill="white", spacing=8, stroke_width=3, stroke_fill=(5, 12, 30))
    draw.text((574, 485), subline, font=_font(30), fill=(67, 229, 255), stroke_width=1, stroke_fill=(4, 10, 28))
    draw.text((574, 585), "PLAY  •  JUMP  •  WIN", font=_font(22), fill=(230, 240, 255))
    background.save(output, format="PNG", optimize=True)


def create_from_video(video: Path, episode_folder: Path, timestamp: float | None = None) -> Path:
    story_path = episode_folder / "story" / "story.json"
    manifest_path = episode_folder / "renders" / "render_manifest.json"
    if not video.is_file() or not story_path.is_file() or not manifest_path.is_file():
        raise FileNotFoundError("Final video, story, and render manifest are required.")
    story = json.loads(story_path.read_text(encoding="utf-8"))
    render = json.loads(manifest_path.read_text(encoding="utf-8"))
    duration = float(render["duration_seconds"])
    seek = timestamp if timestamp is not None else min(max(duration * 0.45, 2.0), duration - 1.0)
    if not 0 <= seek < duration:
        raise ValueError("Thumbnail frame timestamp must fall inside the rendered video.")
    temp_frame = episode_folder / "thumbnail" / "rendered_source_frame.jpg"
    temp_frame.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{seek:.3f}",
         "-i", str(video), "-frames:v", "1", "-q:v", "2", str(temp_frame)],
        check=True, capture_output=True,
    )
    if not temp_frame.is_file() or temp_frame.stat().st_size < 1000:
        raise RuntimeError("Could not extract a valid frame from the final MP4.")
    theme = story.get("world_theme", "")
    headline = "7 DOORS. 1 SAFE PATH!" if theme == "seven_doors" else (
        "SAVE THE SKY ISLAND" if theme == "sky_fortress" else "THE LAVA OBBY"
    )
    subline = "CAN YOU SPOT THE PATTERN?" if theme == "seven_doors" else (
        "FIND 3 WIND KEYS" if theme == "sky_fortress" else "CAN YOU REACH THE EXIT?"
    )
    output = episode_folder / "thumbnail" / "thumbnail_preview.png"
    with Image.open(temp_frame) as frame:
        compose_thumbnail(frame, output, headline, subline)
    temp_frame.unlink(missing_ok=True)
    spec_path = episode_folder / "thumbnail" / "thumbnail_spec.json"
    spec = json.loads(spec_path.read_text(encoding="utf-8")) if spec_path.is_file() else {}
    spec.update({
        "episode_id": render.get("episode_id"),
        "canvas": {"width": 1280, "height": 720, "aspect_ratio": "16:9"},
        "thumbnail_source": "actual_frame_extracted_from_final_episode_mp4",
        "source_video": "renders/final/ROBLOX_CHALLENGE_PH_FINAL.mp4",
        "source_frame_seconds": round(seek, 3),
        "draft_only": True,
        "creator_review_required": True,
    })
    spec_path.write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return output


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--episode-folder", type=Path, required=True)
    parser.add_argument("--timestamp", type=float)
    args = parser.parse_args()
    video = args.episode_folder / "renders" / "final" / "ROBLOX_CHALLENGE_PH_FINAL.mp4"
    output = create_from_video(video, args.episode_folder, args.timestamp)
    print(f"PASS: frame-matched thumbnail draft created: {output}")


if __name__ == "__main__":
    main()
