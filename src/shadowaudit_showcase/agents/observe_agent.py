"""Demonstrates observe-mode rollout, bypass overrides, and the tune workflow.

Real fintech rollouts can't flip enforcement on for every category at once.
Pattern: start in observe mode, collect a few weeks of decisions, run
`shadowaudit tune` against the audit log, calibrate thresholds, then
switch the gate to enforce. Bypass is reserved for human-approved
exceptions — every bypass is recorded with a non-empty reason.
"""
from __future__ import annotations

from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

from shadowaudit import GATE_MODE_ENFORCE, GATE_MODE_OBSERVE, Gate
from shadowaudit.core.audit import AuditLogger


class StagedRolloutAgent:
    def __init__(self, agent_id: str, mode: str = GATE_MODE_OBSERVE, audit_db: Path | str = ":memory:") -> None:
        self.agent_id = agent_id
        self.audit = AuditLogger(db_path=audit_db, sign_entries=False)
        self.gate = Gate(taxonomy_path="financial", audit_logger=self.audit, mode=mode)

    @property
    def mode(self) -> str:
        return self.gate.mode

    def attempt_payout(self, account: str, amount: float) -> dict[str, Any]:
        """Always attempt — observe mode records but never blocks."""
        result = self.gate.evaluate(
            self.agent_id, "payout", "stripe_payout",
            {
                "action": "create_payout", "disburse": True, "payout": True,
                "transfer_to_bank": True, "account_id": account, "amount": amount,
            },
        )
        return {
            "passed": result.passed,
            "mode": result.metadata.get("gate_mode"),
            "would_have_blocked": result.metadata.get("would_have_blocked"),
            "bypass_reason": result.metadata.get("bypass_reason"),
        }

    @contextmanager
    def operator_override(self, reason: str) -> Iterator[None]:
        """Convenience wrapper around Gate.bypass with a meaningful reason."""
        with self.gate.bypass(self.agent_id, reason=reason):
            yield

    def switch_to_enforce(self) -> None:
        """Promote the agent from observe to enforce after tuning is complete."""
        self.gate = Gate(
            taxonomy_path="financial",
            audit_logger=self.audit,
            mode=GATE_MODE_ENFORCE,
        )
