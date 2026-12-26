# LocalKey

Generate cryptographically random passwords and EFF-derived passphrases locally with exact constrained entropy accounting. Zero runtime dependencies on Python 3.10+; runs in the browser via Pyodide.

<p>
  <img alt="Python 3.10+" src="https://img.shields.io/badge/python-%3E%3D3.10-blue?style=flat-square" />
  <img alt="Version 1.1.0" src="https://img.shields.io/badge/version-1.1.0-lightgrey?style=flat-square" />
  <img alt="Runtime deps 0" src="https://img.shields.io/badge/runtime_deps-0-brightgreen?style=flat-square" />
  <img alt="Release Chipper 1.1" src="https://img.shields.io/badge/release-Chipper_1.1-informational?style=flat-square" />
</p>

[English](#english) · [Bahasa Indonesia](#bahasa-indonesia)

## English

### Purpose

Most password generators approximate entropy or silently relax rules when policies get complex. LocalKey counts valid constrained strings exactly as integers, samples a uniform rank, and rejects policies that exceed a deterministic state/transition budget instead of returning partial output.

| Capability | Detail |
| :--- | :--- |
| **Exact accounting** | Counts valid passwords under `min`, `max`, and `exact` character-class quotas without rejection-sampling bias. |
| **Policy preview** | Calculates the shortest length that satisfies a target bit count before emitting a secret. |
| **Single core, two runtimes** | Pure Python stdlib core in `src/localkey/`; identical logic runs in the browser via Pyodide. |

### Installation

```sh
python -m pip install .
```

Optional clipboard support:

```sh
python -m pip install ".[clipboard]"
```

### Usage

Preview a generation plan without printing a secret:

```sh
localkey --explain-only random --target-bits 128
localkey --explain-only phrase --target-bits 100
```

With default settings, the first plan selects **20 characters (130.93 bits)** and the second selects **8 words (103.40 bits)**. Omit `--explain-only` to write one secret to `stdout`.

Apply explicit character-class quotas:

```sh
localkey --explain-only random --length 24 --min-class digits=4 --max-class symbols=3
localkey --show-entropy random --target-bits 128 --exact-class digits=4
```

Use the Python API directly:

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

#### CLI exit codes

| Code | Meaning |
| ---: | :--- |
| `0` | Success (`--explain-only` or secret written to `stdout`) |
| `1` | Rejected or impossible policy |
| `2` | Invalid arguments |
| `3` | Runtime or resource budget error |

### Gotchas & Notes

> [!NOTE]
> Entropy describes the generator's output distribution under known policy rules. It does not evaluate an arbitrary existing password or overall account security.

> [!WARNING]
> Terminal scrollback and clipboard managers may retain secrets written to `stdout`.

### Performance

Measured locally on CPython 3.14.7 (Windows 11, 30 warm operations per scenario). Full methodology and stress-test details are in [`docs/BENCHMARK.md`](docs/BENCHMARK.md).

| Scenario | Plan + generate p95 | Memo states | Result |
| :--- | ---: | ---: | :--- |
| Default length 20 | 6.977 ms | 270 | accepted |
| Adaptive target 128 | 7.211 ms | 286 | accepted |
| Length 24, digits=4, symbols<=3 | 23.309 ms | 1,097 | accepted |
| Adaptive 128, same quotas | 26.690 ms | 1,192 | accepted |
| Default phrase (7 words) | 27.632 ms | n/a | accepted |
| Required only, length 256 | 103.238 ms | 3,810 | accepted |

> [!IMPORTANT]
> The exact constraint engine trades extra CPU work on simple policies for exact uniformity under arbitrary quotas. Treat these figures as local observations rather than cross-platform guarantees.

### Development

Python checks and build:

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

### Directory Structure

```text
localkey/
  src/localkey/          # Pure Python core, CLI, planner, constraints, EFF wordlist
  web/                   # Browser UI (HTML/CSS/JS), Pyodide bridge, Node tests
  tests/                 # Unit, package, policy, and statistical uniformity tests
  scripts/               # Web build, wordlist builder, benchmark, uniformity check
  docs/                  # Usage, API spec, math, threat model, migration, benchmark
```

### Documentation

| Guide | Contents |
| :--- | :--- |
| [`docs/USAGE.md`](docs/USAGE.md) | CLI flags, quotas, and exit codes |
| [`docs/SPEC.md`](docs/SPEC.md) | Public Python API specification |
| [`docs/EXPLAIN.md`](docs/EXPLAIN.md) | Exact counting and entropy math |
| [`docs/THREAT_MODEL.md`](docs/THREAT_MODEL.md) | Security boundaries and assumptions |
| [`docs/MIGRATION.md`](docs/MIGRATION.md) | Upgrading between versions |
| [`docs/BENCHMARK.md`](docs/BENCHMARK.md) | Benchmark methodology and raw numbers |

## Bahasa Indonesia

### Tujuan

Banyak generator kata sandi hanya memperkirakan entropi atau diam-diam melonggarkan aturan saat kebijakan makin kompleks. LocalKey menghitung string valid secara eksak sebagai bilangan bulat, mengambil sampel dari peringkat seragam (*uniform rank*), dan menolak kebijakan yang melewati batas *state/transition* deterministik alih-alih mengembalikan hasil parsial.

| Kemampuan | Detail |
| :--- | :--- |
| **Perhitungan eksak** | Menghitung kata sandi valid dengan kuota kelas karakter `min`, `max`, dan `exact` tanpa bias *rejection sampling*. |
| **Pratinjau kebijakan** | Menghitung panjang minimum untuk mencapai target bit sebelum mencetak kata sandi. |
| **Satu inti, dua runtime** | Inti Python murni (stdlib) di `src/localkey/`; logika yang sama berjalan di peramban melalui Pyodide. |

### Instalasi

```sh
python -m pip install .
```

Dukungan *clipboard* opsional:

```sh
python -m pip install ".[clipboard]"
```

### Penggunaan

Lihat pratinjau rencana tanpa mencetak kata sandi:

```sh
localkey --explain-only random --target-bits 128
localkey --explain-only phrase --target-bits 100
```

Dengan pengaturan bawaan, rencana pertama memilih **20 karakter (130,93 bit)** dan rencana kedua memilih **8 kata (103,40 bit)**. Hapus `--explain-only` untuk menulis satu hasil ke `stdout`.

Gunakan kuota kelas karakter eksplisit:

```sh
localkey --explain-only random --length 24 --min-class digits=4 --max-class symbols=3
localkey --show-entropy random --target-bits 128 --exact-class digits=4
```

Contoh penggunaan Python API:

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
# Gunakan result.value secara privat. Jangan dicatat ke log atau diserialisasi.
```

#### Kode keluar CLI

| Kode | Arti |
| ---: | :--- |
| `0` | Berhasil (`--explain-only` atau keluaran ditulis ke `stdout`) |
| `1` | Kebijakan ditolak atau tidak mungkin dipenuhi |
| `2` | Argumen tidak valid |
| `3` | Kesalahan runtime atau batas sumber daya terlampaui |

### Catatan Penting

> [!NOTE]
> Entropi menggambarkan distribusi keluaran generator berdasarkan aturan yang diketahui. Angka ini tidak menilai kekuatan kata sandi lama maupun keamanan akun secara keseluruhan.

> [!WARNING]
> Riwayat terminal (*scrollback*) dan pengelola *clipboard* dapat menyimpan keluaran yang dicetak ke `stdout`.

### Performa

Diukur secara lokal pada CPython 3.14.7 (Windows 11, 30 operasi hangat per skenario). Metodologi lengkap dan uji beban tersedia di [`docs/BENCHMARK.md`](docs/BENCHMARK.md).

| Skenario | Plan + generate p95 | Memo states | Hasil |
| :--- | ---: | ---: | :--- |
| Default length 20 | 6.977 ms | 270 | accepted |
| Adaptive target 128 | 7.211 ms | 286 | accepted |
| Length 24, digits=4, symbols<=3 | 23.309 ms | 1,097 | accepted |
| Adaptive 128, same quotas | 26.690 ms | 1,192 | accepted |
| Default phrase (7 words) | 27.632 ms | n/a | accepted |
| Required only, length 256 | 103.238 ms | 3,810 | accepted |

> [!IMPORTANT]
> Mesin penghitung eksak membutuhkan sedikit komputasi ekstra pada kebijakan sederhana demi keseragaman yang tepat di bawah kuota apa pun. Angka ini adalah observasi lokal, bukan jaminan lintas platform.

### Pengembangan

Pemeriksaan dan build Python:

```sh
python -m pip install -e ".[dev]"
pytest
pytest -m statistical
ruff check .
ruff format --check .
mypy src tests scripts
python -m build
```

Build dan pengujian web (membutuhkan Node 24):

```sh
npm --prefix web ci --ignore-scripts
python scripts/build_web.py
npm --prefix web test
python -m http.server 8000 --bind 127.0.0.1 --directory web
```

Buka `http://127.0.0.1:8000` di peramban lokal. Gunakan `--core-only` untuk membangun aset Python tanpa runtime JS, atau `--site` untuk membuat direktori deployment yang bersih.

### Struktur Direktori

```text
localkey/
  src/localkey/          # Core Python murni, CLI, planner, constraints, daftar kata EFF
  web/                   # Antarmuka browser (HTML/CSS/JS), bridge Pyodide, tes Node
  tests/                 # Tes unit, paket, kebijakan, dan keseragaman statistik
  scripts/               # Build web, builder daftar kata, benchmark, cek keseragaman
  docs/                  # Penggunaan, spesifikasi API, matematika, model ancaman, migrasi
```

### Dokumentasi

| Panduan | Isi |
| :--- | :--- |
| [`docs/USAGE.md`](docs/USAGE.md) | Opsi CLI, kuota, dan kode keluar |
| [`docs/SPEC.md`](docs/SPEC.md) | Spesifikasi publik Python API |
| [`docs/EXPLAIN.md`](docs/EXPLAIN.md) | Perhitungan eksak dan matematika entropi |
| [`docs/THREAT_MODEL.md`](docs/THREAT_MODEL.md) | Batas keamanan dan asumsi |
| [`docs/MIGRATION.md`](docs/MIGRATION.md) | Panduan migrasi antar versi |
| [`docs/BENCHMARK.md`](docs/BENCHMARK.md) | Metodologi benchmark dan angka mentah |

Third-party notices: the adapted EFF wordlist is licensed under [CC BY 4.0](src/localkey/data/wordlists/LICENSES/EFF.txt), and Pyodide is distributed under [MPL 2.0](web/licenses/Pyodide.txt).
