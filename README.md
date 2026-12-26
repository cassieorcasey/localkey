# LocalKey

Local password and passphrase generator with exact constrained entropy accounting.  
Zero runtime dependencies on Python 3.10+. Runs in the browser via Pyodide.

[https://img.shields.io/badge/python-%3E%3D3.10-blue?style=flat-square]
[https://img.shields.io/badge/version-1.1.0-lightgrey?style=flat-square]
[https://img.shields.io/badge/runtime_deps-0-brightgreen?style=flat-square]
[https://img.shields.io/badge/release-Chipper_1.1-informational?style=flat-square]

LocalKey generates random passwords and EFF-derived passphrases, or previews the smallest length that satisfies an entropy target without relaxing your policy rules. The core lives in `src/localkey/` using only the Python standard library; the web interface loads the same core through Pyodide.

> [!NOTE]
> Entropy describes the generator's output distribution under known policy rules. It does not evaluate an arbitrary existing password or account security.

## Quick start

```sh
python -m pip install .

# Preview a plan without printing a secret
localkey --explain-only random --target-bits 128
localkey --explain-only phrase --target-bits 100
```

With defaults, the first plan selects **20 characters (130.93 bits)** and the second selects **8 words (103.40 bits)**. Omit `--explain-only` to write one secret to `stdout`.

> [!WARNING]
> Terminal scrollback and clipboard managers may retain secrets written to `stdout`.

## Python API

```python
from localkey import ClassLimit, PhraseRequest, RandomRequest, generate, plan

policy = RandomRequest(
    target_bits=128,
    max_length=32,
    exclude_ambiguous=True,
    class_limits=(ClassLimit("digits", 4, 4),),
)
preview = plan(policy)
assert preview.accepted

result = generate(PhraseRequest(words=7, separator="-"))
# Consume result.value privately. Do not log or serialize it.
```

Modern random mode counts constrained strings exactly as integers and samples a uniform rank. Character-class quotas (`min`, `max`, `exact`) are supported in the Python API and CLI; a deterministic state/transition budget rejects overly complex policies instead of returning partial output.

### CLI exit codes

| Code | Meaning |
| ---: | --- |
| `0` | Success (`--explain-only` or secret written to `stdout`) |
| `1` | Rejected or impossible policy |
| `2` | Invalid arguments |
| `3` | Runtime or resource budget error |

## Performance

Measured locally on CPython 3.14.7 (Windows 11, 30 warm operations per scenario). Full methodology and stress-test details live in [`docs/BENCHMARK.md`](docs/BENCHMARK.md).

[docs/assets/benchmark-p95.svg]

> [!IMPORTANT]
> The exact constraint engine trades extra CPU work on simple policies for exact uniformity under arbitrary quotas. Treat these figures as local observations rather than cross-platform guarantees.

## Development

```sh
python -m pip install -e ".[dev]"
pytest
pytest -m statistical
ruff check .
ruff format --check .
mypy src tests scripts
python -m build
```

Web build and tests (requires Node 24):

```sh
npm --prefix web ci --ignore-scripts
python scripts/build_web.py
npm --prefix web test
python -m http.server 8000 --bind 127.0.0.1 --directory web
```

Open `http://127.0.0.1:8000` locally. Pass `--core-only` to build the Python assets without a JS runtime, or `--site` to generate a clean deployment directory.

## Documentation

| Guide | Contents |
| --- | --- |
| [`docs/USAGE.md`](docs/USAGE.md) | CLI flags, quotas, and exit codes |
| [`docs/SPEC.md`](docs/SPEC.md) | Public Python API specification |
| [`docs/EXPLAIN.md`](docs/EXPLAIN.md) | Exact counting and entropy math |
| [`docs/THREAT_MODEL.md`](docs/THREAT_MODEL.md) | Security boundaries and assumptions |
| [`docs/MIGRATION.md`](docs/MIGRATION.md) | Upgrading between versions |
| [`docs/BENCHMARK.md`](docs/BENCHMARK.md) | Benchmark methodology and raw numbers |

Third-party notices: the adapted EFF wordlist is licensed under [CC BY 4.0](src/localkey/data/wordlists/LICENSES/EFF.txt), and Pyodide is distributed under [MPL 2.0](web/licenses/Pyodide.txt).
