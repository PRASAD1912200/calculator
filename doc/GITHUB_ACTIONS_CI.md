# GitHub Actions CI: Step-by-Step Guide

This guide explains how the calculator project's GitHub Actions workflow runs,
how to configure its triggers and runners, and how to inspect its results.

The workflow file is
[`../.github/workflows/tests.yml`](../.github/workflows/tests.yml). It runs
the Python unit tests on GitHub-hosted Windows runners and uploads the console
output as a downloadable artifact.

## 1. CI, workflows, jobs, runners, and actions

- **Continuous integration (CI)** automatically checks changes, commonly by
  building the project and running tests.
- A **workflow** is a YAML file stored in `.github/workflows/`. It defines
  events, jobs, and steps.
- An **event** is something that starts a workflow, such as a push or pull
  request.
- A **job** is a group of steps that runs on one runner. Jobs can run in
  parallel unless they declare dependencies with `needs:`.
- A **runner** is the machine that executes a job. It checks out the code and
  runs the commands and actions in the job.
- A **step** is one command or reusable **action**. For example,
  `actions/checkout` checks out the repository, and `actions/setup-python`
  installs/selects Python.

GitHub creates a fresh hosted runner environment for a job and removes it when
the job finishes. Files on that runner are temporary unless they are uploaded
as artifacts or otherwise sent to a persistent destination.

## 2. What starts this project's CI

The current workflow has these triggers:

```yaml
on:
  push:
  pull_request:
  workflow_dispatch:
```

- `push`: runs after a branch or tag is pushed to GitHub.
- `pull_request`: runs for pull request activity, including opening or
  updating a pull request.
- `workflow_dispatch`: allows a person to start a run manually from the
  repository's **Actions** tab.

To run it manually, open the repository on GitHub, choose **Actions**, select
**Calculator tests**, choose **Run workflow**, select a branch, and confirm.

## 3. How one run executes

For a push or pull request, the workflow proceeds as follows:

1. GitHub receives the event and checks whether it matches the workflow's
   trigger filters.
2. GitHub creates a workflow run and queues its `test` job.
3. GitHub provisions a `windows-latest` runner.
4. `actions/checkout@v4` checks out the commit that caused the run into the
   runner's workspace.
5. `actions/setup-python@v5` makes Python 3.11 available to later steps.
6. The test step creates a `reports` directory, runs Python's `unittest`
   discovery, and writes the console output to
   `reports\test-results.txt`.
7. If the test command returns a non-zero exit code, the job is marked failed.
8. The artifact step runs even if an earlier step failed (`if: always()`).
   It uploads `reports/test-results.txt` as
   `calculator-test-output`.
9. GitHub reports the job and workflow result. Once the job is finished, the
   runner is discarded; the uploaded artifact remains available until it
   expires under the repository's artifact retention settings.

The report path is relative to the runner's checked-out workspace. It is not a
permanent local disk or a cloud drive. To retrieve it, open the workflow run
and download `calculator-test-output` from its **Artifacts** section.

## 4. Current workflow, annotated

This is the workflow in this repository:

```yaml
name: Calculator tests

on:
  push:
  pull_request:
  workflow_dispatch:

jobs:
  test:
    runs-on: windows-latest
    steps:
      - name: Check out source
        uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: "3.11"

      - name: Run tests and save output
        shell: pwsh
        run: |
          New-Item -ItemType Directory -Force -Path reports | Out-Null
          python -m unittest discover -s test -p "test*.py" 2>&1 |
            Tee-Object -FilePath reports\test-results.txt
          if ($LASTEXITCODE -ne 0) {
            exit $LASTEXITCODE
          }

      - name: Upload test output
        if: always()
        uses: actions/upload-artifact@v4
        with:
          name: calculator-test-output
          path: reports/test-results.txt
          if-no-files-found: warn
```

Line-by-line concepts:

- `name` is the workflow name displayed in GitHub's Actions interface.
- `on` lists the events that start the workflow.
- `jobs.test` defines a job whose identifier is `test`.
- `runs-on` selects the runner image. `windows-latest` is maintained by
  GitHub; its installed software can change over time.
- `uses` runs a published action at a versioned reference. `with` supplies
  that action's inputs.
- `shell: pwsh` selects PowerShell. `run` runs the following script on the
  runner.
- `python -m unittest discover -s test -p "test*.py"` searches the `test`
  folder for files matching `test*.py` and executes the tests.
- `2>&1` includes error output in the captured output. `Tee-Object` displays
  the output in the job log and writes a copy to the report file.
- `$LASTEXITCODE` is the exit code from Python. Exiting with that code ensures
  a failing test suite fails the job instead of appearing successful merely
  because its output was piped to `Tee-Object`.
- `if: always()` asks GitHub to attempt artifact upload even when tests fail.
- `if-no-files-found: warn` warns rather than failing the upload step if the
  report was not created.

## 5. Common trigger configurations

### Run only for pushes to selected branches

```yaml
on:
  push:
    branches:
      - main
      - "release/**"
```

Branch filters use glob patterns. For push events they match the branch being
pushed. To exclude branches instead, use `branches-ignore`; do not combine
`branches` and `branches-ignore` for the same event.

### Run for pull requests targeting selected branches

```yaml
on:
  pull_request:
    branches:
      - main
```

For `pull_request`, the `branches` filter applies to the pull request's **base
branch** (the branch receiving the changes), not the source branch.

### Run only when relevant files change

```yaml
on:
  push:
    paths:
      - "SRC/**"
      - "test/**"
      - ".github/workflows/**"
  pull_request:
    paths:
      - "SRC/**"
      - "test/**"
      - ".github/workflows/**"
```

Use `paths-ignore` to skip runs when only specified files change. When both
branch and path filters are configured for an event, both filters must match.
Be careful with path filters on required status checks: if a workflow is
skipped, its check may remain pending and block a pull request.

### Manual run with inputs

```yaml
on:
  workflow_dispatch:
    inputs:
      python-version:
        description: Python version to test
        required: true
        default: "3.11"
        type: choice
        options:
          - "3.11"
          - "3.12"
```

Inputs can be accessed in workflow expressions as
`${{ inputs.python-version }}`. A workflow with `workflow_dispatch` must be
present on the repository's default branch for the manual trigger to be
available. You can also start a manual run with GitHub CLI:

```powershell
gh workflow run tests.yml --ref main
```

This requires GitHub CLI to be installed and authenticated.

### Scheduled run

```yaml
on:
  schedule:
    - cron: "30 2 * * 1"
```

This cron expression runs at 02:30 UTC every Monday. Scheduled workflows use
UTC and run from the default branch. GitHub may delay scheduled jobs during
high load; use a time away from the top of the hour when possible.

### Other useful events

- `release`: run when a release is published.
- `workflow_call`: allow another workflow in the same or another repository
  to call this workflow as a reusable workflow.
- `workflow_run`: start a workflow after another workflow completes.
- `repository_dispatch`: start a workflow from an external API event.

GitHub Actions supports additional events, including issue, tag, and
deployment events. See the [official event documentation](https://docs.github.com/actions/using-workflows/events-that-trigger-workflows)
for the complete list and each event's available activity types.

## 6. Choosing and preparing a runner

### GitHub-hosted runners (used here)

For a basic project, choose a GitHub-hosted runner by setting `runs-on`:

```yaml
runs-on: windows-latest
```

Other common labels include `ubuntu-latest` and `macos-latest`. GitHub
maintains these environments and provides a standard set of tools. Choose an
OS that matches what you need to test. Hosted runners are simplest: there is
no machine to register or keep online.

This project's steps prepare the runner for its tests:

1. Checkout provides the source files.
2. Setup Python selects the required Python version.
3. The test command uses Python's built-in `unittest`, so no third-party test
   package installation is required.

If a project adds dependencies, add a dependency-install step, for example:

```yaml
- name: Install dependencies
  run: python -m pip install -r requirements.txt
```

Only add this if the repository has a dependency file and the tests need those
packages.

### Self-hosted runners

A self-hosted runner is a machine you administer. It can be useful when jobs
need specialized hardware, software, a private network, or a controlled
environment. You are responsible for its operating system, updates, installed
tools, availability, cleanup, and security.

To prepare one:

1. In GitHub, open **Settings > Actions > Runners** (for an organization, use
   the organization's runner settings).
2. Choose **New self-hosted runner** and select its operating system and
   architecture.
3. Follow GitHub's generated instructions on the machine. They download,
   configure, and start the runner application.
4. Keep registration tokens private; use the short-lived token only in the
   setup process and never commit it to the repository.
5. Give the runner useful labels and ensure it is online before scheduling a
   job on it.
6. Select it in the workflow, for example:

```yaml
runs-on: [self-hosted, windows, x64]
```

Self-hosted runners execute repository code on your machine. Do not use a
trusted self-hosted runner for untrusted pull requests or public repositories
without a carefully designed isolation and security model. Prefer GitHub-hosted
runners for public contributions.

## 7. Running the same checks locally

Install Python 3.11, then run these PowerShell commands from the repository
root:

```powershell
python --version
python -m unittest discover -s test -p "test*.py"
```

To save the output locally in the same style as CI:

```powershell
New-Item -ItemType Directory -Force -Path reports | Out-Null
python -m unittest discover -s test -p "test*.py" 2>&1 |
  Tee-Object -FilePath reports\test-results.txt
if ($LASTEXITCODE -ne 0) {
  exit $LASTEXITCODE
}
```

The local `reports` directory is ignored by Git. GitHub Actions uploads its
own runner's report separately as a workflow artifact.

## 8. Viewing and downloading results

1. Open the repository's **Actions** tab.
2. Select **Calculator tests** and choose a run.
3. Open the `test` job to see each step's live or completed log.
4. Download `calculator-test-output` from the run's **Artifacts** section.
5. Extract the downloaded ZIP to read `test-results.txt`.

The log gives immediate diagnostics; the artifact is a saved copy of the test
output. Artifact retention is controlled by GitHub repository or organization
settings and is not permanent storage.

## 9. Safe configuration practices

- Keep workflow files and actions under review; use maintained action
  versions and update them deliberately.
- Do not put passwords, access tokens, or private keys in YAML or test output.
  Store required credentials as GitHub Actions secrets and grant workflows
  only the permissions they need.
- Be especially careful with secrets and write permissions on pull requests
  from forks. GitHub restricts secrets for these workflows by default; do not
  work around those protections by running untrusted code with privileged
  tokens.
- Use `permissions:` to set the minimum required `GITHUB_TOKEN` permissions.
  This test-only workflow does not need repository write permissions.
- Review logs and artifacts before uploading them; they are visible to users
  who have access to the repository's workflow runs.

## References

- [GitHub Actions documentation](https://docs.github.com/actions)
- [Workflow syntax](https://docs.github.com/actions/using-workflows/workflow-syntax-for-github-actions)
- [Events that trigger workflows](https://docs.github.com/actions/using-workflows/events-that-trigger-workflows)
- [GitHub-hosted runners](https://docs.github.com/actions/using-github-hosted-runners/about-github-hosted-runners)
- [Self-hosted runners](https://docs.github.com/actions/hosting-your-own-runners)
- [Workflow artifacts](https://docs.github.com/actions/using-workflows/storing-workflow-data-as-artifacts)
