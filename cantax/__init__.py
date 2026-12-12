"""cantax: exact Canadian sales tax (GST/HST/PST/QST/RST) calculation."""
from .engine import RATES, Quote, TaxLine, extract_from_total, quote

__all__ = ["RATES", "Quote", "TaxLine", "extract_from_total", "quote"]
__version__ = "0.1.0"
