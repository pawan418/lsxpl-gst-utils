# Contributing

Thanks for helping improve lsxpl-gst-utils.

## Setup

```bash
git clone https://github.com/pawan418/lsxpl-gst-utils.git
cd lsxpl-gst-utils
pip install -e ".[test]"
pytest -q
```

## Guidelines

- Keep the library dependency-free and compatible with Python 3.9+.
- Money calculations must use `Decimal`, never binary floats for results.
- Add tests for every behavior change, including rounding edge cases.
- Do not add claims of government verification; document the scope of any validation clearly.
- Small, focused pull requests with a clear description are easiest to review.

## Reporting issues

Include the input, expected output, actual output, and Python version. For tax-rule questions, cite an official source where possible.
