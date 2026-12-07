# Pipeline overview

```mermaid
flowchart LR
  Dev[Developer pushes feature branch] --> PR[Pull request into main]
  subgraph CI["ci.yml (on PR and on push to main)"]
    T[test: lint + pytest + coverage<br/>matrix: Python 3.11 / 3.12]
    A[dependency audit]
    D[docker-build + smoke test]
    L[load-test k6<br/>fails if p95 > 500 ms or errors > 1%]
    T --> D
    T --> L
  end
  PR --> CI
  CI -->|required checks green + review| M[Merge to main]
  M --> P[publish.yml<br/>push image to ghcr.io<br/>tags: latest + commit SHA]
  P --> S[deploy.yml: deploy to STAGING<br/>automatic + smoke test]
  S --> AP{{Manual approval<br/>environment: production}}
  AP --> PR2[deploy to PRODUCTION<br/>+ smoke test]
```

## Stage by stage

1. **Branch + pull request.** Nobody commits to `main`. Branch protection requires a pull request and passing status checks.
2. **Tests (`test` job).** flake8 lint, then pytest with coverage. The job fails if coverage is below 85%. It runs on Python 3.11 and 3.12 in parallel. Dependencies are cached; `coverage.xml` is uploaded as an artifact.
3. **Dependency audit.** `pip-audit` checks `requirements.txt` for known vulnerabilities.
4. **Container build (`docker-build`).** Only runs after tests pass. Builds the image, starts it, and runs `scripts/smoke_test.sh` against it.
5. **Load test (`load-test`).** Only runs after tests pass. Starts the container and runs a ~1 minute k6 test. Thresholds (p95 < 500 ms, error rate < 1%) make the job fail when performance goals are missed. Results are uploaded as an artifact.
6. **Merge.** Allowed only when the required checks are green.
7. **Publish (`publish.yml`).** On push to `main`, logs in to ghcr.io with the automatic `GITHUB_TOKEN` (permission `packages: write` only), builds the image and pushes two tags: `latest` and the full commit SHA.
8. **Deploy (`deploy.yml`).** Starts after "Publish Image" succeeds. Deploys the SHA-tagged image to **staging** automatically, then smoke-tests it.
9. **Approval.** The `production` environment has a required reviewer, so the workflow pauses until someone approves.
10. **Production.** Deploys the same SHA-tagged image and smoke-tests it again.

## Secrets and configuration

| Item | Where | Used for |
|------|-------|----------|
| `GITHUB_TOKEN` | created automatically per run | log in to ghcr.io, pull the image |
| `APP_API_KEY` | environment secret (different value in staging and production) | the app's API key |
| `DEPLOY_HOOK_URL` | environment secret (only for real deployments) | triggers the hosting platform |
| `APP_URL`, `DEPLOY_MODE` | environment variables | where to smoke test, simulate or hook |
| `APP_ENV_NAME` | repository variable | non-sensitive setting used in the secrets demo |

## Rollback

Every image is tagged with its commit SHA. To roll back, run **Deploy** manually (Actions -> Deploy -> Run workflow)
and enter the SHA of the last good commit. It goes through staging and the production approval again.
