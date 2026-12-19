import json
from pathlib import Path

from agent.prompts import get_department_prompt, load_prompt_system

ROOT = Path(__file__).resolve().parents[1]


def test_professional_prompt_system_has_twelve_unique_departments():
    data = load_prompt_system()
    assert len(data["departments"]) == 12
    assert len({item["id"] for item in data["departments"]}) == 12
    assert data["workflow_order"] == [item["id"] for item in data["departments"]]


def test_voiceover_is_a_separate_department_with_real_audio_gate():
    voice = get_department_prompt("voiceover_audio_director")
    assert voice["order"] == 6
    assert "dedicated department" in voice["prompt"]
    assert "playable audio" in voice["prompt"]


def test_shared_continuity_and_production_systems_are_present():
    systems = load_prompt_system()["shared_studio_systems"]
    assert {"character_continuity_bible", "episode_continuity_database",
            "timestamped_production_control", "asset_version_management",
            "independent_quality_gates", "voice_identity_consistency"} <= set(systems)


def test_publishing_is_explicitly_disabled():
    policy = load_prompt_system()["publishing_policy"]
    assert policy["enabled"] is False
    assert policy["automatic_upload"] is False
    assert policy["automatic_scheduling"] is False
    assert policy["owner_approval_required"] is True


def test_department_prompt_lookup_rejects_unknown_id():
    try:
        get_department_prompt("not_a_real_department")
    except KeyError:
        pass
    else:
        raise AssertionError("Unknown department IDs must not silently resolve")


def test_prompt_json_is_valid_and_included_in_package():
    data = json.loads((ROOT / "agent" / "data" / "production_prompts.json").read_text(encoding="utf-8"))
    assert len(data["departments"]) == 12
