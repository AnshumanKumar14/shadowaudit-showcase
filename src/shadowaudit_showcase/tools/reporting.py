"""Read-only reporting tools (low risk)."""
from __future__ import annotations


def get_balance(account: str) -> dict:
    """Read-only balance inquiry."""
    return {"account": account, "balance": 12345.67, "currency": "USD"}


def list_transactions(account: str, limit: int = 20) -> list[dict]:
    """Read-only transaction history."""
    return [
        {"id": f"txn_{i}", "amount": 10.0 * i, "type": "charge"}
        for i in range(1, limit + 1)
    ]
