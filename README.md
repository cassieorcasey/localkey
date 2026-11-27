# LocalKey

A command-line password generator written in Python. It reports the entropy of every password it makes and refuses to print one below 60 bits.

LocalKey runs entirely on your machine. It has no network code, no storage, and no logging. The only dependency of the core package is the Python standard library.

## Example

```console
$ localkey --show-entropy random -l 16
BSCg]7dIlk.5zu,_
104.6 bit (kuat)

$ localkey --show-entropy random -l 16 --exclude-ambiguous
h/`9UpTX8DPivX?_
102.7 bit (kuat)

$ localkey --show-entropy random -l 20 --no-symbols
lmeWE1uDZpWuZV7yL0KA
119.0 bit (kuat)

$ localkey random -l 8
error: entropi 51.3 bit di bawah ambang 60 bit. Tambah panjang atau jenis karakter.
```

The password goes to stdout. The entropy line and any error go to stderr, so `localkey random | clip` (Windows) or `localkey random | pbcopy` (macOS) copies only the password.

The default length is 20. The last command above printed nothing and exited with code 1, because 8 characters give 51.3 bits.

Messages are currently in Indonesian: `lemah` is weak, `cukup` fair and `kuat` strong. All options and exit codes are in [docs/USAGE.md](docs/USAGE.md).

**[Web demo](https://cassieorcasey.github.io/localkey/)** (English and Indonesian). It runs the same `entropy.py` and `generators.py` in the browser through [Pyodide](https://pyodide.org), so there is no JavaScript rewrite and no server. It shows weak passwords with a warning instead of refusing them.

## Install

LocalKey needs Python 3.10 or newer. It is not on PyPI yet, so install it from a clone or an unzipped copy of the repository.

Run these commands from the folder that contains `pyproject.toml`.

macOS and Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

Windows (PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
```

The `[dev]` extra adds pytest, ruff, mypy, and scipy. If you only want the generator, use `pip install -e .`.

If PowerShell refuses to run the activation script, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once and try again.

## Design decisions

- **Entropy assumes the attacker knows the settings.** The only unknown is each random choice, so entropy is `log2` of the number of equally likely passwords.
- **Required character sets use rejection sampling.** A candidate missing a set is discarded and rebuilt, so every valid password stays equally likely. The entropy counts only valid passwords, using inclusion-exclusion.
- **One random source.** Passwords come from `secrets.SystemRandom`. Seeded generators appear only in tests.

## Limitations

- Version 0.1.0 generates random passwords only. There is no passphrase mode and no clipboard command.
- It is not on PyPI.

## Tests

```bash
pytest                    # default suite
pytest -m statistical     # chi-square tests with real randomness
ruff check . && ruff format --check .
mypy src tests scripts
```

## Documentation

| File | Contents |
|---|---|
| [docs/USAGE.md](docs/USAGE.md) | options, exit codes, entropy, randomness tests, project layout |
| [docs/SPEC.md](docs/SPEC.md) | requirements and design decisions, including planned modes |
| [docs/EXPLAIN.md](docs/EXPLAIN.md) | a file-by-file walkthrough of the code |

## License

[MIT](LICENSE)
