"""Tests for observe-mode rollout and bypass overrides."""
import pytest

from shadowaudit import GATE_MODE_ENFORCE, GATE_MODE_OBSERVE, ConfigurationError

from shadowaudit_showcase.agents.observe_agent import StagedRolloutAgent


def test_observe_mode_never_blocks_but_records_intent():
    agent = StagedRolloutAgent("a1", mode=GATE_MODE_OBSERVE)
    out = agent.attempt_payout("acct_999", 95000)
    assert out["passed"] is True
    assert out["mode"] == GATE_MODE_OBSERVE
    assert out["would_have_blocked"] is True


def test_enforce_mode_blocks_risky_payout():
    agent = StagedRolloutAgent("a1", mode=GATE_MODE_ENFORCE)
    out = agent.attempt_payout("acct_999", 95000)
    assert out["passed"] is False


def test_bypass_overrides_block_with_reason():
    agent = StagedRolloutAgent("a1", mode=GATE_MODE_ENFORCE)
    with agent.operator_override(reason="approved by oncall #4521"):
        out = agent.attempt_payout("acct_999", 95000)
    assert out["passed"] is True
    assert "approved by oncall #4521" in out["bypass_reason"]


def test_bypass_does_not_persist_past_context():
    agent = StagedRolloutAgent("a1", mode=GATE_MODE_ENFORCE)
    with agent.operator_override(reason="one-time"):
        inside = agent.attempt_payout("acct_x", 95000)
    outside = agent.attempt_payout("acct_x", 95000)
    assert inside["passed"]
    assert not outside["passed"]


def test_empty_bypass_reason_rejected():
    agent = StagedRolloutAgent("a1")
    with pytest.raises(ConfigurationError):
        with agent.operator_override(reason=""):
            pass


def test_promotion_from_observe_to_enforce(tmp_path):
    db = tmp_path / "audit.db"
    agent = StagedRolloutAgent("a1", mode=GATE_MODE_OBSERVE, audit_db=db)
    assert agent.mode == GATE_MODE_OBSERVE
    agent.attempt_payout("acct_1", 95000)   # would-have-blocked recorded
    agent.switch_to_enforce()
    assert agent.mode == GATE_MODE_ENFORCE
    out = agent.attempt_payout("acct_2", 95000)
    assert out["passed"] is False
