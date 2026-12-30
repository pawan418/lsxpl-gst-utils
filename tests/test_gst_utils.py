from decimal import Decimal

import pytest

from lsxpl_gst_utils import (
    amount_in_words_inr,
    format_inr,
    is_valid_gstin,
    parse_gstin,
    split_gst,
)


def test_valid_gstin_format():
    parts = parse_gstin("27AAPFU0939F1ZV")
    assert parts.state_code == "27"
    assert parts.pan == "AAPFU0939F"
    assert is_valid_gstin("27aapfu0939f1zv")


@pytest.mark.parametrize("gstin", ["", "27AAPFU0939F1Z", "99AAPFU0939F1ZV", "27AAPF10939F1ZV", None])
def test_invalid_gstin_format(gstin):
    assert not is_valid_gstin(gstin)


def test_intra_state_split():
    result = split_gst("1000", 18, intra_state=True)
    assert result.cgst == Decimal("90.00")
    assert result.sgst == Decimal("90.00")
    assert result.igst == Decimal("0.00")
    assert result.invoice_total == Decimal("1180.00")


def test_inter_state_split_rounds_to_paise():
    result = split_gst("99.99", 18, intra_state=False)
    assert result.igst == Decimal("18.00")
    assert result.invoice_total == Decimal("117.99")


def test_intra_state_odd_paise_still_balances():
    result = split_gst("10.05", 5, intra_state=True)
    assert result.cgst + result.sgst == result.total_tax


def test_split_rejects_negative_values():
    with pytest.raises(ValueError):
        split_gst(-1, 18, intra_state=True)
    with pytest.raises(ValueError):
        split_gst(100, 101, intra_state=True)


def test_amount_in_words_indian_system():
    assert amount_in_words_inr("123456.50") == (
        "One Lakh Twenty Three Thousand Four Hundred Fifty Six Rupees "
        "and Fifty Paise Only"
    )
    assert amount_in_words_inr(0) == "Zero Rupees Only"
    assert amount_in_words_inr("10000000") == "One Crore Rupees Only"


def test_format_inr_indian_grouping():
    assert format_inr("123456.5") == "1,23,456.50"
    assert format_inr("10000000") == "1,00,00,000.00"
    assert format_inr("-1234") == "-1,234.00"
