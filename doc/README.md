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

## CI/CD

GitHub Actions runs the test suite on pushes, pull requests, and manual
workflow dispatches. A pushed version tag beginning with `v` automatically
publishes a release after tests pass. A manual run also publishes a release
after tests pass; enter a new `vMAJOR.MINOR.PATCH` tag in the **Release tag**
input, and the workflow creates that tag on the selected branch commit. The
test log is uploaded as the `calculator-test-output` workflow artifact.

See [GitHub Actions CI/CD: Step-by-Step Guide](GITHUB_ACTIONS_CI.md) for a
detailed explanation of workflow steps, triggers, runners, releases, and
configuration.

For a click-by-click introduction with screenshots, see the
[GitHub Actions CI/CD Beginner's Visual Walkthrough](GITHUB_ACTIONS_WALKTHROUGH.md).

For a field-by-field explanation of the workflow and common alternatives, see
[GitHub Actions Workflow Options](GITHUB_ACTIONS_WORKFLOW_OPTIONS.md).

For classroom use, download the
[beginner presentation](GitHub_Actions_CI_CD_Beginners.pptx) and follow its
[natural-language presenter transcript](GITHUB_ACTIONS_CI_CD_PRESENTER_TRANSCRIPT.md).

To publish a release automatically, push a new version tag:

```powershell
git tag -a v1.0.3 -m "Release v1.0.3"
git push origin v1.0.3
```

Alternatively, open **Actions > Calculator CI/CD > Run workflow**, select the
branch to release, enter a new, unused version tag such as `v1.0.3`, and start the run.
The workflow tests that branch commit before creating its tag and release.
Always use a new, unused version tag. The package can be downloaded from the
repository's **Releases** page. Public availability makes it downloadable; a
license is still needed to grant others permission to reuse or redistribute
the source.
