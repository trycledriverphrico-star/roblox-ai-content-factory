"""Command-line interface."""
import argparse
import json
import shutil
from pathlib import Path

from dotenv import load_dotenv

from .generator import ConfigurationError, GenerationError, GeminiContentGenerator
from .models import content_pack_from_dict
from .video import VideoRenderError, render_content_pack
from .publishing import write_publish_manifest


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Generate Roblox short-video scripts and platform captions.")
    parser.add_argument("--topic", required=True, help="Roblox video idea or topic.")
    parser.add_argument("--audience", default="Roblox players", help="Intended audience.")
    parser.add_argument("--tone", default="energetic", help="Desired voice and tone.")
    parser.add_argument("--duration", type=int, default=45, help="Target duration in seconds (15-180).")
    parser.add_argument("--model", help="Gemini model override.")
    parser.add_argument("--demo", action="store_true",
                        help="Write a sample content pack without contacting Gemini or needing an API key.")
    parser.add_argument("--video", action="store_true", help="Render an MP4 using FFmpeg.")
    parser.add_argument("--prepare-publish", action="store_true", help="Create a review-only caption manifest after rendering; does not upload.")
    parser.add_argument("--final", action="store_true", help="One-command offline final render; auto-detects media/gameplay.mp4 and media/audio.mp3.")
    parser.add_argument("--footage", type=Path, help="Optional local gameplay video to use as the background.")
    parser.add_argument("--audio", type=Path, help="Optional local narration/music audio file.")
    parser.add_argument("--voice", action="store_true", help="Create offline spoken narration with eSpeak NG.")
    parser.add_argument("--video-output", type=Path, default=Path("output/roblox-short.mp4"),
                        help="MP4 destination (default: output/roblox-short.mp4).")
    parser.add_argument("--output", type=Path, default=Path("output/content-pack.json"),
                        help="Output JSON path (default: output/content-pack.json).")
    return parser


def build_demo_pack(topic: str, duration: int):
    """Create a clearly labeled sample pack for a no-API smoke test."""
    sample = {
        "title": "Can You Beat This Roblox Obby?",
        "hook": "This jump looks easy until you reach the final platform.",
        "script": [
            {"timestamp": "0:00-0:05", "narration": "This obby starts simple, but watch the last jump.",
             "visual": "Show the starting platform and a quick view of the final gap."},
            {"timestamp": "0:05-0:15", "narration": "Take your time, line up the jump, and keep moving.",
             "visual": "Show a careful approach across a few obstacle platforms."},
            {"timestamp": "0:15-0:30", "narration": "One more platform. Here comes the tricky part.",
             "visual": "Build suspense with a close view of the final platform."},
            {"timestamp": "0:30-0:45", "narration": "Made it! Would you try this obby?",
             "visual": "Show a successful landing, then end on the avatar at the finish."}
        ],
        "captions": {
            "youtube_shorts": {"caption": "Can you make the final obby jump?",
                               "hashtags": ["#Roblox", "#Shorts", "#Obby"],
                               "call_to_action": "Subscribe for more Roblox challenges."},
            "tiktok": {"caption": "That last jump needs perfect timing.",
                       "hashtags": ["#Roblox", "#RobloxObby", "#Gaming"],
                       "call_to_action": "Follow for more gameplay ideas."},
            "facebook_reels": {"caption": "A simple obby with one tricky finish.",
                               "hashtags": ["#RobloxGaming", "#ObbyChallenge"],
                               "call_to_action": "Share this with an obby fan."}
        }
    }
    return content_pack_from_dict(sample, topic.strip(), duration)


def main(argv: list[str] | None = None) -> int:
    load_dotenv()
    args = build_parser().parse_args(argv)
    try:
        if not args.topic.strip():
            raise ValueError("Topic must not be empty.")
        if not 15 <= args.duration <= 180:
            raise ValueError("Duration must be between 15 and 180 seconds.")
        if args.final:
            args.demo = True
            args.video = True
            args.prepare_publish = True
            if args.footage is None and Path("media/gameplay.mp4").is_file():
                args.footage = Path("media/gameplay.mp4")
            if args.audio is None and Path("media/audio.mp3").is_file():
                args.audio = Path("media/audio.mp3")
            if args.audio is None and args.footage is not None and (shutil.which("espeak-ng") or shutil.which("espeak")):
                args.voice = True
            if args.video_output == Path("output/roblox-short.mp4"):
                args.video_output = Path("output/final-roblox-short.mp4")
            print("FINAL MODE: offline content pack and MP4 render.")
        if args.prepare_publish and not args.video:
            raise ValueError("Use --video when preparing a publishing review bundle.")
        if (args.voice and args.audio):
            raise ValueError("Use either --voice or --audio, not both.")
        if (args.footage or args.audio or args.voice) and not args.video:
            raise ValueError("Use --video when supplying --footage, --audio, or --voice.")
        if args.demo:
            pack = build_demo_pack(args.topic, args.duration)
            print("DEMO MODE: sample content only; Gemini was not contacted.")
        else:
            generator = GeminiContentGenerator(model=args.model)
            pack = generator.generate(args.topic, args.audience, args.tone, args.duration)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(pack.to_dict(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Content pack saved to {args.output}")
        if args.final:
            captions_path = args.output.parent / "platform-captions.txt"
            caption_lines = []
            for platform, details in pack.captions.items():
                caption_lines.append(f"[{platform.upper()}]")
                caption_lines.append(details.caption)
                caption_lines.append(" ".join(details.hashtags))
                caption_lines.append(details.call_to_action)
                caption_lines.append("")
            captions_path.write_text("\n".join(caption_lines).rstrip() + "\n", encoding="utf-8")
            print(f"Platform captions saved to {captions_path}")
        if args.video:
            rendered = render_content_pack(
                pack, args.video_output, footage=args.footage, audio=args.audio, voice=args.voice
            )
            print(f"MP4 video saved to {rendered}")
            if args.voice:
                print("Rendered with offline computer-generated narration.")
            elif args.footage and args.audio:
                print("Rendered with your gameplay footage and audio.")
            elif args.footage:
                print("Rendered with your gameplay footage; no audio track was added.")
            elif args.audio:
                print("Rendered with an audio track over text cards; no gameplay footage was supplied.")
            else:
                print("Silent text-card video only; add your own gameplay footage and audio before publishing.")
            if args.final and args.footage is None:
                print("NOTICE: media/gameplay.mp4 was not found; this render uses a text-card background, not actual Roblox gameplay.")
            if args.final and args.audio is None and not args.voice:
                print("NOTICE: no audio file or supported offline voice engine found; this MP4 is silent.")
            if args.prepare_publish:
                manifest_path = write_publish_manifest(pack, rendered, args.output.parent / "publish-manifest.json")
                print(f"Publishing review bundle saved to {manifest_path}")
                print("NOT UPLOADED: review the video and captions, then publish only with authorized official platform tools.")
        else:
            print("Draft only: no video was uploaded, scheduled, or published.")
        return 0
    except (ConfigurationError, GenerationError, VideoRenderError, ValueError, OSError) as exc:
        print(f"Error: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
