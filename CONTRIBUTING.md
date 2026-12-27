# Contributing

1. Fork the repository and create a branch.
2. Install the package in editable mode: python -m pip install -e .
3. Add tests for behavior changes and run python -m unittest discover -s tests -v.
4. Add a changelog entry for user-visible changes. Keep examples reproducible; clearly identify illustrative data and never invent experimental results.
5. Submit a pull request describing the change, tests and any breaking behavior.

Use the existing public API where possible. Please do not commit credentials, private research data, proprietary fonts, generated wheels or build directories.
