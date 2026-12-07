// k6 load test for the Notes API.
// Pick a scenario with:  k6 run -e SCENARIO=baseline -e BASE_URL=http://localhost:8000 loadtest/load.js
// Scenarios: ci (default, ~1 min) | baseline | stress | spike | soak
import http from 'k6/http';
import { check, sleep } from 'k6';

const BASE_URL = __ENV.BASE_URL || 'http://localhost:8000';
const FIB_N = __ENV.FIB_N || '22';       // raise to 27-30 to make /fib heavier
const SCENARIO = __ENV.SCENARIO || 'ci';

const STAGES = {
  ci:       [{ duration: '10s', target: 5 }, { duration: '40s', target: 5 }, { duration: '10s', target: 0 }],
  baseline: [{ duration: '5s', target: 10 }, { duration: '30s', target: 10 }, { duration: '5s', target: 0 }],
  // step up until the app breaks: record the numbers of every step
  stress:   [
    { duration: '30s', target: 10 }, { duration: '30s', target: 25 }, { duration: '30s', target: 50 },
    { duration: '30s', target: 100 }, { duration: '30s', target: 200 }, { duration: '30s', target: 400 },
    { duration: '10s', target: 0 },
  ],
  // sudden jump
  spike:    [
    { duration: '20s', target: 5 }, { duration: '10s', target: 200 },
    { duration: '1m', target: 200 }, { duration: '10s', target: 5 }, { duration: '30s', target: 5 },
  ],
  // moderate load for a long time
  soak:     [{ duration: '1m', target: 20 }, { duration: '8m', target: 20 }, { duration: '1m', target: 0 }],
};

export const options = {
  stages: STAGES[SCENARIO],
  // Performance goals (written in LAB_REPORT.md). The run FAILS if they are not met.
  thresholds: {
    http_req_duration: ['p(95)<500'],   // 95% of requests under 500 ms
    http_req_failed: ['rate<0.01'],     // error rate under 1%
    checks: ['rate>0.99'],
  },
};

export default function () {
  const health = http.get(`${BASE_URL}/health`);
  check(health, { 'health 200': (r) => r.status === 200 });

  const create = http.post(
    `${BASE_URL}/notes`,
    JSON.stringify({ title: `load note ${__VU}-${__ITER}`, body: 'created by k6' }),
    { headers: { 'Content-Type': 'application/json' } },
  );
  check(create, { 'create 201': (r) => r.status === 201 });

  const list = http.get(`${BASE_URL}/notes?limit=20`);
  check(list, { 'list 200': (r) => r.status === 200 });

  const search = http.get(`${BASE_URL}/notes/search?q=load`);
  check(search, { 'search 200': (r) => r.status === 200 });

  const fib = http.get(`${BASE_URL}/fib/${FIB_N}`);
  check(fib, { 'fib 200': (r) => r.status === 200 });

  sleep(1);
}
