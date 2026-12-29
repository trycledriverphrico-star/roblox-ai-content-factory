from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CONTRACT = ROOT / "docs" / "WORKSTATION_EPISODE_IDENTITY_RULES.md"


def test_workstation_contract_locks_channel_identity_but_requires_new_episode_designs():
    text = CONTRACT.read_text(encoding="utf-8")
    required = (
        "ROBLOX CHALLENGE PH",
        "PLAY • JUMP • WIN",
        "Gaming • Challenges • Fun",
        "navy, purple, cyan, and white",
        "genuinely original hero",
        "genuinely new platform/course and environment",
        "actual rendered MP4",
        "fail closed",
        "DRAFT_ONLY / NOT_PUBLISHED",
        "separate explicit creator approval",
    )
    for marker in required:
        assert marker in text, f"Workstation identity contract missing: {marker}"


def test_workstation_contract_rejects_reused_hero_or_world():
    text = CONTRACT.read_text(encoding="utf-8").lower()
    assert "reused hero identity" in text
    assert "course geometry" in text
    assert "environment composition" in text
    assert "rejected — not for creator review — not released" in text
