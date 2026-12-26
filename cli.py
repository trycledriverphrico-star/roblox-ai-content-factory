"""Command-line interface."""
import argparse
import json
from pathlib import Path

from dotenv import load_dotenv

from .generator import ConfigurationError, GenerationError, GeminiContentGenerator


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Generate Roblox short-video scripts and platform captions.")
    parser.add_argument("--topic", required=True, help="Roblox video idea or topic.")
    parser.add_argument("--audience", default="Roblox players", help="Intended audience.")
    parser.add_argument("--tone", default="energetic", help="Desired voice and tone.")
    parser.add_argument("--duration", type=int, default=45, help="Target duration in seconds (15-180).")
    parser.add_argument("--model", help="Gemini model override.")
    parser.add_argument("--output", type=Path, default=Path("output/content-pack.json"),
                        help="Output JSON path (default: output/content-pack.json).")
    return parser


def main(argv: list[str] | None = None) -> int:
    load_dotenv()
    args = build_parser().parse_args(argv)
    try:
        generator = GeminiContentGenerator(model=args.model)
        pack = generator.generate(args.topic, args.audience, args.tone, args.duration)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(pack.to_dict(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Content pack saved to {args.output}")
        print("Draft only: no video was uploaded, scheduled, or published.")
        return 0
    except (ConfigurationError, GenerationError, ValueError, OSError) as exc:
        print(f"Error: {exc}")
        return 1
