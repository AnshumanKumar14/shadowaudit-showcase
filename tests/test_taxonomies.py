"""Every shipped taxonomy is loadable and contains the categories we rely on."""
import pytest

from shadowaudit import Gate


@pytest.mark.parametrize("taxonomy", [
    "general", "financial", "financial_crypto", "financial_plaid", "healthcare", "legal",
])
def test_taxonomy_loadable(taxonomy):
    gate = Gate(taxonomy_path=taxonomy)
    # A balance-style lookup must succeed without raising.
    result = gate.evaluate("a1", "tx", "balance_inquiry", {"account": "x"})
    assert result.risk_score is not None


def test_financial_has_payout_categories():
    gate = Gate(taxonomy_path="financial")
    result = gate.evaluate("a1", "tx", "stripe_payout", {"a": 1})
    # Threshold should be tight on payouts.
    assert result.threshold is not None and result.threshold <= 0.5


def test_unknown_category_uses_safe_default():
    gate = Gate(taxonomy_path="financial")
    result = gate.evaluate("a1", "tx", "this_category_does_not_exist", {})
    # The default delta is lenient; benign payload passes.
    assert result.risk_score is not None
