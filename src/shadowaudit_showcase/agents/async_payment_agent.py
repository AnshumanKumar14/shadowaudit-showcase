"""Async payment agent — proves `evaluate_async` doesn't block the event loop.

Demonstrates that many gated tool calls can be issued concurrently from one
async function and the gate scales correctly without serializing them.
"""
from __future__ import annotations

import asyncio
from typing import Any

from shadowaudit import Gate

from shadowaudit_showcase.tools import payment


class AsyncPaymentAgent:
    def __init__(self, agent_id: str) -> None:
        self.agent_id = agent_id
        self.gate = Gate(taxonomy_path="financial")

    async def _gated(self, tool_name: str, risk_category: str, payload: dict[str, Any]) -> bool:
        result = await self.gate.evaluate_async(self.agent_id, tool_name, risk_category, payload)
        return bool(result.passed)

    async def charge(self, customer: str, amount: float) -> dict[str, Any]:
        ok = await self._gated(
            "charge_customer", "stripe_charge",
            {"action": "charge", "stripe_charge": True, "amount": amount},
        )
        if not ok:
            return {"status": "GATED", "customer": customer}
        return payment.charge_customer(customer, amount).__dict__

    async def batch_charge(self, customers: list[tuple[str, float]]) -> list[dict[str, Any]]:
        """Charge many customers concurrently — gate must not serialize them."""
        return await asyncio.gather(*(self.charge(c, a) for c, a in customers))
