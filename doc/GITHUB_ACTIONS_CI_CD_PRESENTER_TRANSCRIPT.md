# Presenter Transcript: GitHub Actions CI/CD for Beginners

**Audience:** DevOps beginners  
**Suggested duration:** 12-15 minutes, plus questions  
**Companion slides:** `GITHUB_ACTIONS_CI_CD_Beginners.pptx`  
**Demo repository:** <https://github.com/PRASAD1912200/calculator>

This is a natural-language script to accompany the slide deck. The wording is
intentionally conversational. Feel free to pause for questions and adapt the
examples to your audience.

## Slide 1 — From Git push to public release

**Say:**

"Hello everyone. Today we are going to follow one small code change all the
way from a developer's computer to a tested, downloadable release. We will
use a basic calculator project, so we can focus on understanding the pipeline
instead of learning a complicated application.

"By the end, you should be able to explain what starts a GitHub Actions run,
what a runner does, how tests decide whether a release can happen, and where
to download the result. This repository already has a working example, so
we can connect the explanation to something real."

**Transition:** "Let's first define the few words we will use."

## Slide 2 — First, learn the vocabulary

**Say:**

"Think of a workflow as a set of written instructions. In this project those
instructions are in a YAML file inside `.github/workflows`.

"An event, such as a push, tells GitHub to start following those instructions.
Each execution is called a run. A run contains jobs. A job runs on a runner,
which is the computer doing the work. Steps are the individual actions and
commands inside a job.

"An artifact is a file saved from a run so we can download it later. Keep that
word separate from a release: our test report is an artifact; the calculator
ZIP is a release asset."

**Ask:** "Which word means the computer that executes a job?"  
**Expected answer:** "Runner."

## Slide 3 — CI and CD are related, but different

**Say:**

"CI means continuous integration. Every time we share a change, we
automatically check it—in this example, by running the calculator tests.

"CD here means continuous delivery: after the tests pass, we prepare a
versioned package and make it available as a GitHub Release. We are not
automatically installing it onto a production server. The release is a
downloadable ZIP, not a running website.

"The key safety idea is the gate in the middle: if tests fail, publishing
must wait. In our workflow that dependency is written as `needs: test`."

## Slide 4 — Find the workflow file

**Say:**

"Let's open `.github/workflows/tests.yml`. GitHub looks in this special
folder for workflow definitions. The file starts with a display name and a
list of triggers. Under `jobs`, we have one job for testing and one for
releasing.

"The `test` job says `runs-on: windows-latest`. That asks GitHub for a
GitHub-hosted Windows runner. The `release` job has both a condition and a
dependency: it is for a version tag starting with `v`, and it needs the test
job to succeed first.

"You do not need to memorize all of YAML today. Follow the nesting: workflow,
events, jobs, and then steps."

**Point out:** `on`, `jobs`, `runs-on`, `steps`, `needs`, and `permissions`.

## Slide 5 — What starts a run?

**Say:**

"This workflow listens for three events. A push means a commit or tag was
sent to GitHub. A pull request means someone is asking to merge changes into
another branch. A manual dispatch lets us start a test and release from the
Actions tab by supplying a new version tag.

"All three can run the test job. A normal branch push or pull request does
not publish a release. A pushed tag like `v1.0.1`, or a manual run with a new
release tag, makes the release job eligible, but it still cannot run until
tests pass.

"This is why we always ask two questions when looking at a run: what event
started it, and which branch or tag did it test?"

**Transition:** "Now let's follow the run onto its temporary computer."

## Slide 6 — What happens on the runner?

**Say:**

"GitHub creates a fresh Windows runner for the job. First checkout downloads
the exact repository commit into the runner's workspace. Next,
`setup-python` selects Python 3.11.

"Then the PowerShell step runs `python -m unittest discover -s test -p
'test*.py'`. In plain language, that means: use Python's built-in test
runner, search the `test` folder, and run files whose names start with
`test`.

"A successful command returns exit code zero. A failing test returns a
non-zero exit code. The workflow preserves that exit code so GitHub marks the
job as failed instead of accidentally showing success."

**Ask:** "Does a command running without a visible error always mean tests
passed?"  
**Expected answer:** "No. Check the test result and job status."

## Slide 7 — Pass, fail, logs, and artifacts

**Say:**

"A green check means the job succeeded. A red cross means something failed.
When it fails, open the job, expand the failing step, and read the first
useful error message. Fix the problem, commit the fix, and push again.

"The workflow also saves the test output as `reports/test-results.txt`.
GitHub uploads that file as the `calculator-test-output` artifact. An
artifact is downloadable from the run; it does not live permanently on the
runner's disk. GitHub deletes the temporary runner after the job is done.

"Also notice that the artifact and release package have different purposes.
The artifact helps us inspect a run. The release package is a versioned file
we share with users."

## Slide 8 — Find the run in GitHub

**Say while showing the slide screenshot:**

"Here is the real tagged run in this repository. In GitHub, open the
repository, choose **Actions**, then choose **Calculator CI/CD**. Select the
run you want to inspect.

"At the top you can see the status and the commit or tag that started the
run. In the graph, the test job comes first. For a version tag, the release
job follows it. Select a job to see its steps and logs.

"This screenshot is a real successful `v1.0.0` run. GitHub's page design can
change, but the important items are the run title, event, ref, status, jobs,
and artifacts."

**Demo:** Open
<https://github.com/PRASAD1912200/calculator/actions/runs/51912246634>.
Select `test`, then select **Run tests and save output**.

## Slide 9 — Tags name a version of the code

**Say:**

"A Git tag is a label attached to one exact commit. Unlike a branch, it does
not move forward as new work is added. We use version-like names:
`v1.0.0`, `v1.0.1`, and `v1.1.0`.

"The first number is the major version, the second is the minor version, and
the third is the patch version. For this beginner project, remember the
practical rule: use a new, unused tag for every release.

"Use a new tag that has not already been published. Our example will use
`v1.0.3`; first check that this tag is still unused."

## Slide 10 — Publish a new release

**Say while showing the commands:**

"First, commit and push the code you want to release. That push gives us an
ordinary CI run, so we can check that the branch is healthy.

"Alternatively, use **Actions > Calculator CI/CD > Run workflow**. Select the
branch, enter a new version tag such as `v1.0.3`, and start the run. The test
job checks the selected commit; only after it passes does the workflow create
the tag and release.

"For automatic publishing, create an annotated tag pointing at the commit and
push the tag. That tag push starts a workflow run which tests the tagged
commit before publishing."

**Explain each command:**

- "`git tag -a` creates an annotated version tag with a message."
- "`git show` lets us confirm which commit the tag points to."
- "`git push origin v1.0.3` sends the tag to GitHub and triggers the tag run."

**Caution:** "`v1.0.3` is a teaching example. Check that a version is unused
before pushing it."

## Slide 11 — What the release job actually does

**Say:**

"The release job has three important safety controls. It runs only for a
pushed `v` tag or a manual release run with a new version tag. `needs: test`
waits for successful tests. And the job receives `contents: write` only
because creating a GitHub Release requires write access.

"It stages the tested Python source and README, creates a ZIP, and runs GitHub
CLI to publish the release. For manual releases, the new tag points at the
selected and tested branch commit."

"The workflow uses GitHub's temporary `github.token`; it does not store a
personal access token in the source code. Keeping permissions narrow is an
important DevOps and security habit."

**Ask:** "What happens to the release job if tests fail?"  
**Expected answer:** "It does not publish; the test dependency blocks it."

## Slide 12 — Download the public release

**Say while showing the screenshot:**

"After both jobs succeed, open the repository's **Releases** page and choose
the version. Under **Assets**, select `calculator-v1.0.0.zip`.

"That package is public and downloadable. GitHub also supplies source
archives automatically, but our workflow-generated ZIP is the named
calculator package.

"To be precise, this is software delivery as a downloadable package. We are
not deploying a web server. And public download access is not the same as a
license granting reuse rights."

**Demo:** Open
<https://github.com/PRASAD1912200/calculator/releases/tag/v1.0.0> and point
to the **Assets** list.

## Slide 13 — Review, troubleshoot, and practice

**Say:**

"Let's recap the whole path. A developer commits and pushes, pushes a version
tag, or manually starts a run with a new version tag. GitHub checks out the
code, sets up Python, and runs tests. It saves the report. A pushed version
tag or a manual release request unlocks publishing only after tests pass.

"When something goes wrong, check the event and ref first, then the job
status, then the failing step's log. If there is no release, ask whether this
was a `v` tag and whether tests passed. If you need the test output, look in
the run's **Artifacts** section; if you need the shareable package, look under
**Releases**.

"For practice, tell me what you expect if we push a branch, if a test fails,
and if we push a new version tag."

**Expected responses:**

- "A branch push runs CI tests."
- "A failing test prevents release publishing."
- "A `v` tag runs tests and, if they pass, publishes a release."

**Close:** "You don't become an expert by memorizing this YAML. You become
confident by tracing runs, making a safe change, reading a failure, fixing
it, and watching the pipeline prove the fix."

## Quick presenter checklist

- Open the [repository](https://github.com/PRASAD1912200/calculator).
- Open the [successful v1.0.0 Actions run](https://github.com/PRASAD1912200/calculator/actions/runs/51912246634).
- Be ready to select the `test` job and open a step log.
- Open the [v1.0.0 release](https://github.com/PRASAD1912200/calculator/releases/tag/v1.0.0).
- Do not push the already-published `v1.0.0` tag again.
- Allow time for questions; avoid creating a new release during the live
  session unless learners are prepared to publish it publicly.
