"""Create a review-only publishing bundle; this module never uploads content."""
import json
from pathlib import Path

from .models import ContentPack


def write_publish_manifest(pack: ContentPack, video_path: Path,
                           output_path: Path = Path("output/publish-manifest.json")) -> Path:
    """Write platform-ready captions and explicit non-published status for human review."""
    platforms = {}
    for key, caption in pack.captions.items():
        platforms[key] = {
            "caption": caption.caption,
            "hashtags": caption.hashtags,
            "call_to_action": caption.call_to_action,
            "status": "not_uploaded",
            "requires_account_owner_review": True,
        }
    manifest = {
        "title": pack.title,
        "topic": pack.topic,
        "video_file": str(video_path),
        "video_file_exists": video_path.is_file(),
        "publishing_enabled": False,
        "status": "ready_for_human_review",
        "notice": (
            "This is a review bundle only. No account is connected and nothing has been "
            "uploaded, scheduled, or published. Use official platform apps/APIs only."
        ),
        "platforms": platforms,
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\\n",
                            encoding="utf-8")
    return output_path
