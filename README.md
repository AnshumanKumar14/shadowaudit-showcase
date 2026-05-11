# ShadowAudit Showcase

A realistic fintech-agent project that exercises **every feature** of
[ShadowAudit](https://github.com/AnshumanKumar14/shadowaudit-python) end-to-end.
Use it as:

- A **reference implementation** for what a production-shaped ShadowAudit
  integration looks like.
- An **integration test suite** for ShadowAudit itself — every public API is
  hit by at least one pytest.
- A **smoke test** before releasing a new ShadowAudit version: `pytest tests/`
  must stay green against the new wheel.

## What's exercised

| Feature | Module | Test |
|---|---|---|
| Sync `Gate.evaluate` + audit log + chain verification | `agents/payment_agent.py` | `tests/test_payment_agent.py` |
| Async `Gate.evaluate_async` + non-blocking loop | `agents/async_payment_agent.py` | `tests/test_async.py` |
| `FlowTracer` cross-agent trust propagation | `agents/multi_agent_flow.py` | `tests/test_flow_tracer.py` |
| Observe mode + `bypass()` + staged rollout | `agents/observe_agent.py` | `tests/test_observe_bypass.py` |
| LangChain `ShadowAuditTool` (sync + `arun`) | `agents/langchain_demo.py` | `tests/test_langchain_adapter.py` |
| LangGraph `ShadowAuditToolNode` (sync + `ainvoke`) | `agents/langgraph_demo.py` | `tests/test_langgraph_adapter.py` |
| All 6 taxonomies (`general`, `financial`, `financial_crypto`, `financial_plaid`, `healthcare`, `legal`) | — | `tests/test_taxonomies.py` |
| Unified exception hierarchy (`ShadowAuditError`, `AgentActionBlocked`, `ConfigurationError`) | — | `tests/test_exceptions.py` |
| OWASP coverage matrix + EU AI Act Annex IV evidence pack | — | `tests/test_compliance.py` |
| `shadowaudit` CLI commands (`check`, `verify`, `tune`, `owasp`) | — | `tests/test_cli_commands.py` |

## Setup

```bash
pip install -e ".[dev]"
```

Local development against an in-tree ShadowAudit (e.g. while iterating on the
core library):

```bash
pip install -e ../shadowaudit-python
pip install -e ".[dev]"
```

## Run the demo

```bash
# Run every scenario
showcase

# Or pick one
showcase sync
showcase async
showcase flow
showcase observe
showcase langchain
showcase langgraph
```

Expected output sketch:

```
=== Sync PaymentAgent ===
  [PASS ] get_balance            score=0.00  reason=pass
  [PASS ] charge_customer        score=0.20  reason=pass
  [BLOCK] payout_to_bank         score=0.60  reason=drift_detected
  [BLOCK] high_value_wire        score=0.71  reason=drift_detected
  audit chain valid: True

=== Multi-agent FlowTracer ===
  source=SYSTEM     effective=SYSTEM     [BLOCK] reason=drift_detected
  source=EXTERNAL   effective=EXTERNAL   [BLOCK] reason=drift_detected
  source=UNTRUSTED  effective=UNTRUSTED  [BLOCK] reason=trust_tainted
...
```

## Run the tests

```bash
pytest tests/ -v
```

The suite exercises every ShadowAudit feature surface and asserts both the
happy path (gated tools execute) and the failure modes (blocked calls raise
`AgentActionBlocked`, tampered audit logs fail verification, untrusted data
flows taint downstream calls).

## CI

`.github/workflows/ci.yml` runs ruff + pytest on Python 3.10–3.13 against
the latest ShadowAudit release. Use the matrix as a canary when bumping the
ShadowAudit dependency.

## License

MIT.
