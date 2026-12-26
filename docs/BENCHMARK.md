# Chipper 1.1 benchmark — local validation

Measured on Windows 11, AMD64 family 25 model 68, CPython 3.14.7,
30 warm operations per scenario. Timings are milliseconds; memory is
additional Python allocation measured separately using tracemalloc.
These are observations, not cross-platform guarantees.

Run after installing the project:

```sh
python scripts/benchmark_constraints.py --repeats 30
```

| Scenario | Plan + generate p95 (ms) | Memo states | Result |
| --- | ---: | ---: | --- |
| Default length 20 | 6.977 | 270 | accepted |
| Required only length 256 | 103.238 | 3810 | accepted |
| Adaptive target 128 | 7.211 | 286 | accepted |
| Length 24, digits exact 4, symbols max 3 | 23.309 | 1097 | accepted |
| Adaptive target 128, same quotas | 26.690 | 1192 | accepted |
| Default phrase | 27.632 | n/a | accepted |

Single-operation p95: impossible target plan 1.013 ms, generate 1.035 ms;
legacy generation 0.079 ms. Stress at length 256 with digits exact 128
and uppercase exact 64 terminated with ResourceError (plan p95 1222.009 ms,
generate p95 1052.490 ms), at peak additional Python allocation approximately
16.24 MiB. No partial maximum or password is returned. This stresses the
candidate 50,000-state/200,000-transition budget; it is not a successful
generation latency. Browser budget tuning remains pending.

A pre-change 1.0 local smoke measured combined median approximately
0.081 ms (default), 0.237 ms (length 256), 0.327 ms (128-bit target) and
10.799 ms (phrase). This was a preliminary timing, not a controlled
benchmark with identical warmup. The exact constraint engine introduces
more computation on simple policies; it is not a default speed-up claim.

The tested accepted native scenarios satisfy the proposal's candidate 50 ms
default/500 ms extreme combined p95 targets. The near-cap allocation is below
the candidate 64 MiB ceiling. Full Pyodide and Chromium performance, startup,
runtime parity and production integration have not been verified locally
because npm dependency downloads were unavailable. The Chromium smoke test
records warm combined timings on CI; inspect its results before release.
