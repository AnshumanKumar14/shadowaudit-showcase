"""LangChain ShadowAuditTool wrapper — works without a real LangChain install.

We define a minimal duck-typed Tool (anything with `name`, `description`,
`run()` works with ShadowAuditTool). This keeps the showcase runnable
even when langchain isn't installed, while still exercising the adapter
end-to-end.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from shadowaudit.framework.langchain import ShadowAuditTool

from shadowaudit_showcase.tools import payment


@dataclass
class FakeTool:
    name: str
    description: str
    handler: Any

    def run(self, tool_input: str | dict[str, Any]) -> Any:
        return self.handler(tool_input)

    async def arun(self, tool_input: str | dict[str, Any]) -> Any:
        return self.handler(tool_input)


def _run_payout(tool_input: dict[str, Any]) -> Any:
    return payment.payout_to_bank(
        tool_input.get("account_id", "acct_x"),
        float(tool_input.get("amount", 0)),
    )


def build_guarded_payout_tool(agent_id: str = "lc-agent") -> ShadowAuditTool:
    return ShadowAuditTool(
        tool=FakeTool(name="payout_to_bank", description="Send a payout", handler=_run_payout),
        agent_id=agent_id,
        risk_category="stripe_payout",
    )
