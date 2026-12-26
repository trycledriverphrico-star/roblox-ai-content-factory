"""Validated output models for generated content."""
from dataclasses import asdict, dataclass
from typing import Any


PLATFORMS = ("youtube_shorts", "tiktok", "facebook_reels")


@dataclass(frozen=True)
class ScriptBeat:
    timestamp: str
    narration: str
    visual: str


@dataclass(frozen=True)
class PlatformCaption:
    caption: str
    hashtags: list[str]
    call_to_action: str


@dataclass(frozen=True)
class ContentPack:
    topic: str
    title: str
    hook: str
    duration_seconds: int
    script: list[ScriptBeat]
    captions: dict[str, PlatformCaption]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def content_pack_from_dict(data: dict[str, Any], topic: str, duration: int) -> ContentPack:
    """Validate and normalize model output; fail closed on malformed responses."""
    required = {"title", "hook", "script", "captions"}
    missing = required.difference(data)
    if missing:
        raise ValueError(f"Gemini response is missing fields: {', '.join(sorted(missing))}")
    if not isinstance(data["title"], str) or not data["title"].strip():
        raise ValueError("Generated title must be a non-empty string.")
    if not isinstance(data["hook"], str) or not data["hook"].strip():
        raise ValueError("Generated hook must be a non-empty string.")
    if not isinstance(data["script"], list) or not data["script"]:
        raise ValueError("Generated script must be a non-empty list.")

    beats: list[ScriptBeat] = []
    for index, beat in enumerate(data["script"]):
        if not isinstance(beat, dict) or not all(
            isinstance(beat.get(key), str) and beat[key].strip()
            for key in ("timestamp", "narration", "visual")
        ):
            raise ValueError(f"Script beat {index + 1} must include timestamp, narration, and visual text.")
        beats.append(ScriptBeat(**{key: beat[key].strip() for key in ("timestamp", "narration", "visual")}))

    raw_captions = data["captions"]
    if not isinstance(raw_captions, dict):
        raise ValueError("Captions must be an object.")
    captions: dict[str, PlatformCaption] = {}
    for platform in PLATFORMS:
        item = raw_captions.get(platform)
        if not isinstance(item, dict):
            raise ValueError(f"Missing caption for {platform}.")
        caption = item.get("caption")
        hashtags = item.get("hashtags")
        cta = item.get("call_to_action")
        if not isinstance(caption, str) or not caption.strip():
            raise ValueError(f"{platform} caption must be non-empty.")
        if not isinstance(hashtags, list) or not all(isinstance(tag, str) for tag in hashtags):
            raise ValueError(f"{platform} hashtags must be a list of strings.")
        if not isinstance(cta, str) or not cta.strip():
            raise ValueError(f"{platform} call_to_action must be non-empty.")
        captions[platform] = PlatformCaption(caption.strip(), hashtags, cta.strip())

    return ContentPack(topic, data["title"].strip(), data["hook"].strip(), duration, beats, captions)
