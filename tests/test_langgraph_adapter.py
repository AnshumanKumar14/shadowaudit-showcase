"""ShadowAuditToolNode (LangGraph adapter) — sync __call__ + async ainvoke."""
import pytest

from shadowaudit import AgentActionBlocked

from shadowaudit_showcase.agents.langgraph_demo import build_node, make_state


def test_safe_charge_through_node():
    node = build_node()
    state = make_state("charge_customer", {"customer_id": "cus_1", "amount": 25})
    out = node(state)
    assert out["tool_results"][0]["tool_name"] == "charge_customer"


def test_risky_payout_is_blocked():
    node = build_node()
    state = make_state("payout_to_bank", {
        "action": "create_payout", "disburse": True, "payout": True,
        "transfer_to_bank": True, "account_id": "acct_x", "amount": 95000,
    })
    with pytest.raises(AgentActionBlocked):
        node(state)


async def test_async_ainvoke_path():
    node = build_node()
    state = make_state("charge_customer", {"customer_id": "cus_1", "amount": 25})
    out = await node.ainvoke(state)
    assert out["tool_results"][0]["tool_name"] == "charge_customer"


async def test_unknown_tool_blocked():
    node = build_node()
    state = make_state("delete_account", {})
    with pytest.raises(AgentActionBlocked):
        node(state)
