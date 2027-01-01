from pathlib import Path


def test_renderer_uses_story_motion_state_without_beat_index_override():
    source = (Path(__file__).resolve().parents[1] / "godot" / "hero_factory_prototype" / "hero_factory.gd").read_text(encoding="utf-8")
    assert 'var cue_state := str(scene.get("motion_state", "inspect"))' in source
    assert 'if beat_index == 1:' not in source
    assert 'elif beat_index == 2:' not in source
    assert 'elif beat_index == 3:' not in source
    assert 'elif beat_index == 4:' not in source


def test_renderer_dispatches_dodge_motion_state():
    source = (Path(__file__).resolve().parents[1] / "godot" / "hero_factory_prototype" / "hero_factory.gd").read_text(encoding="utf-8")
    assert '"dodge": _pose_dodge(phase)' in source
    assert "func _pose_dodge(phase: float) -> void:" in source
