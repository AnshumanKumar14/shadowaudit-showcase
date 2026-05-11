"""The unified exception hierarchy works across every adapter."""
import pytest

import shadowaudit
from shadowaudit import (
    AgentActionBlocked,
    ConfigurationError,
    Gate,
    ShadowAuditError,
)


def test_version_exposed():
    assert isinstance(shadowaudit.__version__, str)


def test_agent_blocked_inherits_shadowaudit_error():
    assert issubclass(AgentActionBlocked, ShadowAuditError)


def test_configuration_error_preserves_value_error_compat():
    assert issubclass(ConfigurationError, ValueError)
    assert issubclass(ConfigurationError, ShadowAuditError)


def test_bad_gate_mode_raises_configuration_error():
    with pytest.raises(ConfigurationError):
        Gate(mode="stealth")


def test_empty_bypass_reason_raises_configuration_error():
    gate = Gate()
    with pytest.raises(ConfigurationError):
        with gate.bypass("a1", reason=""):
            pass


def test_framework_agent_blocked_is_the_same_class():
    """A user catching `shadowaudit.AgentActionBlocked` catches blocks from every adapter."""
    from shadowaudit.framework.langchain import AgentActionBlocked as LC
    from shadowaudit.framework.crewai import AgentActionBlocked as CW
    from shadowaudit.framework.langgraph import AgentActionBlocked as LG
    from shadowaudit.framework.openai_agents import AgentActionBlocked as OAI
    from shadowaudit.mcp.adapter import AgentActionBlocked as MCP
    assert LC is CW is LG is OAI is MCP is AgentActionBlocked
