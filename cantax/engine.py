"""Rate table and calculation engine.

All money is Decimal; every tax line is rounded half-up to the cent, the
common practice on Canadian invoices. Rates reflect general rates in force
from 2025-04-01 (Nova Scotia HST 14%). Verify against CRA / provincial
sources before production filing; this library does not give tax advice.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

CENT = Decimal("0.01")
D = Decimal

# province -> list of (tax name, rate)
RATES: dict[str, list[tuple[str, Decimal]]] = {
    "AB": [("GST", D("0.05"))],
    "BC": [("GST", D("0.05")), ("PST", D("0.07"))],
    "MB": [("GST", D("0.05")), ("RST", D("0.07"))],
    "NB": [("HST", D("0.15"))],
    "NL": [("HST", D("0.15"))],
    "NS": [("HST", D("0.14"))],
    "NT": [("GST", D("0.05"))],
    "NU": [("GST", D("0.05"))],
    "ON": [("HST", D("0.13"))],
    "PE": [("HST", D("0.15"))],
    "QC": [("GST", D("0.05")), ("QST", D("0.09975"))],
    "SK": [("GST", D("0.05")), ("PST", D("0.06"))],
    "YT": [("GST", D("0.05"))],
}


def _money(value: object) -> Decimal:
    try:
        amount = D(str(value))
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"invalid amount: {value!r}") from exc
    if not amount.is_finite() or amount < 0:
        raise ValueError("amount must be a finite, non-negative number")
    return amount


def _province(code: str) -> str:
    key = str(code).strip().upper()
    if key not in RATES:
        raise ValueError(f"unknown province/territory: {code!r}")
    return key


@dataclass(frozen=True)
class TaxLine:
    name: str
    rate: Decimal
    amount: Decimal


@dataclass(frozen=True)
class Quote:
    province: str
    subtotal: Decimal
    lines: list[TaxLine] = field(default_factory=list)

    @property
    def tax(self) -> Decimal:
        return sum((line.amount for line in self.lines), D("0"))

    @property
    def total(self) -> Decimal:
        return self.subtotal + self.tax

    def as_dict(self) -> dict:
        return {
            "province": self.province,
            "subtotal": str(self.subtotal),
            "lines": [{"name": l.name, "rate": str(l.rate), "amount": str(l.amount)} for l in self.lines],
            "tax": str(self.tax),
            "total": str(self.total),
        }


def quote(subtotal: object, province: str) -> Quote:
    """Tax a pre-tax amount. QST is computed on the price only (not on GST) since 2013."""
    prov = _province(province)
    base = _money(subtotal).quantize(CENT, ROUND_HALF_UP)
    lines = [TaxLine(n, r, (base * r).quantize(CENT, ROUND_HALF_UP)) for n, r in RATES[prov]]
    return Quote(prov, base, lines)


def extract_from_total(total: object, province: str) -> Quote:
    """Recover the pre-tax amount from a tax-included total.

    Returns the subtotal whose quote() total is closest to `total` (exact when
    one exists), so invoices always reconcile to the cent.
    """
    prov = _province(province)
    gross = _money(total).quantize(CENT, ROUND_HALF_UP)
    combined = sum((r for _, r in RATES[prov]), D("0"))
    guess = (gross / (1 + combined)).quantize(CENT, ROUND_HALF_UP)
    candidates = [quote(max(guess + d * CENT, D("0")), prov) for d in range(-2, 3)]
    return min(candidates, key=lambda q: (abs(q.total - gross), q.subtotal))
