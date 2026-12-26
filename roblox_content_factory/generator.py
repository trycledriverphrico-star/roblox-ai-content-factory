"""Gemini REST API generation using only the Python standard library."""
import json
import os
import re
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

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
    """Call Gemini's HTTPS REST endpoint without a native SDK dependency."""

    def __init__(self, api_key: str | None = None, model: str | None = None, client: Any = None):
        self.api_key = api_key if api_key is not None else os.getenv("GEMINI_API_KEY")
        if client is None and not self.api_key:
            raise ConfigurationError("GEMINI_API_KEY is not set. Add it to your local .env file.")
        self.model = model or os.getenv("GEMINI_MODEL", "gemini-3.8-flash")
        # client is retained as a test seam for callers using a compatible mock.
        self.client = client

    def _request_text(self, prompt: str) -> str:
        if self.client is not None:
            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt,
                config={"response_mime_type": "application/json"},
            )
            return getattr(response, "text", None) or ""

        endpoint = (
            "https://generativelanguage.googleapis.com/v1beta/models/"
            f"{self.model}:generateContent"
        )
        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"responseMimeType": "application/json"},
        }
        request = Request(
            endpoint,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "x-goog-api-key": self.api_key or "",
            },
            method="POST",
        )
        with urlopen(request, timeout=60) as response:
            data = json.loads(response.read().decode("utf-8"))
        candidates = data.get("candidates") or []
        parts = (candidates[0].get("content") or {}).get("parts") or [] if candidates else []
        return parts[0].get("text", "") if parts else ""

    def generate(self, topic: str, audience: str = "Roblox players", tone: str = "energetic",
                 duration: int = 45) -> ContentPack:
        if not topic or not topic.strip():
            raise ValueError("Topic must not be empty.")
        if not 15 <= duration <= 180:
            raise ValueError("Duration must be between 15 and 180 seconds.")
        prompt = build_prompt(topic.strip(), audience.strip(), tone.strip(), duration)
        try:
            response_text = self._request_text(prompt)
            if not response_text:
                raise GenerationError("Gemini returned an empty response.")
            return content_pack_from_dict(_extract_json(response_text), topic.strip(), duration)
        except GenerationError:
            raise
        except HTTPError as exc:
            # Report only the HTTP status; never expose credentials or raw request data.
            try:
                error_data = json.loads(exc.read().decode("utf-8"))
                api_status = error_data.get("error", {}).get("status", "API_ERROR")
            except (ValueError, AttributeError):
                api_status = "API_ERROR"
            raise GenerationError(
                f"Gemini API returned HTTP {exc.code} ({api_status}). "
                "Check the API key, model access, and usage limits."
            ) from exc
        except (URLError, TimeoutError, OSError, ValueError, KeyError, IndexError, TypeError) as exc:
            # Never echo transport errors: request URLs can contain the API key.
            raise GenerationError(
                "Gemini request failed. Check internet access, model name, and API key configuration."
            ) from exc
        except Exception as exc:
            raise GenerationError(
                "Gemini request failed. Check internet access, model name, and API key configuration."
            ) from exc
