import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_config_is_truthful_and_requires_evidence():
    c = json.loads((ROOT / "agent_config.json").read_text(encoding="utf-8"))
    assert c["production"]["require_hashes"] is True
    assert c["publishing"]["requires_owner_approval"] is True
    assert c["publishing"]["enabled"] is False
    assert c["provider"]["adapter_status"] == "not_implemented"
    assert c["provider"]["fallback"] == "disabled"


def test_agent_contract_and_renderer_exist():
    assert (ROOT / "AGENT.md").is_file()
    assert (ROOT / "agent" / "renderer.py").is_file()
