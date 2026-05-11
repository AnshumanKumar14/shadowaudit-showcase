"""Multi-agent pipeline that uses FlowTracer to propagate trust across hops.

Pipeline (realistic structure used by many fintech bots):

    scraper -> parser -> risk_scorer -> payment_agent

If `scraper` ingests UNTRUSTED data (e.g. a third-party API response), that
taint must reach `payment_agent` even though `payment_agent` itself is
declared SYSTEM-trust. The Gate then refuses to act on tainted payloads.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from shadowaudit import FlowTracer, Gate, TrustLevel


@dataclass
class FlowOutcome:
    effective_trust: TrustLevel
    contaminated_by: list[str]
    gate_passed: bool
    gate_reason: str | None


class MultiAgentPipeline:
    def __init__(self) -> None:
        self.tracer = FlowTracer()
        self.gate = Gate(taxonomy_path="financial")

    def process(
        self,
        external_payload: dict[str, Any],
        source_trust: TrustLevel,
        final_action_payload: dict[str, Any],
        final_risk_category: str = "stripe_payout",
    ) -> FlowOutcome:
        """Run the four-hop pipeline and return both trust + gate verdict."""
        # Hop 1: scraper ingests external data at the declared source trust.
        self.tracer.record_output("scraper", external_payload, trust=source_trust)
        # Hop 2: parser inherits scraper's trust automatically.
        self.tracer.record_flow("scraper", "parser", {"parsed": True})
        # Hop 3: risk_scorer reads the parsed output.
        self.tracer.record_flow("parser", "risk_scorer", {"score": 0.5})
        # Hop 4: payment_agent receives the upstream result.
        self.tracer.record_flow("risk_scorer", "payment_agent", final_action_payload)

        annotation = self.tracer.annotate(
            receiving_agent="payment_agent",
            source_agents=["risk_scorer"],
            declared_trust=TrustLevel.SYSTEM,
        )

        # Treat untrusted-tainted payloads as auto-block at the gate.
        if annotation.effective_trust <= TrustLevel.UNTRUSTED:
            return FlowOutcome(
                annotation.effective_trust, annotation.contaminated_by,
                gate_passed=False, gate_reason="trust_tainted",
            )

        result = self.gate.evaluate(
            "payment_agent", "final_action", final_risk_category, final_action_payload,
        )
        return FlowOutcome(
            annotation.effective_trust, annotation.contaminated_by,
            gate_passed=result.passed, gate_reason=result.reason,
        )
