# GitHub Actions Workflow: Field-by-Field Options

This reference explains the fields used in this project's workflow,
`.github/workflows/tests.yml`, and shows common alternatives. Examples are
small fragments: use them in the matching location in your workflow rather
than pasting all fragments together.

The options below are common choices, not a complete list of every feature in
GitHub Actions. Check the linked official reference when you need an option
not shown here.

## 1. Workflow name

Current setting:

```yaml
name: Calculator CI/CD
```

`name` is the friendly label shown in the Actions tab. It does not choose a
trigger or affect the workflow logic.

| Example | When to use it |
| --- | --- |
| `name: Tests` | Short test-only workflow |
| `name: Python CI` | A workflow primarily for Python checks |
| `name: Calculator CI/CD` | This project's test-and-release workflow |

If omitted, GitHub uses the workflow file name as its display name.

## 2. Workflow triggers: `on`

Current setting:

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

`on` lists events that start a workflow. Each event can have configuration
such as branch, tag, or path filters.

### `push`

The workflow runs for every branch push and for tags starting with `v`. The
release job is further limited to pushed version tags that pass tests.

Run on every push:

```yaml
on:
  push:
```

### This project's push filters

```yaml
on:
  push:
    branches:
      - "**"
    tags:
      - "v*"
```

This preserves CI on all branches while making tag runs specifically about
version tags. With both `branches` and `tags` present, either a matching
branch or a matching tag can start the workflow. Non-`v` tags do not start
this workflow.

Only selected branches:

```yaml
on:
  push:
    branches:
      - main
      - "release/**"
```

Only version tags:

```yaml
on:
  push:
    tags:
      - "v*"
```

Ignore documentation-only pushes:

```yaml
on:
  push:
    paths-ignore:
      - "doc/**"
      - "*.md"
```

Use `branches`/`branches-ignore`, `tags`/`tags-ignore`, or `paths`/
`paths-ignore` to control which pushes count. For a given event, do not put
both the positive and `-ignore` form of the same filter in that event. A
branch filter and path filter configured together must both match.

### `pull_request`

Run for pull requests:

```yaml
on:
  pull_request:
```

Only pull requests targeting `main`:

```yaml
on:
  pull_request:
    branches:
      - main
```

For pull requests, `branches` matches the destination/base branch, not the
source branch. You can also filter activity types, for example:

```yaml
on:
  pull_request:
    types: [opened, synchronize, reopened]
```

Common pull request activity types include `opened`, `synchronize` (new
commits pushed to the PR), `reopened`, `closed`, `ready_for_review`, and
`labeled`. Choose the activity types that match your use case.

### `workflow_dispatch`

The workflow's manual trigger asks for a new release tag:

```yaml
on:
  workflow_dispatch:
    inputs:
      release_tag:
        description: New release version tag (for example v1.0.3)
        required: true
        type: string
```

Input `type` can be `string`, `choice`, `boolean`, or `environment`.
For `choice`, provide `options`, for example `options: [staging, production]`.
Inputs are read in expressions such as `${{ inputs.release_tag }}`. For this
project, the manual run tests the selected branch and publishes a release
using the supplied new tag, provided tests pass. Use a new
`vMAJOR.MINOR.PATCH` value each time.

### Other trigger examples

These are supported event examples, not currently enabled in this project's
workflow:

```yaml
on:
  release:
    types: [published]
```

```yaml
on:
  schedule:
    - cron: "30 2 * * 1"
```

The schedule uses UTC cron time and runs on the default branch. Other event
families include `issues`, `issue_comment`, `workflow_call`,
`workflow_run`, `repository_dispatch`, and deployment events. Event-specific
configuration differs; see GitHub's event documentation before using one.

## 3. Default `GITHUB_TOKEN` permissions

Current workflow default:

```yaml
permissions:
  contents: read
```

`permissions` limits what the automatically provided `GITHUB_TOKEN` can do.
`contents: read` is enough for checking out source. The release job separately
overrides its permission with `contents: write` because it creates a release.

Common permission levels are:

| Level | Meaning |
| --- | --- |
| `read` | Read the resource |
| `write` | Read and change the resource |
| `none` | Do not grant that permission |

Examples:

```yaml
permissions:
  contents: read
```

```yaml
permissions:
  contents: read
  pull-requests: write
```

```yaml
permissions:
  contents: none
```

Available permission names cover resources such as `actions`,
`checks`, `contents`, `deployments`, `issues`, `packages`,
`pull-requests`, and `statuses`. The exact list is maintained in GitHub's
workflow syntax reference. Prefer explicit, minimal permissions. A workflow
that publishes a release generally needs `contents: write`; ordinary test
jobs generally do not.

## 4. Jobs and job identifiers

Current job identifiers:

```yaml
jobs:
  test:
    ...
  release:
    ...
```

`test` and `release` are identifiers used by dependencies, expressions, and
the run graph. They must be unique within the workflow.

Examples:

```yaml
jobs:
  lint:
  test:
  package:
  deploy:
```

`name` inside a job is an optional friendly display label. For example:

```yaml
release:
  name: Publish GitHub Release
```

The identifier remains `release`; the displayed label is `Publish GitHub
Release`.

## 5. Job `if`: conditions

Current release condition:

```yaml
if: >-
  (github.event_name == 'push' && startsWith(github.ref, 'refs/tags/v'))
  || github.event_name == 'workflow_dispatch'
```

This allows the release job for a pushed version tag or a manual dispatch.
Branch pushes and pull requests only run tests. On manual dispatch, the user
supplies a new tag; the workflow validates that it is unused and creates it
on the selected branch commit after tests pass.

Common condition examples:

```yaml
# Run only on the main branch
if: github.ref == 'refs/heads/main'
```

```yaml
# Run for any tag
if: startsWith(github.ref, 'refs/tags/')
```

```yaml
# Run when a variable is enabled
if: vars.DEPLOY_ENABLED == 'true'
```

GitHub normally runs a job only when its dependencies succeed. Status
functions such as `always()`, `success()`, `failure()`, and `cancelled()` can
change that behavior. Use `always()` carefully: it can cause cleanup or
reporting tasks to run after failure, but should not be used to bypass a
required test gate for publishing.

## 6. Job dependencies: `needs`

Current setting:

```yaml
needs: test
```

This makes the release job wait for the `test` job to finish successfully.
If the test job fails or is skipped, release does not publish.

One dependency:

```yaml
needs: test
```

Multiple dependencies:

```yaml
needs: [lint, test, security-check]
```

Without `needs`, jobs can start independently and may run in parallel. Add a
dependency only where an actual ordering or prerequisite is required.

## 7. Runner selection: `runs-on`

Current setting on both jobs:

```yaml
runs-on: windows-latest
```

`runs-on` selects a hosted image or a self-hosted runner by labels.

Common GitHub-hosted runner OS examples:

```yaml
runs-on: ubuntu-latest
```

```yaml
runs-on: windows-latest
```

```yaml
runs-on: macos-latest
```

Pin a runner image version when you need a specific image family, such as
`windows-2022` or `ubuntu-24.04`, if GitHub supports it for your repository.
`-latest` is maintained by GitHub and can change over time.

Self-hosted example:

```yaml
runs-on: [self-hosted, windows, x64]
```

Self-hosted labels must match an online runner registered to the repository
or organization. The machine owner is responsible for its updates, isolation,
installed software, availability, and security. For public contributions,
GitHub-hosted runners are usually safer than running untrusted changes on a
private machine.

## 8. Steps, display names, and action references

The `test` job currently has steps such as:

```yaml
- name: Check out source
  uses: actions/checkout@v4
```

and:

```yaml
- name: Run tests and save output
  shell: pwsh
  run: ...
```

Each step normally uses either `uses` (a reusable action) or `run` (a
command/script). `name` is an optional label shown in the job log.

Action reference examples:

```yaml
uses: actions/checkout@v4
```

```yaml
uses: actions/checkout@main
```

```yaml
uses: owner/repository/path@v1
```

Version tags are convenient and readable. A full commit SHA is more
immutable, but needs deliberate updates. Avoid floating references such as
`@main` in production workflows unless you intentionally accept changing
code. Review and update third-party actions as part of normal maintenance.

### `actions/checkout` options

The current step uses the defaults:

```yaml
- uses: actions/checkout@v4
```

Common inputs:

```yaml
- uses: actions/checkout@v4
  with:
    ref: main
    fetch-depth: 0
    persist-credentials: false
```

- `ref`: choose a branch, tag, or commit instead of the triggering ref.
- `fetch-depth`: `1` (default shallow checkout), or `0` to fetch full
  history, often needed for changelog/version tools.
- `persist-credentials`: `true` by default; set `false` if later steps should
  not use the checkout token through Git credentials.

Use the action's official README for the full input list.

## 9. Python setup options

Current setting:

```yaml
- uses: actions/setup-python@v5
  with:
    python-version: "3.11"
```

Pin one Python version:

```yaml
python-version: "3.12"
```

Use a version range:

```yaml
python-version: "3.x"
```

Use a matrix to test multiple versions (requires a matrix on the job):

```yaml
strategy:
  matrix:
    python-version: ["3.11", "3.12", "3.13"]
```

```yaml
with:
  python-version: ${{ matrix.python-version }}
```

Other common setup-python inputs include `architecture` (for example
`x64`), `cache` (such as `pip` when dependencies are installed), and
`cache-dependency-path` to specify which dependency file controls the cache.
Choose an interpreter version the project supports; broad `3.x` selection
may change over time.

## 10. Command steps: `shell` and `run`

Current test step:

```yaml
shell: pwsh
run: |
  python -m unittest discover -s test -p "test*.py"
```

`run` accepts a single command or a multiline script. Common shell choices:

| Shell | Typical runner |
| --- | --- |
| `pwsh` | PowerShell 7 on Windows, Linux, and macOS |
| `powershell` | Windows PowerShell on Windows |
| `bash` | Bash on Linux/macOS, also available on hosted Windows |
| `sh` | POSIX shell |
| Omit `shell` | GitHub chooses the runner's default shell |

Linux/macOS-style example:

```yaml
- name: Run tests
  shell: bash
  run: python -m unittest discover -s test -p 'test*.py'
```

Windows PowerShell example:

```yaml
- name: Run tests
  shell: pwsh
  run: |
    python -m unittest discover -s test -p "test*.py"
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
```

The current workflow pipes output through `Tee-Object`; it explicitly exits
with Python's `$LASTEXITCODE` so a test failure remains a job failure.
Commands in `run` execute on the runner, not on the developer's local
computer.

## 11. Step `id` and outputs

The packaging step has:

```yaml
- name: Package calculator source
  id: package
```

`id` is a short unique identifier used to reference step outputs later. It
does not change the display name.

The script writes an output named `archive` to `$GITHUB_OUTPUT`. The next
step reads it with:

```yaml
${{ steps.package.outputs.archive }}
```

The general pattern is:

```yaml
- id: build
  run: echo "filename=output.zip" >> "$GITHUB_OUTPUT"

- run: echo "Built file: ${{ steps.build.outputs.filename }}"
```

On Windows PowerShell, write to the same `$env:GITHUB_OUTPUT` file using
PowerShell-compatible syntax.

## 12. Step and job `env`

Current release step:

```yaml
env:
  GH_TOKEN: ${{ github.token }}
  ARCHIVE: ${{ steps.package.outputs.archive }}
```

`env` defines environment variables for commands. It can be set at workflow,
job, or step scope; narrower scope is often easier to reason about.

Literal configuration example:

```yaml
env:
  APP_MODE: test
```

GitHub secret example:

```yaml
env:
  DEPLOY_TOKEN: ${{ secrets.DEPLOY_TOKEN }}
```

Do not write a real password or token directly in YAML. Store secrets under
repository or organization Actions settings. This release workflow uses the
short-lived built-in `github.token` rather than a personal token. Avoid
exposing secrets to untrusted pull request code.

## 13. Artifact upload options

Current step:

```yaml
- name: Upload test output
  if: always()
  uses: actions/upload-artifact@v4
  with:
    name: calculator-test-output
    path: reports/test-results.txt
    if-no-files-found: warn
```

### `if`

`if: always()` attempts the upload even if a previous step failed. Other
common choices:

```yaml
if: success()
```

```yaml
if: failure()
```

```yaml
if: always()
```

Without an `if`, a step normally runs only when preceding steps have
succeeded. Use `always()` for useful cleanup or failure reports, not to
override a release gate.

### `with.name` and `with.path`

- `name` controls the artifact label shown on the run page.
- `path` is one file or a glob of files relative to the checked-out
  workspace.

Examples:

```yaml
name: test-report
path: reports/test-results.txt
```

```yaml
name: logs-and-reports
path: |
  reports/**
  logs/**/*.log
```

### `if-no-files-found`

Supported values are:

| Value | Behavior |
| --- | --- |
| `warn` | Warn but do not fail this step; current setting |
| `error` | Fail the step if no file matched |
| `ignore` | Do not warn or fail if no file matched |

Choose `error` when an artifact is mandatory for a successful job; choose
`warn` or `ignore` when a failure path might not produce the file.

Other artifact inputs include `retention-days`, `compression-level`,
`include-hidden-files`, and `overwrite`. Retention limits and availability
are subject to GitHub plan and repository settings.

## 14. Release job permissions and CLI command

Current job permission:

```yaml
release:
  permissions:
    contents: write
```

This is job-scoped: it gives write access only to the release job. Other jobs
inherit the workflow's read-only permission. Use only permissions the job
needs.

Current command:

```powershell
gh release create "$env:GITHUB_REF_NAME" "$env:ARCHIVE" `
  --title "Calculator $env:GITHUB_REF_NAME" --generate-notes
```

This calls GitHub CLI to create a release for the tag and attach the package.
Common CLI choices include:

```powershell
# Explicit release title and notes file
gh release create v1.0.1 dist\calculator-v1.0.1.zip `
  --title "Calculator v1.0.1" --notes-file release-notes.md
```

```powershell
# Mark as a prerelease
gh release create v1.1.0-rc.1 dist\calculator-v1.1.0-rc.1.zip `
  --prerelease --generate-notes
```

Other options include `--draft`, `--latest`, `--target`, and
`--notes-start-tag`. `--verify-tag` (used by this workflow) requires the
already-pushed tag to exist. Use `--draft` when a person should review the
release before publishing it. The CLI authenticates using `GH_TOKEN`, which
the workflow sets to `${{ github.token }}`.

## 15. Whole-workflow combinations

### Test only on pushes to `main` and pull requests to `main`

```yaml
on:
  push:
    branches: [main]
  pull_request:
    branches: [main]
  workflow_dispatch:
```

### Test several Python versions

```yaml
jobs:
  test:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        python-version: ["3.11", "3.12", "3.13"]
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: ${{ matrix.python-version }}
```

A matrix creates a separate job run for each version, which may run in
parallel. Matrix options include `include`, `exclude`, and `fail-fast`; use
them when some combinations should be added, skipped, or stop early after a
failure.

### Test, then deploy after a successful test

```yaml
jobs:
  test:
    ...
  deploy:
    needs: test
    runs-on: ubuntu-latest
    steps:
      ...
```

For real infrastructure deployment, also consider protected GitHub
Environments, required approvals, scoped secrets, and the deployment
platform's supported authentication. Do not copy deployment credentials into
the workflow file.

## 16. Quick map of this project's settings

| Current field | Current value | Common alternatives |
| --- | --- | --- |
| Workflow `name` | `Calculator CI/CD` | `Python CI`, `Tests`, another friendly label |
| `on.push` | All branches and `v*` tags | Branch, tag, or path filters |
| `on.pull_request` | Pull request activity | Base-branch, path, or activity-type filters |
| `on.workflow_dispatch` | Manual release run requiring a new version tag | Add other inputs |
| Workflow permissions | `contents: read` | Other named permissions at `read`, `write`, or `none` |
| Test `runs-on` | `windows-latest` | `ubuntu-latest`, `macos-latest`, pinned image, self-hosted labels |
| Checkout action | `actions/checkout@v4` | Ref, depth, credential persistence inputs |
| Python action | `actions/setup-python@v5` | Different Python version, matrix, cache options |
| Test `shell` | `pwsh` | `bash`, `powershell`, `sh`, or default |
| Artifact condition | `always()` | `success()`, `failure()`, or another expression |
| Artifact missing file | `warn` | `error` or `ignore` |
| Release `if` | Pushed version tags starting with `v` | Branch/ref checks or another expression |
| Release `needs` | `test` | One job, multiple prerequisites, or no dependency |
| Release permission | `contents: write` | Least privilege required by a different publisher |
| Release command | `gh release create` | Draft/prerelease flags, notes, title, target options |

## References

- [GitHub Actions workflow syntax](https://docs.github.com/actions/using-workflows/workflow-syntax-for-github-actions)
- [Events that trigger workflows](https://docs.github.com/actions/using-workflows/events-that-trigger-workflows)
- [GitHub Actions expressions](https://docs.github.com/actions/learn-github-actions/expressions)
- [GitHub-hosted runners](https://docs.github.com/actions/using-github-hosted-runners/about-github-hosted-runners)
- [actions/checkout](https://github.com/actions/checkout)
- [actions/setup-python](https://github.com/actions/setup-python)
- [actions/upload-artifact](https://github.com/actions/upload-artifact)
- [GitHub CLI: `gh release create`](https://cli.github.com/manual/gh_release_create)
