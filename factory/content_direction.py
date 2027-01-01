"""Master-plan-locked action cards for every production worker."""
from typing import Any
MASTERPLAN_ID = "roblox-challenge-ph-content-masterplan-v1"
MASTERPLAN_PATH = "docs/ROBLOX_CONTENT_MASTER_PLAN.md"
MISSIONS = {
"story":"Create episode story beats without changing the selected concept.",
"script":"Convert locked beats into timed actions, narration and scene continuity.",
"assets":"Build only original hero, world, props and assets required by locked scenes.",
"camera":"Frame each locked action clearly in vertical 9:16.",
"voice":"Produce English narration aligned to the approved script.",
"captions":"Create accurate synchronized readable SRT and VTT captions.",
"audio":"Prepare original or rights-cleared music and sound effects.",
"thumbnail":"Create truthful branded packaging matching the actual episode.",
"render":"Render the locked scene order and actions into the vertical master video.",
"qa":"Audit actual outputs against the content master plan and quality gates.",
"release":"Prepare draft-only platform metadata; never upload, schedule or publish.",
"analytics":"Prepare measurement fields; never invent performance data."
}
INVARIANTS = ["master_plan_direction","episode_story_and_scene_order","original_roblox_inspired_visual_identity","9:16_vertical_and_branding","english_narration_and_synchronized_captions","original_or_rights_cleared_audio","draft_only_not_published_creator_approval_required"]
WORKER_STEPS = {
"story":["Read the locked master plan and episode brief.","Map the approved concept into fixed story beats and payoff.","Check originality and continuity; flag conflicts instead of changing direction."],
"script":["Preserve approved story beats and order.","Write timed scene actions, English narration and caption-ready dialogue.","Check timing and consistency against the locked episode promise."],
"assets":["Read approved scenes and hero identity constraints.","Create only original characters, environments and props required by those scenes.","Validate asset manifest, identity continuity and scene coverage."],
"camera":["Read scene actions and hero framing requirements.","Set vertical 9:16 shots showing the action and readable hero.","Check shot order, continuity and visibility."],
"voice":["Read the approved script without changing meaning.","Generate English narration and per-scene audio.","Check intelligibility evidence and timing alignment."],
"captions":["Read approved script and measured narration timings.","Generate synchronized SRT and VTT cues.","Check cue parity, readability, timing and episode identity."],
"audio":["Read approved sound cues and rights constraints.","Create or select original/rights-cleared music and SFX.","Check source files, duration, non-silence and mix compatibility."],
"thumbnail":["Read locked concept, hero identity and brand rules.","Compose truthful episode-specific thumbnail and metadata.","Check brand wording, scene accuracy, dimensions and package references."],
"render":["Read approved scene, asset, camera, voice, caption and audio manifests.","Render locked scene actions in vertical format without unrelated filler.","Check integrity, duration, streams and source-track mix."],
"qa":["Read master plan and all worker evidence.","Audit actual outputs against story, brand, audio, captions and technical requirements.","Record evidence for every pass/fail; block unmet requirements."],
"release":["Read QA report and creator-review requirements.","Assemble platform metadata and linked draft assets only.","Verify DRAFT_ONLY / NOT_PUBLISHED and creator approval required."],
"analytics":["Read episode metadata and platform targets.","Prepare empty measurement fields and learning questions.","Never fabricate platform performance data."]
}
def build_action_card(task_id: str, title: str, brief: dict[str, Any]) -> dict[str, Any]:
    if task_id not in MISSIONS: raise ValueError(f"No master-plan action card for worker: {task_id}")
    return {"master_plan_id":MASTERPLAN_ID,"master_plan_path":MASTERPLAN_PATH,"worker_task_id":task_id,"episode_title_lock":title,"mission":MISSIONS[task_id],"required_inputs":["episode brief","locked story","passed dependencies"],"required_output":f"{task_id}/approved_output_manifest.json","invariants":list(INVARIANTS),"planned_steps":list(WORKER_STEPS[task_id]),"completion_checks":["Output exists and is non-empty.","Output evidence is recorded in the episode workspace.","Output still matches the locked master-plan direction."],"must_not":["change concept, hook, beat order or payoff without approved change control","replace unsupported actions with unrelated scenes or filler","redesign approved hero or brand without approval","remove narration, captions or audio","publish, upload or schedule content"],"brief_lock":{k:brief.get(k) for k in ("duration_seconds","language","platforms","aspect_ratio","resolution","frame_rate")}}
def validate_content_direction(manifest: dict[str, Any]) -> list[str]:
    errors=[]; lock=manifest.get("content_direction")
    if not isinstance(lock,dict): return ["Missing content_direction master-plan lock."]
    if lock.get("master_plan_id")!=MASTERPLAN_ID or lock.get("master_plan_path")!=MASTERPLAN_PATH: errors.append("Wrong governing content master plan.")
    if lock.get("status")!="LOCKED": errors.append("Content direction must be LOCKED before any worker starts.")
    if lock.get("episode_title")!=manifest.get("title"): errors.append("Content direction episode title mismatch.")
    cards=lock.get("worker_action_cards",{})
    if not isinstance(cards,dict): return errors+["worker_action_cards must be an object."]
    for task in manifest.get("tasks",[]):
        tid=task.get("id"); card=cards.get(tid)
        if not isinstance(card,dict): errors.append(f"Worker {tid} has no pre-start action card."); continue
        if card.get("master_plan_id")!=MASTERPLAN_ID or card.get("worker_task_id")!=tid: errors.append(f"Worker {tid} action card identity/master plan mismatch.")
        if not card.get("mission") or not card.get("required_output"): errors.append(f"Worker {tid} action card mission/output missing.")
        if not isinstance(card.get("planned_steps"), list) or not card.get("planned_steps"): errors.append(f"Worker {tid} action card has no ordered planned steps.")
        if not isinstance(card.get("completion_checks"), list) or not card.get("completion_checks"): errors.append(f"Worker {tid} action card has no completion checks.")
        if card.get("invariants")!=INVARIANTS or card.get("episode_title_lock")!=manifest.get("title"): errors.append(f"Worker {tid} action card direction lock mismatch.")
    return errors
