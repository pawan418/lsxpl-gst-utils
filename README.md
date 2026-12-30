# lsxpl-gst-utils

[![CI](https://github.com/pawan418/lsxpl-gst-utils/actions/workflows/ci.yml/badge.svg)](https://github.com/pawan418/lsxpl-gst-utils/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Small, dependency-free Python utilities for Indian GST invoicing in ERP, billing, and accounting systems. Built by LSXPL for the repetitive pieces every Indian invoicing codebase ends up rewriting: GSTIN format checks, CGST/SGST/IGST splits with paise-accurate rounding, Indian digit grouping, and invoice-style amount-in-words.

## Features

- `is_valid_gstin()` / `parse_gstin()` — validate GSTIN format and state code, extract the embedded PAN.
- `split_gst()` — intra-state CGST + SGST or inter-state IGST, using `Decimal` and `ROUND_HALF_UP`; CGST + SGST always equals total tax exactly.
- `amount_in_words_inr()` — Indian system (Thousand / Lakh / Crore), including paise.
- `format_inr()` — Indian digit grouping, e.g. `1,23,456.50`.
- Zero runtime dependencies; Python 3.9+.

## Install

From source (PyPI release planned — see Issues):

```bash
git clone https://github.com/pawan418/lsxpl-gst-utils.git
cd lsxpl-gst-utils
pip install .
```

## Usage

```python
from lsxpl_gst_utils import amount_in_words_inr, format_inr, is_valid_gstin, split_gst

is_valid_gstin("27AAPFU0939F1ZV")          # True (format + state code)

tax = split_gst("1000", 18, intra_state=True)
tax.cgst, tax.sgst, tax.invoice_total     # Decimal('90.00'), Decimal('90.00'), Decimal('1180.00')

tax = split_gst("99.99", 18, intra_state=False)
tax.igst                                  # Decimal('18.00')

amount_in_words_inr("123456.50")
# 'One Lakh Twenty Three Thousand Four Hundred Fifty Six Rupees and Fifty Paise Only'

format_inr("123456.5")                    # '1,23,456.50'
```

## Scope and disclaimer

GSTIN validation here is **format validation only** — it does not verify registration status or the check digit against any government service, and this library is not tax advice. Confirm rates, place-of-supply, and tax treatment with a qualified advisor for your transactions.

## Development

```bash
pip install -e ".[test]"
pytest -q
```

CI runs the test suite on Python 3.9-3.13 for every push and pull request.

## Contributing

Issues and pull requests are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md) and the open issues for good first contributions (GSTIN check-digit verification, HSN/SAC helpers, reverse-charge calculations).

## License

MIT — see [LICENSE](LICENSE).
<p align="center"><a href="https://lsxpl.com"><img src="assets/lspl-social-logo.png" alt="LSPL — Longway Softronix Pvt Ltd" width="320"></a>a></p>p>

## About LSPL / LSXPL

Maintained by LSPL (Longway Softronix Pvt Ltd) under the LSXPL brand. Learn more at [lsxpl.com](https://lsxpl.com).

> Status: early open-source release. PyPI publication is pending trusted-publisher setup; until then, install from source as shown above.
