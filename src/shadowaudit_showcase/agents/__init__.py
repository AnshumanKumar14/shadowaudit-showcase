"""Agents that exercise ShadowAudit's features.

Each module focuses on one feature surface so tests can target it precisely:

- payment_agent:    sync Gate API + audit log + chain verification
- async_payment_agent: evaluate_async non-blocking event loop
- multi_agent_flow: FlowTracer cross-agent trust propagation
- observe_agent:    observe mode + bypass context manager + tune workflow
- langchain_demo:   ShadowAuditTool adapter (sync + async)
- langgraph_demo:   ShadowAuditToolNode adapter
"""
