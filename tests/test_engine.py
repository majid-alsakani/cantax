from decimal import Decimal as D

import pytest
from fastapi.testclient import TestClient

from cantax import RATES, extract_from_total, quote
from cantax.api import app


@pytest.mark.parametrize("prov,tax", [("ON", "13.00"), ("NS", "14.00"), ("NB", "15.00"),
                                      ("AB", "5.00"), ("BC", "12.00"), ("SK", "11.00"),
                                      ("MB", "12.00")])
def test_rates_on_100(prov, tax):
    assert quote("100", prov).tax == D(tax)


def test_quebec_qst_not_compounded():
    q = quote("100", "qc")
    assert [l.amount for l in q.lines] == [D("5.00"), D("9.98")]
    assert q.total == D("114.98")


def test_rounding_half_up_per_line():
    assert quote("0.10", "ON").lines[0].amount == D("0.01")  # 0.013 -> 0.01
    assert quote("0.50", "ON").lines[0].amount == D("0.07")  # 0.065 -> 0.07


def test_all_thirteen_jurisdictions():
    assert len(RATES) == 13


@pytest.mark.parametrize("prov", sorted(RATES))
def test_extract_reconciles(prov):
    for cents in (1, 99, 1000, 12345, 999999):
        q = quote(D(cents) / 100, prov)
        assert extract_from_total(q.total, prov).total == q.total


@pytest.mark.parametrize("bad", ["-1", "abc", "NaN", "Infinity"])
def test_rejects_bad_amount(bad):
    with pytest.raises(ValueError):
        quote(bad, "ON")


def test_rejects_unknown_province():
    with pytest.raises(ValueError):
        quote("1", "XX")


def test_api():
    c = TestClient(app)
    assert c.get("/health").json()["status"] == "ok"
    assert c.get("/quote", params={"amount": "100", "province": "ON"}).json()["total"] == "113.00"
    assert c.get("/quote", params={"amount": "113", "province": "ON", "included": True}).json()["subtotal"] == "100.00"
    assert c.get("/quote", params={"amount": "-5", "province": "ON"}).status_code == 422
