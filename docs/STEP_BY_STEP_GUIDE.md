# CI/CD Labs: Complete Step-by-Step Guide

This guide goes with the ready-made repository in this folder. It contains a small **Notes API** (Python/Flask), 44 unit tests, Docker files, four GitHub Actions workflows, a k6 load test and report templates. Follow the labs in order. **You must still do the GitHub clicks, take the screenshots and write the answers in your own words**, because you may be asked to explain every file.

## 0. Before you start

**Accounts and tools**

| Need | Why | Check |
|---|---|---|
| GitHub account | repo, Actions, ghcr.io | log in |
| Git | version control | `git --version` |
| Python 3.11 or 3.12 | run the app and tests | `python --version` |
| Docker Desktop (or Docker Engine) | Labs 4-6 | `docker run hello-world` |
| k6 | Lab 5 | `k6 version` (install: `brew install k6`, `choco install k6`, or use `docker run --rm -i grafana/k6 run - <script.js`) |
| GitHub CLI `gh` (optional) | triggering the rollback from a terminal | `gh --version` |
| A second GitHub account or a partner | fork test in Lab 6 | |

**Make the repository public.** Branch protection, required reviewers on environments and secret scanning are free on public repos but limited on private repos of free accounts. A public repo is the simplest way to get every feature in these labs.

**Project layout**

```
.
├── app.py                          the Notes API
├── requirements.txt / requirements-dev.txt
├── setup.cfg                       flake8, pytest, coverage settings
├── tests/test_app.py               44 tests
├── Dockerfile / .dockerignore
├── scripts/smoke_test.sh           health/info/create-note check used by CI and deploy
├── loadtest/load.js                k6 script (scenarios: ci, baseline, stress, spike, soak)
├── .github/
│   ├── workflows/ci.yml            Labs 2, 3, 4B, 5: test, audit, docker-build, load-test
│   ├── workflows/publish.yml       Lab 4C: push image to ghcr.io
│   ├── workflows/deploy.yml        Lab 6C: staging, approval, production (also the rollback tool)
│   ├── workflows/nightly.yml       Lab 7: scheduled run
│   ├── workflows/secrets-demo.yml  Lab 6A: delete after the lab
│   ├── actions/deploy/action.yml   reusable deploy + smoke test step
│   ├── dependabot.yml
│   └── pull_request_template.md
├── docs/starter_app.py             the small app used for your very first commit
├── README.md, PIPELINE.md, LAB_REPORT.md
```

**Replace placeholders:** search the project for `YOUR_USER/YOUR_REPO` and put your real GitHub user and repository name (use lowercase for the Docker image name).

**How to work:** the repo contains the *final* version of everything. To make your history look like the real workflow, you add things **lab by lab, each on its own branch and pull request**, as described below. Do not copy everything into the first commit.

---

## Lab 1: Git workflow and pull requests

### Step 1: Create the repo and push the starter app (the only direct push to main)

1. On GitHub: **New repository** -> name e.g. `notes-api` -> Public -> *do not* add README/.gitignore (you have your own) -> Create.
2. Locally:

```bash
mkdir notes-api && cd notes-api
git init -b main
cp /path/to/project/docs/starter_app.py app.py     # minimal app: /health, /info, GET+POST /notes
cp /path/to/project/requirements.txt .
cp /path/to/project/.gitignore .
cp /path/to/project/README.md .                    # edit YOUR_USER/YOUR_REPO
git add .
git commit -m "Add starter Notes API with health, info and notes endpoints"
git remote add origin https://github.com/YOUR_USER/notes-api.git
git push -u origin main
```

### Step 2: Protect main

GitHub -> **Settings -> Rules -> Rulesets -> New ruleset -> New branch ruleset**:

- Name: `protect-main`, Enforcement: **Active**
- Target branches: **Add target -> Include default branch**
- Tick **Restrict deletions**, **Block force pushes**
- Tick **Require a pull request before merging**; with a partner set *Required approvals* to 1
- Create

(Older UI: **Settings -> Branches -> Add branch protection rule**, pattern `main`, tick *Require a pull request before merging*.)

Also: **Settings -> General -> Pull Requests**: keep all three merge buttons enabled and tick **Automatically delete head branches**.

Test it: `git commit --allow-empty -m "x" && git push` must be rejected. Delete that commit with `git reset --hard origin/main`.

### Step 3: Three feature branches = three PRs

Copy each block from the final `app.py` into your starter `app.py`.

**PR 1: `feature/add-search`** (copy the `search_notes` function)

```bash
git switch -c feature/add-search
# paste the @app.get("/notes/search") block from the final app.py
python app.py          # try: curl "localhost:8000/notes/search?q=milk"
git add app.py
git commit -m "Add /notes/search endpoint with case-insensitive matching"
git push -u origin feature/add-search
```

Open the PR on GitHub (the link appears in the push output). Example description:

> **What:** adds `GET /notes/search?q=` that matches title or body, case-insensitive.
> **Why:** users could not find notes once the list grew.
> **How tested:** ran the app locally, created three notes, searched with upper and lower case and an empty `q` (returns 400).

**PR 2: `feature/get-and-delete-note`**: copy `get_note` and `delete_note`, add `import hmac` at the top. Commit: `Add read and delete note endpoints with optional API key`.

**PR 3: `feature/add-fib-endpoint`**: copy `MAX_FIB`, `fib()` and `fibonacci()`. Commit: `Add slow Fibonacci endpoint for load testing`.

### Step 4: Create a merge conflict on purpose

```bash
git switch main && git pull
git switch -c docs/readme-title-a
# edit README line 1 of the description to:  "A tiny notes service."
git commit -am "Describe the app as a tiny notes service" && git push -u origin docs/readme-title-a

git switch main
git switch -c docs/readme-title-b
# change THE SAME LINE to:  "A simple REST API for storing notes."
git commit -am "Describe the app as a simple REST API for notes" && git push -u origin docs/readme-title-b
```

Open both PRs. **Merge A.** PR B now shows "This branch has conflicts". Take the screenshot, then resolve locally:

```bash
git switch docs/readme-title-b
git fetch origin
git merge origin/main            # CONFLICT in README.md
# open README.md, you will see <<<<<<< HEAD ... ======= ... >>>>>>> origin/main
# edit it to the sentence you want, remove the markers
git add README.md
git commit -m "Resolve README conflict: combine both descriptions"
git push
```

Then merge PR B. Describe in your report what you kept and why.

### Step 5: Try all three merge options

Use a different one per PR, e.g. PR1 **Create a merge commit**, PR2 **Squash and merge**, PR3 **Rebase and merge**. Afterwards `git log --oneline --graph --all` shows the difference:

| Option | History result |
|---|---|
| Merge commit | all branch commits kept + one extra merge commit (branching visible in the graph) |
| Squash and merge | all commits of the branch become **one** new commit on main |
| Rebase and merge | commits replayed one by one on top of main: linear history, **new SHAs**, no merge commit |

### Step 6: Clean up and capture the log

```bash
git switch main && git pull --prune
git branch -d feature/add-search            # repeat for each local branch (use -D after squash/rebase merges)
git log --oneline --graph --all
```

Paste the output in the report. Screenshots: the ruleset, the merged-PR list (`Pull requests -> Closed`), the conflict.

### Answers to understand (write in your own words)

- **Why not commit to main?** main must always be deployable. Direct commits skip review and automated checks, so one mistake can break everyone and production; PRs give a review point, a record of why, and an easy revert.
- **Merge options:** *merge commit* preserves exact history and who merged what (long-lived or collaborative branches). *Squash* gives one clean commit per feature (noisy "wip" commits, small features; the default choice for most teams). *Rebase and merge* gives a linear history without a merge commit (small, clean, well-structured commits you want kept individually).

---

## Lab 2: Continuous Integration

### Step 1: Branch

```bash
git switch main && git pull
git switch -c feature/add-ci
```

### Step 2: Add tests and tooling

Copy into your repo: `tests/test_app.py`, `requirements-dev.txt`, `setup.cfg`.

```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
pytest -v
flake8 .
```

The tests cover **normal** cases (create/read/search/delete), **edge** cases (empty and whitespace title, 100/101-character titles, special characters such as `<b>Héllo & 你好</b>`, `limit=0`, `fib(0)`), and **error** cases (non-JSON body, JSON list, wrong types, bad API key, unknown route, wrong method). Read each test, you must be able to explain them.

### Step 3: First workflow

Create `.github/workflows/ci.yml`. For Lab 2 only the first job is needed (the file in the project already contains the later jobs; you can add them lab by lab):

```yaml
name: CI
on:
  push:
    branches: [main]
  pull_request:
    branches: [main]
permissions:
  contents: read
jobs:
  test:
    name: Test (Python 3.12, ubuntu-latest)
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: pip install -r requirements-dev.txt
      - run: flake8 .
      - run: pytest
```

```bash
git add . && git commit -m "Add unit tests and CI workflow with lint and pytest"
git push -u origin feature/add-ci
```

Open the PR. **Actions tab** -> click the run -> click the job -> expand each step. Screenshot the green run.

### Step 4: Make it fail on purpose

In the same branch:

```bash
# change an assertion in tests/test_app.py, e.g. {"status": "ok"} -> {"status": "OK"}
git commit -am "Break health test on purpose to see CI fail" && git push
```

Screenshot the red run and the log of the failing step (it shows the assertion diff). Fix it:

```bash
git revert HEAD --no-edit && git push        # or edit the test back
```

Also try a lint failure: add `import sys` (unused) to `app.py`; flake8 reports `F401 'sys' imported but unused`.

### Step 5: Merge, then require the check

1. Merge the PR (the workflow now exists on main).
2. **Settings -> Rules -> your ruleset -> Require status checks to pass**, add the check named `Test (Python 3.12, ubuntu-latest)` (it only appears in the search box once the job has run at least once). Tick *Require branches to be up to date* if you like.
3. Prove it: open a PR that breaks a test -> the **Merge** button is blocked with "Required statuses must pass".

### Step 6: Badge

The README already has the badge line; make sure `YOUR_USER/YOUR_REPO` is replaced. Use a PR for that too.

### Answers

- **Triggers:** `push` to `main` and `pull_request` targeting `main`.
- **Without `pull_request`:** tests would only run after code already reached main, so broken code would be merged before anyone knows, and the required check on PRs would never report (PRs would be stuck or unprotected).
- **Job vs step:** a job runs on its own fresh runner (VM) and jobs run in parallel unless `needs` is used; steps are the sequential commands/actions inside one job and share that runner's filesystem.

---

## Lab 3: Improving tests and the pipeline

Branch: `git switch -c feature/improve-ci`.

1. **Coverage + threshold.** Locally: `pytest --cov --cov-report=term-missing` (shows missing lines). In the workflow: `pytest --cov --cov-report=xml --cov-fail-under=85`. To *see* the failure, temporarily set `--cov-fail-under=99`, push, screenshot, set back. The provided tests should comfortably exceed 85% (check your own number in the report).
2. **Failure tests** already exist: `test_create_note_rejects_invalid_input` (400), `test_delete_requires_correct_api_key_when_configured` (401), `test_get_missing_note_returns_404`, `test_fib_too_large_is_rejected`. List them in the report.
3. **Matrix:**
   ```yaml
   strategy:
     fail-fast: false
     matrix:
       os: [ubuntu-latest]            # add windows-latest / macos-latest only if your app must support them
       python-version: ["3.11", "3.12"]
   runs-on: ${{ matrix.os }}
   ```
   After this the check names change to `Test (Python 3.11, ubuntu-latest)` and `Test (Python 3.12, ubuntu-latest)`: **update the required checks** in your ruleset (remove the old name, add both new ones).
4. **Cache timing.** First push *without* caching: note the run's total time and the *Install dependencies* step time. Then add `cache: pip` (+ `cache-dependency-path`) under `setup-python`. The first run after adding it is a cache miss (it saves the cache); **re-run** the workflow and note the second run's times. Fill the table in the report. For a tiny app the saving is a few seconds; say so honestly.
5. **Artifact.** The `upload-artifact` step stores `coverage.xml`. On the run summary page scroll to **Artifacts** and download it. Screenshot.
6. **Job dependency.** `dependency-audit` has `needs: test`. Open the run summary and screenshot the graph (jobs connected by arrows). If `test` fails, the dependent job shows as skipped.
7. **Mutation check by hand** (change code, tests should fail, then undo):

   | Mutation in `app.py` | Do tests fail? |
   |---|---|
   | `len(title) > MAX_TITLE` -> `>=` | yes (`test_create_note_accepts_maximum_lengths`) |
   | `if limit < 1` -> `if limit < 0` | yes (`limit=0` case) |
   | `if n > MAX_FIB` -> `>=` | **no.** Only `/fib/36` is tested, the boundary 35 is not |

   For the third, add a test that proves the boundary without waiting for `fib(35)`:
   ```python
   def test_fib_limit_boundary(client):
       with patch.object(app_module, "MAX_FIB", 5):
           assert client.get("/fib/5").status_code == 200
           assert client.get("/fib/6").status_code == 400
   ```
   Re-run the mutation; now it fails. Record this in your report.

### Answers

- **Several versions:** your users and servers run different versions; a feature or dependency can behave differently or be removed; the matrix finds that before users do.
- **Cache vs artifact:** a cache is reused *between* runs to make them faster (dependencies, keyed by file hash; may be deleted any time; not meant to be downloaded). An artifact is an *output* of a run that you keep and download or pass to another job (reports, binaries).
- **100% coverage?** No. It only means every line was *executed*, not that the results were *checked* or that all inputs and combinations were tested; the mutation experiment above is proof.

---

## Lab 4: Containers and Docker

### Part A: Run locally

```bash
git switch main && git pull && git switch -c feature/add-docker
# add Dockerfile and .dockerignore from the project
docker build -t notes-api .
docker run -d --name notes-api -p 8000:8000 notes-api
curl localhost:8000/health         # or open http://localhost:8000/health in the browser
docker ps
docker images
docker logs notes-api
docker exec notes-api whoami       # prints: appuser
docker exec -it notes-api sh       # look around, type exit
```

Screenshot the commands and the browser.

**Layer caching experiment**

```bash
docker build -t notes-api .        # note the timings
# add a comment line to app.py
docker build -t notes-api .        # "pip install" layer says CACHED; only COPY app.py and later layers rebuild
# now change requirements.txt (add a blank line change is not enough, add a comment) and rebuild: pip install runs again
```

The Dockerfile copies `requirements.txt` and installs **before** copying the code, so code edits (frequent) do not re-install dependencies (rare).

**Non-root:** `USER appuser` in the Dockerfile. If the app is compromised, the attacker does not get root inside the container, which limits damage to the container file system and reduces the chance of a container escape or of modifying system files.

Stop it: `docker rm -f notes-api`.

### Part B: Build in CI

The `docker-build` job in `ci.yml` has `needs: test`, builds the image, starts it, and runs `scripts/smoke_test.sh` (waits for `/health`, checks `/info` shows the commit SHA, creates a note). Add the job and `scripts/smoke_test.sh`, push, and screenshot the green job. On Linux/macOS make the script executable before committing: `chmod +x scripts/smoke_test.sh && git add --chmod=+x scripts/smoke_test.sh`.

### Part C: Publish

1. Add `.github/workflows/publish.yml` (triggers on `push` to `main`, permissions `contents: read` and `packages: write` only).
2. Merge the PR. Open **Actions -> Publish Image** and watch it run.
3. Your repo's front page -> right sidebar **Packages** -> your image shows tags `latest` and the 40-character SHA.
4. Pull it on your machine. New packages are **private** by default, so either make it public (**Package settings -> Danger zone -> Change visibility**) or log in:
   ```bash
   echo YOUR_PAT | docker login ghcr.io -u YOUR_USER --password-stdin    # PAT with read:packages
   docker pull ghcr.io/YOUR_USER/notes-api:latest
   docker run -p 8000:8000 ghcr.io/YOUR_USER/notes-api:latest
   ```
   Check `curl localhost:8000/info`: `version` equals the commit SHA.

### Answers

- **Image vs container:** an image is the read-only template (layers: OS files, Python, your code); a container is a running (or stopped) instance of an image with its own writable layer and process. One image can start many containers.
- **SHA tag:** `latest` moves with every build, so you can't tell what is running or go back. The SHA tag is immutable and traces the image to the exact commit, which makes deployments reproducible and rollbacks possible.
- **Token:** `secrets.GITHUB_TOKEN`. GitHub creates it automatically at the start of every workflow run and revokes it at the end; you did not create or store it. Its power is limited by the `permissions:` block (here `packages: write`).

---

## Lab 5: Load testing

Tool: **k6**. Script: `loadtest/load.js` calls `/health`, `POST /notes`, `GET /notes`, `/notes/search` and `/fib/N` with a 1 s think time and has **thresholds** (the performance goals).

### Steps 1-2: Baseline

```bash
docker run -d --name notes-api -p 8000:8000 notes-api
k6 run -e SCENARIO=baseline loadtest/load.js
```

From the end summary record: `http_req_duration` **avg** and **p(95)**, `http_reqs` **rate (req/s)**, `http_req_failed` **rate (error rate)**. Write down your computer specs, since results depend on them. Run k6 on the same machine and results are affected by sharing CPU; mention that in the report.

If k6 runs inside Docker on Mac/Windows use `-e BASE_URL=http://host.docker.internal:8000`.

### Step 3: Find the breaking point

Use the stress scenario (10 -> 25 -> 50 -> 100 -> 200 -> 400 VUs, 30 s each), or run the baseline repeatedly with `--vus N --duration 30s` overrides if you prefer clean per-step numbers:

```bash
for v in 10 25 50 100 200; do
  echo "== $v VUs"; docker restart notes-api >/dev/null; sleep 2
  k6 run -e SCENARIO=baseline --stage 5s:$v,30s:$v,5s:0 loadtest/load.js 2>&1 | grep -E "http_req_duration|http_reqs|http_req_failed"
done
```

Fill the table. The breaking point is the step where p95 passes your goal or errors appear. To make `/fib` heavier use `-e FIB_N=27`.

### Step 4: Spike and soak

```bash
k6 run -e SCENARIO=spike loadtest/load.js     # 5 -> 200 users in 10 s
k6 run -e SCENARIO=soak  loadtest/load.js     # 20 users for 8+ minutes
```

Describe what you see: latency during the jump and recovery afterwards; during the soak whether latency or memory (`docker stats`) drifts upward (the notes list grows in memory).

### Step 5: Goals (write in the report)

> 95% of requests complete in under 500 ms and the error rate stays below 1% at 5 virtual users (CI) and at the 10 VU baseline.

### Steps 6-7: Pipeline job + artifact

`load-test` in `ci.yml` builds and starts the container, installs k6 with `grafana/setup-k6-action`, runs the 1-minute `ci` scenario, and uploads `load-results.json`. If a threshold is crossed k6 exits non-zero and the job turns red. Prove it once: set `p(95)<1` temporarily, push, screenshot the red job, then restore.

### Step 8: Find, fix and re-measure a performance problem

The slow part is `/fib/N`: the naive recursion recomputes the same values exponentially.

1. Measure **before** with a heavy value: `k6 run -e SCENARIO=baseline -e FIB_N=30 loadtest/load.js` (record table).
2. Branch `fix/cache-fibonacci`, change `app.py`:
   ```python
   from functools import lru_cache

   @lru_cache(maxsize=None)
   def fib(n):
       ...
   ```
   (the function body stays the same). Rebuild the image, restart the container, measure **after** with the same command.
3. Open a PR; CI runs the tests (they still pass) and the load test. Include the before/after table in the PR and in `LAB_REPORT.md`.

### Answers

- **Load** = expected normal/peak traffic to check goals. **Stress** = keep increasing until it breaks, to find the limit and how it fails. **Spike** = a sudden huge jump (e.g. a viral link) and recovery. **Soak/endurance** = moderate load for hours to expose leaks and slow degradation.
- **p95 vs average:** averages hide the slow tail. If 5% of users wait 5 seconds the average can still look fine. p95 says "95% of requests were at least this fast", which matches what real users experience.
- **Risks on production/shared servers:** you can cause a real outage, slow other users or teams, corrupt or fill real data (this test creates notes), trigger alarms, rate limits or cloud bills, and may violate hosting terms. Use an isolated copy of the environment.

---

## Lab 6: Secrets, environments and deployment

### Part A: Secrets and variables

1. The app already reads `APP_API_KEY` (secret) and `APP_ENV` (setting) with `os.getenv`. Nothing sensitive is in the code.
2. Locally and in Docker:
   ```bash
   APP_API_KEY=local-test-key python app.py &
   curl -X POST -H "Content-Type: application/json" -d '{"title":"t"}' localhost:8000/notes
   curl -i -X DELETE localhost:8000/notes/1                            # 401
   curl -i -X DELETE -H "X-API-Key: local-test-key" localhost:8000/notes/1   # 204

   docker run -d -p 8000:8000 -e APP_ENV=local -e APP_API_KEY=local-test-key notes-api
   curl localhost:8000/info      # api_key_configured: true (the key itself is never shown)
   ```
3. **Settings -> Secrets and variables -> Actions**: tab **Secrets -> New repository secret** `APP_API_KEY` = any value; tab **Variables -> New repository variable** `APP_ENV_NAME` = `ci`.
4. Run `.github/workflows/secrets-demo.yml` (add it on a branch and open a PR, or use *Run workflow*). In the log the variable appears in plain text and the secret appears as `***`. Screenshot it, then **delete the demo workflow** in a follow-up PR.
5. Why never print secrets even though they are masked: masking only matches the exact text, so `echo $KEY | base64`, splitting the characters or writing it to a file defeats it; logs are readable by others and kept for days; artifacts, error messages and third-party tools can leak the value; and anyone who can edit a workflow could do it, so secrets must be treated as readable by whatever code runs with them.
6. **Check the repo for credentials:**
   ```bash
   git log -p --all | grep -inE "api[_-]?key|password|secret|token|BEGIN .*PRIVATE" | head
   docker run --rm -v "$PWD:/repo" zricethezav/gitleaks:latest detect --source /repo -v     # optional scanner
   ```
   Matches in `app.py` for the *name* `APP_API_KEY` and in tests with fake values like `topsecret` are fine: they are not real credentials. Turn on **Settings -> Code security -> Secret scanning + Push protection**.

### Part B: Environments

1. **Settings -> Environments -> New environment**: `staging`, then `production`.
2. In each, **Add environment secret** `APP_API_KEY`: staging = `staging-key-111`, production = `prod-key-222` (use different random values).
3. In `production`: tick **Required reviewers**, add yourself (or your partner). Leave **Prevent self-review** unticked if you work alone. Save protection rules.
4. Add environment variables: `DEPLOY_MODE` = `simulate` (in both). For a real deployment later also `APP_URL` and secret `DEPLOY_HOOK_URL`.

### Part C: Deployment

1. Add `.github/workflows/deploy.yml` and `.github/actions/deploy/action.yml` and `scripts/smoke_test.sh` in a PR and merge it. (`workflow_run` workflows only run from the **default branch**, so deploy.yml must be on main first.)
2. How it works: after **Publish Image** succeeds -> `deploy-staging` runs automatically, deploys the image tagged with the commit SHA and smoke-tests it -> `deploy-production` is bound to the `production` environment, so GitHub pauses with **"Review deployments"** until a reviewer approves -> deploys the *same SHA* and smoke-tests again.
3. **Simulated mode (default, no external account):** the runner pulls `ghcr.io/<repo>:<sha>`, runs it with the environment's `APP_ENV` and `APP_API_KEY`, and `smoke_test.sh` checks `/health`, that `/info` reports the right commit SHA and environment, and that a note can be created. Any failure fails the workflow.
4. **Real deployment (optional, e.g. Render):** create a Web Service from an existing image `ghcr.io/YOUR_USER/notes-api:latest` (make the package public so Render can pull it), one service for staging and one for production. Copy each service's **Deploy Hook** URL into the matching environment secret `DEPLOY_HOOK_URL`, set the environment variables `DEPLOY_MODE=hook` and `APP_URL=https://your-service.onrender.com`. The action calls the hook with `&imgURL=<image:sha>`; check your platform's docs, because the exact hook parameters differ between platforms (if yours doesn't support an image parameter it will simply redeploy `latest`, and SHA-based rollback then needs the platform's own rollback). Free tiers sleep, so the smoke test waits up to about 60 seconds. For Fly.io you would replace the hook step with `flyctl deploy --image ...` and a `FLY_API_TOKEN` secret.
5. **Capture the chain:** merge a small PR (e.g. a README change). Take screenshots of: CI run (tests, docker-build, load-test) -> Publish Image run -> Deploy run showing staging done and the yellow **Waiting for approval** -> the approval dialog -> production done.
6. **Fork test:** fork your repo with another account (or ask a partner), change a file, open a PR back to your repo. Look at the `secrets-demo`-style output or any step using a secret: the value is **empty**, `GITHUB_TOKEN` is read-only, and for first-time contributors workflows wait for a maintainer's *Approve and run*. Reason: a PR from a fork can change workflow files and tests; if it received your secrets, anybody could open a PR that prints or uploads them. (This is why `pull_request_target`, which does expose secrets, must never check out and run untrusted fork code.)

### Answers

- **Secrets vs variables vs environment secrets:** secrets are encrypted, masked in logs and write-only. Variables are plain text configuration. Environment secrets belong to one environment (e.g. only production), can be protected by approval rules, and override a repository secret of the same name, so staging and production use different values under the same name.
- **Delivery vs deployment:** *Continuous delivery* means every change is built, tested and *ready* to release, with a human decision for the last step. *Continuous deployment* releases to production automatically with no human step. This pipeline is **continuous delivery** (a manual approval gates production; staging is automatic).
- **Committed a secret:** 1) **revoke/rotate it immediately** (the old value is compromised, assume it was copied); 2) create a new secret and store it properly; 3) remove it from the code and, if needed, rewrite history (`git filter-repo` or BFG), force push, and ask collaborators to re-clone; 4) check logs/usage for abuse; 5) enable secret scanning and push protection. Deleting the file in a new commit is **not** enough because the history keeps it.

---

## Lab 7: Final task

### Step 1: A new feature through the full flow

Example feature: `GET /notes/count`.

```python
@app.get("/notes/count")
def count_notes():
    with _lock:
        return jsonify({"count": len(_notes)})
```

Place it above `get_note` (it does not clash with `/notes/<int:note_id>`). Tests:

```python
def test_count_empty(client):
    assert client.get("/notes/count").get_json() == {"count": 0}


def test_count_after_creating_notes(client):
    make_note(client)
    make_note(client, title="Second")
    assert client.get("/notes/count").get_json() == {"count": 2}
```

Flow: `git switch -c feature/notes-count` -> code + tests -> push -> PR -> wait for **Test**, **docker-build**, **load-test** to pass -> merge -> **Publish Image** -> **staging deploys** -> approve -> **production deploys**. Screenshot every stage. Then verify `curl .../info` shows the new SHA.

### Step 2: One extra improvement (the project already includes these)

Pick at least one, make sure you can explain it, and describe it in the report:

| Improvement | File | What it does |
|---|---|---|
| Dependency audit | job `dependency-audit` in `ci.yml` | `pip-audit` fails the build when a pinned package has a known vulnerability |
| Nightly schedule | `nightly.yml` | cron `0 2 * * *` re-runs tests and the audit even when nobody pushes, catching newly published vulnerabilities |
| Dependabot | `dependabot.yml` | weekly PRs that update Actions, pip packages and the Docker base image |
| Reusable action | `.github/actions/deploy` | one deploy+smoke-test step shared by staging and production instead of copy-paste |
| Image scan | add a Trivy step | scans the built image for OS/package vulnerabilities. Look up the current `aquasecurity/trivy-action` version before using it. |

### Step 3: AI review of your workflows

1. Paste `ci.yml`, `publish.yml`, `deploy.yml` and the deploy action into an AI assistant with: *"Review these GitHub Actions workflows for security, speed and maintainability. List concrete suggestions."*
2. For every suggestion decide **accept/reject + reason** in a table. Verify against the GitHub Actions docs; do not trust it blindly. Things to check carefully:
   - **Action versions:** are they current? (Dependabot keeps them updated; tags like `@v4` move, pinning to a commit SHA is stricter.)
   - **Permissions:** least privilege per workflow/job; does it add `write-all` or `pull_request_target` unnecessarily?
   - **Script injection:** values such as `${{ github.event.* }}` or inputs placed directly in `run:` should go through `env:` (done in the deploy action, which also validates the SHA).
   - **Missing steps:** timeouts, concurrency, caching, failing on test errors, smoke tests.
3. Example table (your answers will depend on what your AI says):

   | Suggestion | Accepted? | Why |
   |---|---|---|
   | Add `timeout-minutes` to jobs | yes | stops a hung job from burning minutes |
   | Pin actions to commit SHAs | maybe | more secure but harder to maintain; Dependabot can update SHAs |
   | Give workflow `permissions: write-all` | **no** | violates least privilege |
   | Run deploy on `pull_request_target` | **no** | exposes secrets to untrusted code |

### Step 4: Practise a rollback

1. **Introduce a problem that passes CI:** e.g. in a PR change `MAX_TITLE = 100` to `MAX_TITLE = 5` and update the two tests that rely on 100 so CI is green. (A realistic "bad requirement": users can no longer save normal titles.) Merge it, approve staging -> production. Verify: `curl -X POST ... -d '{"title":"Shopping list"}'` now returns 400.
2. **Start a stopwatch.** Find the last good commit's full SHA: `git log --format=%H -n 5` (or the Packages page tags).
3. **Roll back:** Actions -> **Deploy** -> *Run workflow* -> paste the old SHA (or `gh workflow run deploy.yml -f sha=<OLD_SHA>`). It deploys that image to staging, waits for approval, then production.
4. **Verify:** `curl .../info` shows the old SHA and creating "Shopping list" works. **Stop the stopwatch** and record the time.
5. **Fix forward:** `git revert <bad commit>` in a PR so main matches production again. (A rollback without a revert is overwritten by the next deploy.)

### Step 5: PIPELINE.md

Already written in the project with a diagram (GitHub renders the Mermaid diagram). Edit it so it matches your final setup (real vs simulated deploy, names).

### Step 6: Final reflection (~300 words, your own writing)

Cover: (1) where AI helped most (e.g. YAML syntax, test ideas, Docker), with a concrete example; (2) where it misled you (outdated action versions, over-broad permissions, wrong hook parameters, tests that don't assert anything) with a concrete example; (3) what you would never deploy without reading line by line (workflows that touch secrets or permissions, deploy scripts, Dockerfiles, anything running as root) and why.

---

## Final checklist before submitting

- [ ] Repo link works and is public; `LAB_REPORT.md` is in the root, all `TODO` replaced
- [ ] >= 3 merged PRs (+ conflict PR), no direct commits to main after the first
- [ ] Branch protection/ruleset with required PR and required checks (screenshot)
- [ ] Green and red runs with screenshots; README badge
- [ ] Coverage threshold, matrix, cache timing table, artifact download, job graph, mutation check
- [ ] Docker commands screenshots; image visible in Packages; pulled and ran it locally
- [ ] Load test tables (baseline, steps, spike, soak), goals, pipeline load job, before/after table
- [ ] Secret/variable demo, no credentials in history, environments + approval, whole-chain screenshots, fork test
- [ ] New feature through the full flow, AI-review table, rollback with timing, `PIPELINE.md`, reflection
- [ ] `secrets-demo.yml` deleted

## Troubleshooting

| Symptom | Likely cause / fix |
|---|---|
| Required check never appears in the ruleset | the job must have run at least once; names must match exactly (matrix changes the name) |
| PR stuck at "Expected - Waiting for status" | the required check name no longer exists (you renamed the job or matrix) |
| `permission denied` running `smoke_test.sh` | `chmod +x` was not committed: `git add --chmod=+x scripts/smoke_test.sh` |
| `denied: permission_denied: write_package` | the publish workflow lacks `packages: write` or the package is linked to another repo |
| `invalid reference format` in docker | image name has capital letters; use lowercase (the metadata action already lowercases) |
| `docker pull` says unauthorized | package is private: make it public or `docker login ghcr.io` with a PAT (`read:packages`) |
| Deploy workflow never starts | `deploy.yml` is not on main yet, or **Publish Image** failed (`workflow_run` triggers only from the default branch) |
| Production job never asks for approval | no *Required reviewers* on the `production` environment, or the job doesn't reference `environment: production` |
| Secret is empty in a job | PR from a fork, or the secret is defined on an environment the job doesn't use |
| k6 cannot reach the app from Docker | use `-e BASE_URL=http://host.docker.internal:8000` |
| Notes disappear between requests | more than one gunicorn worker (the store is in-memory): keep `--workers 1` |
