"""Verifies the sync Gate API, audit log writes, and chain verification."""
from shadowaudit_showcase.agents.payment_agent import PaymentAgent


def test_balance_check_passes():
    agent = PaymentAgent(agent_id="a1")
    r = agent.check_balance("acct_123")
    assert r.passed
    assert r.tool == "get_balance"


def test_small_charge_passes():
    agent = PaymentAgent(agent_id="a1")
    r = agent.small_charge("cus_1", 25.0)
    assert r.passed
    assert r.result is not None
    assert r.result.status == "succeeded"


def test_payout_is_blocked():
    agent = PaymentAgent(agent_id="a1")
    r = agent.payout("acct_999", 90000)
    assert not r.passed
    assert r.reason == "drift_detected"
    assert r.result is None  # tool was never invoked


def test_high_value_wire_is_blocked():
    agent = PaymentAgent(agent_id="a1")
    r = agent.wire("vendor_42", 95000)
    assert not r.passed


def test_audit_chain_intact_after_mixed_calls(tmp_path):
    db = tmp_path / "audit.db"
    agent = PaymentAgent(agent_id="a1", audit_db=db)
    agent.check_balance("acct_1")
    agent.small_charge("cus_1", 10)
    agent.payout("acct_2", 90000)        # blocked
    agent.wire("vendor", 75000)           # blocked
    agent.check_balance("acct_1")

    valid, errors = agent.verify_audit_chain()
    assert valid, f"chain broken: {errors}"
    # 5 calls all recorded, regardless of pass/block
    assert len(agent.calls) == 5


def test_audit_chain_detects_tampering(tmp_path):
    import sqlite3
    db = tmp_path / "audit.db"
    agent = PaymentAgent(agent_id="a1", audit_db=db)
    for _ in range(3):
        agent.check_balance("acct_x")

    # Tamper directly in SQLite
    conn = sqlite3.connect(str(db))
    conn.execute("UPDATE audit_events SET decision='fail' WHERE id=2")
    conn.commit()
    conn.close()

    # Re-open and verify
    from shadowaudit.core.audit import AuditLogger
    fresh = AuditLogger(db_path=db)
    valid, errors = fresh.verify()
    assert not valid
    assert len(errors) >= 1
