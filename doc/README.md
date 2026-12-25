# Basic Calculator

This project provides simple arithmetic operations implemented in Python.

## Source

The implementation is in `SRC/calculator.py`.

## Operations

- `add(first, second)`
- `subtract(first, second)`
- `multiply(first, second)`
- `divide(first, second)`

Division raises `ValueError` when the second number is zero.

## Command-line usage

```powershell
python .\SRC\calculator.py 10 add 5
python .\SRC\calculator.py 10 subtract 5
python .\SRC\calculator.py 10 multiply 5
python .\SRC\calculator.py 10 divide 5
```

## Run tests

```powershell
python -m unittest discover -s test -p "test*.py"
```

## Continuous integration

GitHub Actions runs the test suite on pushes, pull requests, and manual
workflow dispatches. The workflow saves the console output as
`reports/test-results.txt` and uploads it as the `calculator-test-output`
artifact, which can be downloaded from the workflow run's **Artifacts** section.

See [GitHub Actions CI: Step-by-Step Guide](GITHUB_ACTIONS_CI.md) for a
detailed explanation of workflow steps, triggers, runners, and configuration.
