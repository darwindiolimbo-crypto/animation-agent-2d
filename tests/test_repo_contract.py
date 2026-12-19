import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]

def test_config_requires_evidence_and_owner_approval():
    c = json.loads((ROOT / "agent_config.json").read_text())
    assert c["production"]["require_hashes"] is True
    assert c["publishing"]["requires_owner_approval"] is True
    assert c["provider"]["fallback"] == "disabled"

def test_agent_contract_exists():
    assert (ROOT / "AGENT.md").is_file()
