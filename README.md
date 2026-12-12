# cantax — Canadian Sales Tax Engine (GST / HST / PST / QST)

[![CI](https://github.com/majid-alsakani/cantax/actions/workflows/ci.yml/badge.svg)](https://github.com/majid-alsakani/cantax/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%E2%80%933.13-3776ab)
![License](https://img.shields.io/badge/license-MIT-green)

Exact, cent-accurate sales tax for all **13 Canadian provinces and territories**, as a
zero-dependency Python library plus an optional FastAPI service. Built by
**Majid Al-Sakani** for e-commerce, invoicing and SaaS teams selling into Canada.

## Why
- `Decimal` money only — no floating-point drift.
- Per-line half-up rounding to the cent, as printed on Canadian invoices.
- Quebec QST computed on the price, not compounded on GST.
- **Reverse calculation**: recover the pre-tax amount from a tax-included total that reconciles exactly.
- Input validation: rejects negative, NaN, infinite and malformed amounts and unknown provinces.

## Rates (general rates from 2025-04-01)
| Region | Taxes | Combined |
| --- | --- | --- |
| ON | HST 13% | 13% |
| NS | HST 14% | 14% |
| NB, NL, PE | HST 15% | 15% |
| QC | GST 5% + QST 9.975% | 14.975% |
| BC | GST 5% + PST 7% | 12% |
| MB | GST 5% + RST 7% | 12% |
| SK | GST 5% + PST 6% | 11% |
| AB, NT, NU, YT | GST 5% | 5% |

## Usage
```python
from cantax import quote, extract_from_total
quote("100", "QC").as_dict()
# {'subtotal': '100.00', 'lines': [GST 5.00, QST 9.98], 'tax': '14.98', 'total': '114.98', ...}
extract_from_total("113.00", "ON").subtotal   # Decimal('100.00')
```

## HTTP API
```sh
docker build -t cantax . && docker run -p 8000:8000 cantax
curl "localhost:8000/quote?amount=100&province=BC"
curl "localhost:8000/quote?amount=113&province=ON&included=true"
curl "localhost:8000/rates"
```
Interactive docs at `/docs`.

## Development
```sh
pip install -e ".[dev]"
pytest -q && ruff check .
```
CI runs on Python 3.10, 3.12 and 3.13.

## Scope and limits
General rates only: product-specific exemptions, zero-rated supplies, place-of-supply rules
and point-of-sale rebates are **not** modelled yet (see roadmap). This is not tax advice;
verify rates against CRA and provincial sources before filing.

## Roadmap
- Effective-date rate history (e.g. NS 15% → 14% on 2025-04-01)
- Zero-rated / exempt categories
- Multi-line invoices with per-line provinces
- npm/TypeScript port

## Author
**Majid Al-Sakani** — backend & AI engineer, open to remote work with Canadian teams.
GitHub: [@majid-alsakani](https://github.com/majid-alsakani)
