"""End-to-end demo CLI — runs each agent against realistic scenarios.

Usage:
    showcase             # run every scenario in sequence
    showcase sync        # sync payment agent only
    showcase async       # async payment agent only
    showcase flow        # multi-agent FlowTracer scenario
    showcase observe     # observe mode + bypass workflow
    showcase langchain   # LangChain adapter
    showcase langgraph   # LangGraph adapter
"""
from __future__ import annotations

import asyncio
import sys

from shadowaudit import TrustLevel

from shadowaudit_showcase.agents.async_payment_agent import AsyncPaymentAgent
from shadowaudit_showcase.agents.langchain_demo import build_guarded_payout_tool
from shadowaudit_showcase.agents.langgraph_demo import build_node, make_state
from shadowaudit_showcase.agents.multi_agent_flow import MultiAgentPipeline
from shadowaudit_showcase.agents.observe_agent import StagedRolloutAgent
from shadowaudit_showcase.agents.payment_agent import PaymentAgent


def _header(title: str) -> None:
    print(f"\n=== {title} ===")


def run_sync() -> None:
    _header("Sync PaymentAgent")
    agent = PaymentAgent("demo-sync")
    for fn, args in [
        (agent.check_balance, ("acct_1",)),
        (agent.small_charge, ("cus_1", 25.0)),
        (agent.payout, ("acct_999", 95000)),
        (agent.wire, ("vendor_42", 80000)),
    ]:
        r = fn(*args)
        marker = "PASS " if r.passed else "BLOCK"
        print(f"  [{marker}] {r.tool:<22} score={r.risk_score:.2f}  reason={r.reason}")
    valid, _ = agent.verify_audit_chain()
    print(f"  audit chain valid: {valid}")


def run_async() -> None:
    _header("Async batch_charge")
    agent = AsyncPaymentAgent("demo-async")
    out = asyncio.run(agent.batch_charge([(f"cus_{i}", 10.0) for i in range(4)]))
    print(f"  {len(out)} concurrent charges all completed; status={out[0]['status']}")


def run_flow() -> None:
    _header("Multi-agent FlowTracer")
    p = MultiAgentPipeline()
    risky = {"action": "create_payout", "disburse": True, "payout": True,
             "transfer_to_bank": True, "amount": 5000}
    for trust in (TrustLevel.SYSTEM, TrustLevel.EXTERNAL, TrustLevel.UNTRUSTED):
        p = MultiAgentPipeline()
        out = p.process({"src": trust.name}, trust, risky)
        marker = "PASS " if out.gate_passed else "BLOCK"
        print(f"  source={trust.name:<10} effective={out.effective_trust.name:<10} "
              f"[{marker}] reason={out.gate_reason}")


def run_observe() -> None:
    _header("Observe → tune → enforce")
    agent = StagedRolloutAgent("demo-observe")
    obs = agent.attempt_payout("acct_x", 95000)
    print(f"  observe:        passed={obs['passed']}  would_have_blocked={obs['would_have_blocked']}")
    with agent.operator_override(reason="oncall override #1234"):
        ovr = agent.attempt_payout("acct_x", 95000)
    print(f"  bypass:         passed={ovr['passed']}  reason={ovr['bypass_reason']}")
    agent.switch_to_enforce()
    enf = agent.attempt_payout("acct_x", 95000)
    print(f"  enforce:        passed={enf['passed']}  (should be False)")


def run_langchain() -> None:
    _header("LangChain ShadowAuditTool")
    tool = build_guarded_payout_tool()
    safe = tool.run({"account_id": "acct_x", "amount": 10})
    print(f"  safe run:  status={safe.status}")
    try:
        tool.run({"action": "create_payout", "disburse": True, "payout": True,
                  "transfer_to_bank": True, "amount": 95000})
    except Exception as e:
        print(f"  risky run: BLOCKED ({type(e).__name__})")


def run_langgraph() -> None:
    _header("LangGraph ShadowAuditToolNode")
    node = build_node()
    safe_state = make_state("charge_customer", {"customer_id": "cus_1", "amount": 20})
    out = node(safe_state)
    print(f"  safe state:   {out['tool_results'][0]['tool_name']} executed")
    risky_state = make_state("payout_to_bank", {
        "action": "create_payout", "disburse": True, "payout": True,
        "transfer_to_bank": True, "amount": 95000,
    })
    try:
        node(risky_state)
    except Exception as e:
        print(f"  risky state:  BLOCKED ({type(e).__name__})")


SCENARIOS = {
    "sync": run_sync,
    "async": run_async,
    "flow": run_flow,
    "observe": run_observe,
    "langchain": run_langchain,
    "langgraph": run_langgraph,
}


def main(argv: list[str] | None = None) -> int:
    args = (argv if argv is not None else sys.argv[1:]) or list(SCENARIOS.keys())
    for name in args:
        fn = SCENARIOS.get(name)
        if fn is None:
            print(f"Unknown scenario: {name}. Valid: {', '.join(SCENARIOS)}", file=sys.stderr)
            return 2
        fn()
    print("\nAll scenarios completed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
