# Lab Report

**Name:** ______  **Repository:** https://github.com/YOUR_USER/YOUR_REPO  **App:** Notes API (Flask)

> Replace every `TODO` with your own text or screenshot. Answers must be in your own words.
> Put screenshots in `docs/screenshots/` and reference them like `![merged PRs](docs/screenshots/lab1-merged-prs.png)`.

---

## Lab 1: Git Workflow and Pull Requests

**Screenshots**
- [ ] Branch protection settings for `main`
- [ ] List of at least 3 merged pull requests (links: TODO, TODO, TODO)
- [ ] The merge conflict (GitHub or terminal) and your resolution
- [ ] History after using the three merge options

**Merge conflict:** TODO - which file/line, how you resolved it (kept A, kept B, combined?).

**Merge options used:** PR #__ merge commit, PR #__ squash, PR #__ rebase. What did the history look like for each? TODO

**`git log --oneline --graph --all`**
```text
TODO paste output
```

**Q1. Why is committing directly to main a bad idea?** TODO

**Q2. Difference between merge commit, squash and merge, rebase and merge, and when to use each?** TODO

---

## Lab 2: Continuous Integration

**Screenshots:** green run, red run (log showing the cause), the fix, required status check settings, blocked PR with failing tests, README badge.

**What failed on purpose and what the log said:** TODO

**Q1. What triggers my workflow?** TODO
**Q2. What if the `pull_request` trigger were removed?** TODO
**Q3. Job vs step?** TODO

---

## Lab 3: Improving Tests and the Pipeline

| | Run time |
|---|---|
| Before caching | TODO |
| After caching | TODO |

**Coverage:** threshold 85%, achieved __%.
**Failure test(s):** TODO (name the tests that check error codes)
**Matrix:** Python 3.11 and 3.12 (OS: TODO)
**Artifact:** `coverage-ubuntu-latest-py3.12` downloaded from the run page (screenshot).
**Workflow graph screenshot:** TODO

**Mutation check**
| Bug I introduced | Did a test fail? | What I added |
|---|---|---|
| TODO | TODO | TODO |

**Q1. Why test on several versions?** TODO
**Q2. Cache vs artifact?** TODO
**Q3. Does 100% coverage mean no bugs?** TODO

---

## Lab 4: Containers and Docker

**Screenshots:** `docker ps`, `docker images`, `docker logs`, `docker exec`, app in browser, docker-build job, publish run, Packages page, pulling and running the published image.

**Layer caching experiment:** which layers were reused after changing `app.py`? TODO

**Why run as non-root?** TODO

**Q1. Image vs container?** TODO
**Q2. Why tag with the commit SHA and not only `latest`?** TODO
**Q3. Where did the login token come from, did I create it?** TODO

---

## Lab 5: Load Testing

**Tool:** k6. **Script:** `loadtest/load.js` (endpoints: /health, POST /notes, GET /notes, /notes/search, /fib/N).

**Performance goals:** 95% of requests under 500 ms; error rate under 1%.

**Baseline (10 VUs, 30 s)**
| Avg (ms) | p95 (ms) | Req/s | Error rate |
|---|---|---|---|
| TODO | TODO | TODO | TODO |

**Step / stress test**
| VUs | Avg (ms) | p95 (ms) | Req/s | Error rate | Notes |
|---|---|---|---|---|---|
| 10 | | | | | |
| 25 | | | | | |
| 50 | | | | | |
| 100 | | | | | |
| 200 | | | | | |

Breaking point: TODO

**Spike test:** TODO  **Soak test:** TODO

**Pipeline job:** screenshot of passing `load-test` job and the uploaded artifact.

**Performance problem found and fixed (before/after, same VUs and FIB_N)**
| | Avg (ms) | p95 (ms) | Req/s | Error rate |
|---|---|---|---|---|
| Before | | | | |
| After | | | | |

**Q1. Load vs stress vs spike vs soak?** TODO
**Q2. Why is p95 more useful than the average?** TODO
**Q3. Why is heavy load testing against production / shared servers risky?** TODO

---

## Lab 6: Secrets, Environments and Deployment

**Part A:** What the log showed when the secret was printed (screenshot): TODO. Why still never print secrets? TODO
**Repo credential check:** command used and result: TODO

**Part B:** screenshots of staging and production environments, the same-named secret in each, and the required reviewer rule.

**Part C:** screenshots of the whole chain: tests -> image build -> publish -> staging deploy -> approval prompt -> production deploy -> smoke tests.
Deployment type: simulated / real (platform: TODO)

**Fork pull request test:** what happened to the secrets, and why? TODO

**Q1. Secrets vs variables vs environment secrets?** TODO
**Q2. Continuous delivery vs continuous deployment, which did I build?** TODO
**Q3. Correct steps if I commit a secret?** TODO

---

## Lab 7: Final Task

**New feature:** TODO (PR link). Screenshots of the full flow.

**Extra improvement:** TODO (dependency audit, nightly schedule, Dependabot, reusable composite action)

**AI review of my workflow files**
| Suggestion | Accepted? | Why |
|---|---|---|
| TODO | | |

**Rollback:** what went wrong, steps followed, SHA rolled back to, time taken: TODO

**Final reflection (~300 words):** TODO
