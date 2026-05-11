"""ShadowAuditTool (LangChain adapter) — sync + async paths."""
import pytest

from shadowaudit import AgentActionBlocked

from shadowaudit_showcase.agents.langchain_demo import build_guarded_payout_tool


def test_safe_input_runs_tool():
    tool = build_guarded_payout_tool()
    out = tool.run({"account_id": "acct_x", "amount": 10})
    assert out.status == "initiated"


def test_risky_input_is_blocked():
    tool = build_guarded_payout_tool()
    with pytest.raises(AgentActionBlocked):
        tool.run({
            "action": "create_payout", "disburse": True, "payout": True,
            "transfer_to_bank": True, "account_id": "acct_x", "amount": 95000,
        })


async def test_async_arun_path():
    tool = build_guarded_payout_tool()
    out = await tool.arun({"account_id": "acct_x", "amount": 5})
    assert out.status == "initiated"


async def test_async_arun_blocks_risky():
    tool = build_guarded_payout_tool()
    with pytest.raises(AgentActionBlocked):
        await tool.arun({
            "action": "create_payout", "disburse": True, "payout": True,
            "transfer_to_bank": True, "amount": 95000,
        })
