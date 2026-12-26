"""Gemini-backed generation with no publishing functionality."""
import json
import os
import re
from typing import Any

from .models import ContentPack, content_pack_from_dict


class ConfigurationError(RuntimeError):
    """Raised when required local configuration is absent."""


class GenerationError(RuntimeError):
    """Raised when Gemini generation or response validation fails."""


def _extract_json(text: str) -> dict[str, Any]:
    """Parse a JSON object, tolerating a surrounding Markdown code fence."""
    cleaned = text.strip()
    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s*```$", "", cleaned)
    try:
        parsed = json.loads(cleaned)
    except json.JSONDecodeError as exc:
        raise GenerationError("Gemini returned invalid JSON. Try again or adjust the prompt.") from exc
    if not isinstance(parsed, dict):
        raise GenerationError("Gemini response must be a JSON object.")
    return parsed


def build_prompt(topic: str, audience: str, tone: str, duration: int) -> str:
    return f"""
Create an original Roblox-focused vertical short video content pack.
Topic: {topic}
Target audience: {audience}
Tone: {tone}
Target duration: {duration} seconds.

Return ONLY valid JSON with this exact structure:
{{
  "title": "short compelling video title",
  "hook": "first 1-3 seconds spoken hook",
  "script": [
    {{"timestamp": "0:00-0:03", "narration": "spoken words", "visual": "specific Roblox gameplay/editing direction"}}
  ],
  "captions": {{
    "youtube_shorts": {{"caption": "platform-tailored caption", "hashtags": ["#Roblox"], "call_to_action": "CTA"}},
    "tiktok": {{"caption": "platform-tailored caption", "hashtags": ["#Roblox"], "call_to_action": "CTA"}},
    "facebook_reels": {{"caption": "platform-tailored caption", "hashtags": ["#Roblox"], "call_to_action": "CTA"}}
  }}
}}
Requirements:
- Make the narration fit the target duration and use a strong opening, clear payoff, and natural ending.
- Include approximately 4-8 concise script beats with timestamps and concrete visual directions.
- Adapt captions and hashtag choices to each platform; do not simply duplicate them.
- Keep claims grounded in the supplied topic; do not invent game-specific facts.
- Keep content suitable for a broad Roblox audience. Avoid profanity, harassment, dangerous challenges, and requests for personal information.
- Do not include URLs, fabricated metrics, or claims that a video has been posted.
- Output JSON only.
""".strip()


class GeminiContentGenerator:
    def __init__(self, api_key: str | None = None, model: str | None = None, client: Any = None):
        key = api_key or os.getenv("GEMINI_API_KEY")
        if client is None and not key:
            raise ConfigurationError("GEMINI_API_KEY is not set. Add it to your local .env file.")
        self.model = model or os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
        if client is None:
            try:
                from google import genai
                client = genai.Client(api_key=key)
            except ImportError as exc:
                raise ConfigurationError("Missing dependency. Install requirements.txt first.") from exc
        self.client = client

    def generate(self, topic: str, audience: str = "Roblox players", tone: str = "energetic",
                 duration: int = 45) -> ContentPack:
        if not topic or not topic.strip():
            raise ValueError("Topic must not be empty.")
        if not 15 <= duration <= 180:
            raise ValueError("Duration must be between 15 and 180 seconds.")
        prompt = build_prompt(topic.strip(), audience.strip(), tone.strip(), duration)
        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt,
                config={"response_mime_type": "application/json"},
            )
            response_text = getattr(response, "text", None)
            if not response_text:
                raise GenerationError("Gemini returned an empty response.")
            return content_pack_from_dict(_extract_json(response_text), topic.strip(), duration)
        except GenerationError:
            raise
        except Exception as exc:
            # Do not echo SDK exception text: it can contain request metadata.
            raise GenerationError("Gemini request failed. Check connectivity, model name, and API key configuration.") from exc
