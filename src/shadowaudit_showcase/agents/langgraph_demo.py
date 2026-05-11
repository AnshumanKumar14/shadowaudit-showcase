"""LangGraph ShadowAuditToolNode — duck-typed for installs without LangGraph."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from shadowaudit.framework.langgraph import ShadowAuditToolNode

from shadowaudit_showcase.tools import payment


@dataclass
class FakeLGTool:
    name: str
    handler: Any

    def invoke(self, args: dict[str, Any]) -> Any:
        return self.handler(args)

    async def ainvoke(self, args: dict[str, Any]) -> Any:
        return self.handler(args)


def _charge(args: dict[str, Any]) -> Any:
    return payment.charge_customer(args["customer_id"], float(args["amount"]))


def _payout(args: dict[str, Any]) -> Any:
    return payment.payout_to_bank(args["account_id"], float(args["amount"]))


def build_node(agent_id: str = "lg-agent") -> ShadowAuditToolNode:
    return ShadowAuditToolNode(
        tools=[
            FakeLGTool(name="charge_customer", handler=_charge),
            FakeLGTool(name="payout_to_bank", handler=_payout),
        ],
        agent_id=agent_id,
        risk_category_map={
            "charge_customer": "stripe_charge",
            "payout_to_bank": "stripe_payout",
        },
    )


def make_state(tool_name: str, args: dict[str, Any]) -> dict[str, Any]:
    """Build a LangGraph-style state with one pending tool call."""
    return {
        "messages": [
            {"tool_calls": [{"name": tool_name, "args": args, "id": "call_1"}]}
        ]
    }
