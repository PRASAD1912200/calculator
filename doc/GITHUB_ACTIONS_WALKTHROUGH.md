# GitHub Actions CI/CD: Beginner's Visual Walkthrough

This hands-on guide follows a change from your computer to a GitHub Actions
test run and then to a public release. It uses this calculator project and its
real [CI/CD workflow](../.github/workflows/tests.yml).

> **What this pipeline does:** ordinary pushes and pull requests run tests.
> Pushing a version tag such as `v1.0.3`, or manually dispatching with a new
> version tag, runs tests and publishes a versioned ZIP as a GitHub Release
> only if they pass. It publishes a downloadable program; it does not host a
> running website or service.

## The whole journey at a glance

```text
Edit code
   |
   v
Commit and push a branch ------------------------+
   |                                              |
   v                                              v
GitHub sees a push                         Open a pull request
   |                                              |
   +------------------+---------------------------+
                      |
                      v
              CI test job on a
          temporary GitHub runner
                      |
            +---------+----------+
            |                    |
         Tests fail           Tests pass
            |                    |
     Read logs and fix            +----> Save test-output artifact
                                 |
                         Push a v1.0.3 tag
                                 |
                                 v
                     CI tests run again for tag
                                 |
                      Tests must pass first
                                 |
                                 v
                     CD packages the source ZIP
                                 |
                                 v
                     Public GitHub Release
```

## 1. Find the workflow and understand its parts

The workflow is a YAML file committed in the special GitHub folder
`.github/workflows/`. In this project it is
[`tests.yml`](../.github/workflows/tests.yml). GitHub scans this folder for
workflow files; an ordinary YAML file elsewhere is not automatically run.

Its main building blocks are:

| Workflow part | What it means here |
| --- | --- |
| `name` | The display name **Calculator CI/CD** in the Actions tab |
| `on` | Events that start a run: push, pull request, or manual dispatch |
| `jobs.test` | The CI job that checks out the code, sets up Python, and runs tests |
| `runs-on` | The computer image GitHub provides; this project uses `windows-latest` |
| `steps` | Ordered actions and commands inside a job |
| `jobs.release` | The CD job that packages and publishes a tagged version |
| `needs: test` | A dependency: the release job waits for a successful test job |
| `permissions` | What the workflow's temporary GitHub token can do |

An **event** starts a workflow **run**. A run contains one or more **jobs**.
A job runs on a **runner**, which is a computer. A job's **steps** run in
order on that runner. Jobs use separate runner environments; files from one
job are not automatically available to another. This release job therefore
checks out the tagged source again instead of assuming the test job's files
are still present.

## 2. How to start a normal CI run

### Option A: push a code change

From the project root in PowerShell:

```powershell
git status
git switch -c training/first-ci-change
# Edit a file and save it
git add SRC test
git commit -m "Make a calculator change"
git push -u origin training/first-ci-change
```

Pushing sends your committed branch to GitHub. Because the workflow listens
for `push`, GitHub queues a run for that commit. `git add` selects the files
for a commit; `git commit` records a snapshot locally; `git push` sends
commits and the branch to the remote repository. Uncommitted changes do not
trigger GitHub Actions.

To keep developing on `main` after this practice branch, switch back when
appropriate:

```powershell
git switch main
git pull
```

### Option B: open a pull request

After pushing a branch, open the repository in GitHub and choose **Compare &
pull request** (or go to **Pull requests > New pull request**). Select your
branch as the source and `main` as the base, then create the pull request.
The `pull_request` event starts the same test job. Inspect CI before merging.

### Option C: run it manually

In the repository:

1. Choose **Actions**.
2. Choose **Calculator CI/CD**.
3. Choose **Run workflow**.
4. Select a branch, enter a new release tag such as `v1.0.3`, and choose
   **Run workflow** again.

This tests the selected branch and, if tests pass, creates the new tag on that
commit and publishes the release. Do not reuse a tag that already exists.

## 3. Follow the CI run in GitHub

1. Open the repository's **Actions** tab:
   <https://github.com/PRASAD1912200/calculator/actions>
2. Select the **Calculator CI/CD** workflow.
3. Choose the newest run. Its title, event, branch or tag, commit, status, and
   start time help identify what caused it.
4. Open the run summary. Read the job graph from left to right. A normal
   branch push has a `test` job. A `v...` tag run has `test`, followed by
   **Publish GitHub Release**.
5. Choose a job to see its individual steps and logs.

The screenshots below show the actual successful `v1.0.0` run. GitHub's
layout can change; if yours looks different, use the labels and links in the
steps above.

![Successful tagged workflow run with test and release jobs and uploaded test output](images/actions-run.png)

*Figure 1. Run summary. The green success status means the jobs completed
successfully. The job graph shows that release publishing depends on testing.
The test-output artifact appears farther down the page.*

### What each test-job step does

| Step | What happens |
| --- | --- |
| **Set up job** | GitHub provisions and prepares the Windows runner. |
| **Check out source** | `actions/checkout` puts the triggering commit's repository files in the runner workspace. |
| **Set up Python** | `actions/setup-python` selects Python 3.11 for later commands. |
| **Run tests and save output** | PowerShell creates `reports`, runs unittest discovery, displays the output, and writes it to `reports\test-results.txt`. |
| **Upload test output** | `actions/upload-artifact` stores the report on the workflow run. |
| **Post ... / Complete job** | Actions perform their cleanup and GitHub finalizes the job status. |

![Steps in the successful test job](images/test-job-steps.png)

*Figure 2. Open the `test` job to see the ordered steps. Select **Run tests and
save output** to inspect its log.*

The test command is:

```powershell
python -m unittest discover -s test -p "test*.py"
```

`-s test` tells unittest to search the `test` directory; `-p "test*.py"`
selects matching test files. The workflow pipes standard error into the
captured output and uses PowerShell's `$LASTEXITCODE` to preserve Python's
success or failure result. This is important: **a red/failed test job stops
the release job**. Read the failing test's error in the job log, fix it, then
commit and push the fix to run CI again.

## 4. Get the CI test-output artifact

The test report is a **workflow artifact**. An artifact is a file saved from a
run so you can download it after GitHub discards the temporary runner. It is
not a file saved to your PC's drive and not the same thing as a release ZIP.

To download it:

1. Open the successful workflow run.
2. On its summary page, scroll down to **Artifacts**.
3. Select **calculator-test-output**. GitHub downloads a ZIP archive.
4. Extract it and open `test-results.txt`.

Artifacts expire according to the repository or organization retention
settings. The job logs and artifact are useful for debugging a particular
run; a published release is the shareable, versioned deliverable.

## 5. What a Git tag is, and why this project uses one

A Git **tag** is a name that points to a particular commit. A tag is not a
branch: it marks a version of the code rather than a moving line of future
development. The `v` convention makes versions easy to recognize:

- `v1.0.0`: first stable major version
- `v1.0.1`: a compatible patch or bug-fix release
- `v1.1.0`: a compatible minor feature release
- `v2.0.0`: a major version that may include breaking changes

Every push still runs CI. A pushed `v` tag makes the release job eligible; a
manual run also makes it eligible after the user supplies a new version tag.
The release job has `needs: test`, so it does not publish if testing fails.

You can inspect the first release's tag locally with:

```powershell
git fetch --tags
git show v1.0.0 --no-patch
```

The `v1.0.0` tag is already published. Do not try to reuse it for another
release; create a new version tag for each new release.

## 6. Publish the next release

For this example, use a new version such as `v1.0.3` only if that tag is still
unused. First commit and
push the code you want to release. Check the branch CI run in GitHub and
confirm it passes:

```powershell
git status
git switch main
git pull
# Make and test the changes you intend to release
python -m unittest discover -s test -p "test*.py"
git add SRC test doc
git commit -m "Describe the release change"
git push origin main
```

Then create an **annotated tag** for that committed version and push the tag:

```powershell
git tag -a v1.0.3 -m "Release v1.0.3"
git show v1.0.3 --no-patch
git push origin v1.0.3
```

Why two pushes? The first pushes the branch commit and runs normal CI. The
second sends the tag that identifies the exact release commit and starts the
tagged workflow run. That run tests the tagged commit again, so the published
package is gated on tests for precisely the version being released.

After pushing the tag:

1. Open **Actions** and select the run whose ref is `v1.0.3`.
2. Wait for `test` to succeed.
3. Confirm **Publish GitHub Release** starts afterward and succeeds.
4. Open **Releases** and select the new release.
5. Download the `calculator-v1.0.3.zip` asset from **Assets**.

Use a tag that does not already exist. If you make a mistake before pushing
the tag, you can correct it locally. If a release with that version has
already been published, use a new version rather than silently replacing the
published version.

## 7. Understand the CD/release job

The release job runs on a fresh Windows runner, after the test job:

1. **Condition:** the release job runs for pushed `v*` tags or a manual
   dispatch. Branch pushes and pull requests only run tests.
2. **Dependency:** `needs: test` waits for tests and blocks publishing on
   failure.
3. **Permission:** the release job alone receives `contents: write` so it can
   create a release. The test job uses read-only contents permission.
4. **Package:** PowerShell stages only the Python source files and README,
   excluding tests and `__pycache__`, then creates a version-named ZIP.
5. **Publish:** for a pushed tag, GitHub CLI publishes that tag. For a manual
   run, it creates the supplied new tag on the tested commit. Both paths
   generate release notes and attach the ZIP.

`GH_TOKEN: ${{ github.token }}` uses GitHub's short-lived, run-specific token.
There is no personal access token in the repository. Repository Actions
settings must allow the workflow's `contents: write` permission; otherwise the
release creation step will fail and its log explains the denied permission.

![Assets on the public v1.0.0 GitHub Release](images/release-assets.png)

*Figure 3. The public release page lists the workflow-generated calculator
ZIP along with GitHub's automatic source archives.*

The public release page is:
<https://github.com/PRASAD1912200/calculator/releases/tag/v1.0.0>.
Anyone can download the ZIP. Public availability is different from a software
license: add a suitable license if you want to grant reuse or redistribution
rights.

## 8. Which output should I use?

| Output | Where to find it | Use |
| --- | --- | --- |
| Step log | Actions run > job > step | Diagnose what the runner did or why a command failed |
| `calculator-test-output` | Actions run > **Artifacts** | Download the test console output for that specific run |
| `calculator-v1.0.0.zip` | Repository > **Releases** > release > **Assets** | Share or download the versioned calculator source package |
| GitHub source archive | Release > **Assets** | Download the whole tagged repository source snapshot |

The run artifact has retention limits; the release is intended as a
versioned, shareable download. Neither is a persistent folder on the runner or
your computer.

## 9. Troubleshooting checklist

- **No run appears:** confirm the commit or tag was pushed to the correct
  repository and the workflow exists in `.github/workflows/` on the pushed
  ref.
- **Workflow is disabled:** open **Actions** and enable workflows for the
  repository if GitHub prompts you.
- **Tests fail:** open the `test` job, select **Run tests and save output**,
  read the traceback, fix the code or test, then push another commit.
- **Release job is skipped:** a branch push or pull-request run does not
  publish. Push a new tag starting with `v`, or manually dispatch with a new
  release tag, and make sure tests pass.
- **Release job fails on GitHub CLI:** inspect the **Create public release**
  step and repository Actions permissions. The workflow needs the job-scoped
  `contents: write` permission.
- **Tag push says the tag already exists:** choose the next unused version.
  A release tag identifies an immutable version; don't casually move or reuse
  one.
- **An annotation says an action runtime is deprecated:** this is a
  maintenance warning, not necessarily a test failure. Check the job's final
  green or red status separately, then update actions deliberately.
- **Cannot find a download:** run artifacts are on the Actions run page;
  versioned packages are on the Releases page.

## Further reading

- [Detailed trigger, runner, and workflow reference](GITHUB_ACTIONS_CI.md)
- [Project README and local test commands](README.md)
- [Official workflow syntax](https://docs.github.com/actions/using-workflows/workflow-syntax-for-github-actions)
- [Official GitHub Actions documentation](https://docs.github.com/actions)
