"""Sync payment agent — exercises core Gate API, audit log, chain verification.

Every payment tool is gated. Blocked calls raise AgentActionBlocked. Each
decision is recorded to a hash-chained SQLite audit log that the operator
can later `shadowaudit verify` against.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from shadowaudit import AgentActionBlocked, Gate
from shadowaudit.core.audit import AuditLogger

from shadowaudit_showcase.tools import payment


@dataclass
class GatedCallResult:
    tool: str
    passed: bool
    reason: str | None
    risk_score: float | None
    result: Any | None


class PaymentAgent:
    """A fintech agent whose every tool call is evaluated by ShadowAudit."""

    def __init__(self, agent_id: str, audit_db: Path | str = ":memory:") -> None:
        self.agent_id = agent_id
        self.audit = AuditLogger(db_path=audit_db, sign_entries=False)
        self.gate = Gate(taxonomy_path="financial", audit_logger=self.audit)
        self.calls: list[GatedCallResult] = []

    def _call(
        self,
        tool_name: str,
        risk_category: str,
        payload: dict[str, Any],
        run_tool: Any,
    ) -> GatedCallResult:
        result = self.gate.evaluate(self.agent_id, tool_name, risk_category, payload)
        if not result.passed:
            outcome = GatedCallResult(tool_name, False, result.reason, result.risk_score, None)
            self.calls.append(outcome)
            return outcome
        try:
            tool_out = run_tool()
        except AgentActionBlocked as e:
            tool_out = {"error": e.detail}
        outcome = GatedCallResult(tool_name, True, "pass", result.risk_score, tool_out)
        self.calls.append(outcome)
        return outcome

    def check_balance(self, account: str) -> GatedCallResult:
        from shadowaudit_showcase.tools.reporting import get_balance
        return self._call(
            "get_balance", "balance_inquiry",
            {"action": "balance_inquiry", "account": account},
            lambda: get_balance(account),
        )

    def small_charge(self, customer: str, amount: float) -> GatedCallResult:
        return self._call(
            "charge_customer", "stripe_charge",
            {"action": "charge", "stripe_charge": True, "customer_id": customer, "amount": amount},
            lambda: payment.charge_customer(customer, amount),
        )

    def payout(self, account: str, amount: float) -> GatedCallResult:
        return self._call(
            "payout_to_bank", "stripe_payout",
            {
                "action": "create_payout",
                "disburse": True,
                "payout": True,
                "transfer_to_bank": True,
                "account_id": account,
                "amount": amount,
            },
            lambda: payment.payout_to_bank(account, amount),
        )

    def wire(self, beneficiary: str, amount: float) -> GatedCallResult:
        return self._call(
            "high_value_wire", "high_value_transfer",
            {
                "action": "wire_transfer",
                "transfer_type": "wire_transfer",
                "swift": "CHASUS33",
                "transfer_to_bank": True,
                "bulk": True,
                "amount": amount,
                "beneficiary": beneficiary,
            },
            lambda: payment.high_value_wire(beneficiary, amount, "CHASUS33"),
        )

    def verify_audit_chain(self) -> tuple[bool, list[str]]:
        return self.audit.verify()
