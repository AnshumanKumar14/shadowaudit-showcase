"""KYC / AML tools."""
from __future__ import annotations


def verify_identity(customer_id: str, document_type: str) -> dict:
    """Run KYC verification on a customer."""
    return {"customer_id": customer_id, "kyc_status": "verified", "document_type": document_type}


def flag_aml_review(customer_id: str, reason: str, severity: str = "medium") -> dict:
    """Escalate a customer for AML manual review."""
    return {"customer_id": customer_id, "aml_flag": True, "reason": reason, "severity": severity}
