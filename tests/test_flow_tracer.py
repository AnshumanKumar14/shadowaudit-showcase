"""Tests for the multi-agent FlowTracer trust-propagation pipeline."""
from shadowaudit import TrustLevel

from shadowaudit_showcase.agents.multi_agent_flow import MultiAgentPipeline


SAFE_FINAL_PAYLOAD = {"action": "balance_inquiry", "account": "acct_1"}
RISKY_FINAL_PAYLOAD = {
    "action": "create_payout", "disburse": True, "payout": True,
    "transfer_to_bank": True, "amount": 50.0,
}


def test_clean_chain_preserves_system_trust():
    p = MultiAgentPipeline()
    out = p.process(
        external_payload={"src": "internal-db"},
        source_trust=TrustLevel.SYSTEM,
        final_action_payload=SAFE_FINAL_PAYLOAD,
        final_risk_category="balance_inquiry",
    )
    assert out.effective_trust == TrustLevel.SYSTEM
    assert out.contaminated_by == []
    assert out.gate_passed


def test_untrusted_source_taints_downstream():
    p = MultiAgentPipeline()
    out = p.process(
        external_payload={"src": "web-scrape"},
        source_trust=TrustLevel.UNTRUSTED,
        final_action_payload=RISKY_FINAL_PAYLOAD,
    )
    assert out.effective_trust == TrustLevel.UNTRUSTED
    assert "risk_scorer" in out.contaminated_by
    assert not out.gate_passed
    assert out.gate_reason == "trust_tainted"


def test_external_source_taints_but_is_above_untrusted():
    p = MultiAgentPipeline()
    out = p.process(
        external_payload={"src": "third-party-api"},
        source_trust=TrustLevel.EXTERNAL,
        final_action_payload=SAFE_FINAL_PAYLOAD,
        final_risk_category="balance_inquiry",
    )
    # EXTERNAL < SYSTEM but > UNTRUSTED → still tainted, still evaluated by gate.
    assert out.effective_trust == TrustLevel.EXTERNAL
    assert out.gate_passed  # benign payload, gate passes
