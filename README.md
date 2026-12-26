# LocalKey · Chipper 1.1

Generate locally. Measure precisely.

LocalKey 1.1.0 generates random passwords and passphrases, or previews the
smallest length that meets an entropy target. The Python 3.10+ core uses
only the standard library. The browser loads the same core through Pyodide.

## Try a preview

```sh
python -m pip install .
localkey --explain-only random --target-bits 128
localkey --explain-only phrase --target-bits 100
```

With defaults the first plan needs 20 characters (130.93 bits) and the
second needs eight words (103.40 bits). Omit `--explain-only` to generate
one secret on stdout. Terminals and clipboard managers can retain it.

```python
from localkey import ClassLimit, RandomRequest, PhraseRequest, plan, generate

policy = RandomRequest(
    target_bits=128,
    max_length=32,
    exclude_ambiguous=True,
    class_limits=(ClassLimit("digits", 4, 4),),
)
preview = plan(policy)
assert preview.accepted
result = generate(PhraseRequest(words=7, separator="-"))
# Consume result.value privately. Do not log or serialize the result.
```

Modern random mode counts constrained strings exactly and samples a uniform integer
rank. Min/max/exact class quotas are available in the Python API and CLI;
the web UI remains unchanged. A deterministic resource budget rejects overly
complex policies without relaxing rules or producing partial output.

Entropy describes the generator distribution under known rules. It
cannot rate an arbitrary password or the security of an account.

## Development

```sh
python -m pip install -e ".[dev]"
pytest
pytest -m statistical
ruff check .
ruff format --check .
mypy src tests scripts
python -m build
npm --prefix web ci --ignore-scripts
python scripts/build_web.py
npm --prefix web test
python -m http.server 8000 --bind 127.0.0.1 --directory web
```

Use Node 24 for the web tests. Visit http://127.0.0.1:8000 locally.
`--core-only` builds the Python assets without a JS runtime for inspection.
`--site` creates the deployment directory in a clean checkout. The Pages
workflow includes a Chromium test and deploys only after both jobs pass.

[Usage](docs/USAGE.md) · [API](docs/SPEC.md) · [Math](docs/EXPLAIN.md) ·
[Threat model](docs/THREAT_MODEL.md) · [Migration](docs/MIGRATION.md) ·
[Changes](docs/CHANGELOG.md) · [Benchmark](docs/BENCHMARK.md)

MIT code. The [adapted EFF list](src/localkey/data/wordlists/LICENSES/EFF.txt)
is licensed separately under CC BY 4.0. Pyodide is distributed under
[MPL 2.0](web/licenses/Pyodide.txt).
