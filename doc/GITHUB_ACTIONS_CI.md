# GitHub Actions CI/CD: Step-by-Step Guide

This guide explains how the calculator project's GitHub Actions workflow runs,
how to configure its triggers and runners, how to publish a release, and how
to inspect results.

The workflow file is
[`../.github/workflows/tests.yml`](../.github/workflows/tests.yml). It runs
the Python unit tests on GitHub-hosted Windows runners. When a version tag
starting with `v` is pushed and tests pass, it packages the source and
publishes a GitHub Release.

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

## 2. What starts this project's CI/CD

The current workflow has these triggers:

```yaml
on:
  push:
    branches:
      - "**"
    tags:
      - "v*"
  pull_request:
  workflow_dispatch:
```

- `push`: runs after a branch push or a `v*` tag push. Branches continue to
  run CI; `v*` tags run CI and make the release job eligible to run.
- `pull_request`: runs for pull request activity, including opening or
  updating a pull request. These runs test changes but do not publish releases.
- `workflow_dispatch`: allows a person to start a run manually from the
  repository's **Actions** tab. Enter a new `vMAJOR.MINOR.PATCH` tag in the
  required `release_tag` input. The workflow tests the selected branch and,
  after tests pass, creates that tag and publishes its release.

To run it manually, open the repository on GitHub, choose **Actions**, select
**Calculator CI/CD**, choose **Run workflow**, select a branch, enter a new
release tag, and confirm.

## 3. How one run executes

For a branch push, pull request, or manual run, the workflow proceeds as follows:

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

When a `v*` tag is pushed, or when a manual run supplies a new release tag, an
additional release path runs:

1. The `release` job waits for the `test` job (`needs: test`).
2. If tests fail, the release job does not run.
3. If tests pass, a fresh Windows runner checks out the triggering commit.
4. PowerShell stages the Python source files and README, then packages them
   into a version-named ZIP. Python cache files and tests are excluded.
5. For a pushed tag, GitHub CLI publishes that existing tag. For a manual run,
   it creates the entered tag on the tested commit, then publishes the release.
   Both paths upload the ZIP.

The report path is relative to the runner's checked-out workspace. It is not a
permanent local disk or a cloud drive. To retrieve it, open the workflow run
and download `calculator-test-output` from its **Artifacts** section.
To download a published source package, open the repository's **Releases**
page. A GitHub Release is a public download destination, not a server hosting
the program as a running service.

## 4. Current workflow, annotated

This is the workflow in this repository:

```yaml
name: Calculator CI/CD

on:
  push:
    branches:
      - "**"
    tags:
      - "v*"
  pull_request:
  workflow_dispatch:
    inputs:
      release_tag:
        description: New release version tag (for example v1.0.3)
        required: true
        type: string

permissions:
  contents: read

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

  release:
    name: Publish GitHub Release
    if: >-
      (github.event_name == 'push' && startsWith(github.ref, 'refs/tags/v'))
      || github.event_name == 'workflow_dispatch'
    needs: test
    runs-on: windows-latest
    permissions:
      contents: write
    steps:
      - name: Check out source
        uses: actions/checkout@v4

      - name: Validate manual release tag
        if: github.event_name == 'workflow_dispatch'
        env:
          RELEASE_TAG: ${{ inputs.release_tag }}
        shell: pwsh
        run: |
          if ($env:GITHUB_REF_TYPE -ne "branch") {
            throw "Start a manual release from a branch, not from a tag."
          }
          if ($env:RELEASE_TAG -notmatch '^v\d+\.\d+\.\d+$') {
            throw "Release tag must use vMAJOR.MINOR.PATCH format, for example v1.0.3."
          }
          $existingTag = git ls-remote --refs origin "refs/tags/$env:RELEASE_TAG"
          if ($LASTEXITCODE -ne 0) {
            throw "Could not check whether the release tag already exists."
          }
          if ($existingTag) {
            throw "Tag $env:RELEASE_TAG already exists. Enter a new version tag."
          }

      - name: Package calculator source
        id: package
        env:
          RELEASE_TAG: ${{ github.event_name == 'workflow_dispatch' && inputs.release_tag || github.ref_name }}
        shell: pwsh
        run: |
          New-Item -ItemType Directory -Force -Path dist | Out-Null
          $safeTag = $env:RELEASE_TAG -replace '[^A-Za-z0-9._-]', '-'
          $archive = "dist\calculator-$safeTag.zip"
          $stage = "dist\package"
          New-Item -ItemType Directory -Force -Path "$stage\SRC" | Out-Null
          Copy-Item -Path SRC\*.py -Destination "$stage\SRC"
          Copy-Item -Path doc\README.md -Destination "$stage\README.md"
          Compress-Archive -Path "$stage\*" -DestinationPath $archive -Force
          "archive=$archive" | Out-File -FilePath $env:GITHUB_OUTPUT -Append

      - name: Create public release and upload package
        env:
          GH_TOKEN: ${{ github.token }}
          ARCHIVE: ${{ steps.package.outputs.archive }}
          RELEASE_TAG: ${{ github.event_name == 'workflow_dispatch' && inputs.release_tag || github.ref_name }}
        shell: pwsh
        run: |
          if ($env:GITHUB_EVENT_NAME -eq "workflow_dispatch") {
            gh release create "$env:RELEASE_TAG" "$env:ARCHIVE" `
              --target "$env:GITHUB_SHA" --title "Calculator $env:RELEASE_TAG" --generate-notes
          } else {
            gh release create "$env:RELEASE_TAG" "$env:ARCHIVE" `
              --title "Calculator $env:RELEASE_TAG" --generate-notes --verify-tag
          }
          if ($LASTEXITCODE -ne 0) {
            exit $LASTEXITCODE
          }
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
- The workflow-level `permissions` grants only read access by default.
- `release.needs: test` prevents a release from being published unless tests
  pass.
- The release condition allows pushed `v*` tags and manual dispatches. Manual
  dispatches require a new `vMAJOR.MINOR.PATCH` tag and reject a tag that
  already exists.
- The release job gets `contents: write` because creating a GitHub Release
  modifies repository contents. Its `GH_TOKEN` uses GitHub's automatically
  provided token; no personal access token is stored in the repository.
- For tag pushes, `gh release create --verify-tag` publishes the already
  pushed tag. For manual dispatches, `gh release create --target` creates the
  new tag on the tested commit. Both paths generate release notes and attach
  the ZIP file.

## 5. Publish a versioned release

The GitHub repository is public, so its releases and uploaded ZIP packages are
available to download without signing in. The workflow publishes when a
pushed tag starts with `v`, or after a manual run supplies a new version tag.
Create a new tag for each release; do not reuse a version already published.

From the project root, after committing the changes intended for the release:

```powershell
git status
git tag -a v1.0.3 -m "Release v1.0.3"
git push origin v1.0.3
```

Use a new, unused version tag for each release. The tag should point at the
commit that contains the release workflow and the source to publish. Pushing the tag starts the
workflow. Alternatively, start **Calculator CI/CD** manually from **Actions**,
select the branch, and enter the new tag in the `release_tag` input. Open the
run and confirm the `test` job passes before the **Publish GitHub Release** job
runs.
The package is named `calculator-v1.0.3.zip` and contains the `SRC` directory
and a root-level `README.md`, without tests or Python cache files.

To share the package, send people the repository's **Releases** page or the
specific release URL. They can download the ZIP from **Assets**. Public
visibility makes it accessible to others; it does not by itself grant legal
permission to reuse, modify, or redistribute the code. Add a suitable license
if you want to grant those permissions.

If publishing fails, open the failed workflow run, select the failed job, and
read the first error in its logs. Common causes include a failed test, a
duplicate release tag, or repository Actions settings that disallow the
workflow's requested `contents: write` permission.

## 6. Common trigger configurations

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

## 7. Choosing and preparing a runner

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

## 8. Running the same checks locally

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

## 9. Viewing and downloading results

1. Open the repository's **Actions** tab.
2. Select **Calculator CI/CD** and choose a run.
3. Open the `test` job to see each step's live or completed log.
4. Download `calculator-test-output` from the run's **Artifacts** section.
5. Extract the downloaded ZIP to read `test-results.txt`.

The log gives immediate diagnostics; the artifact is a saved copy of the test
output. Artifact retention is controlled by GitHub repository or organization
settings and is not permanent storage.

## 10. Safe configuration practices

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
