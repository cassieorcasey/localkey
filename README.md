# LocalKey

Local password and passphrase generator with exact constrained entropy accounting.  
Zero runtime dependencies on Python 3.10+. Runs in the browser via Pyodide.

[https://img.shields.io/badge/python-%3E%3D3.10-blue?style=flat-square]
[https://img.shields.io/badge/version-1.1.0-lightgrey?style=flat-square]
[https://img.shields.io/badge/runtime_deps-0-brightgreen?style=flat-square]
[https://img.shields.io/badge/release-Chipper_1.1-informational?style=flat-square]

[English](#english) · [Bahasa Indonesia](#bahasa-indonesia)

---

## English

LocalKey generates random passwords and EFF-derived passphrases, or previews the smallest length that satisfies an entropy target without relaxing your policy rules. The core lives in `src/localkey/` using only the Python standard library; the web interface loads the same core through Pyodide.

> [!NOTE]
> Entropy describes the generator's output distribution under known policy rules. It does not evaluate an arbitrary existing password or account security.

### Quick start

```sh
python -m pip install .

# Preview a plan without printing a secret
localkey --explain-only random --target-bits 128
localkey --explain-only phrase --target-bits 100
```

With defaults, the first plan selects **20 characters (130.93 bits)** and the second selects **8 words (103.40 bits)**. Omit `--explain-only` to write one secret to `stdout`.

> [!WARNING]
> Terminal scrollback and clipboard managers may retain secrets written to `stdout`.

### Python API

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

#### CLI exit codes

| Code | Meaning |
| ---: | --- |
| `0` | Success (`--explain-only` or secret written to `stdout`) |
| `1` | Rejected or impossible policy |
| `2` | Invalid arguments |
| `3` | Runtime or resource budget error |

### Performance

Measured locally on CPython 3.14.7 (Windows 11, 30 warm operations per scenario). Full methodology and stress-test details live in [`docs/BENCHMARK.md`](docs/BENCHMARK.md).

[docs/assets/benchmark-p95.svg]

| Scenario | Plan + generate p95 | Memo states | Result |
| --- | ---: | ---: | --- |
| Default length 20 | 6.977 ms | 270 | accepted |
| Adaptive target 128 | 7.211 ms | 286 | accepted |
| Length 24, digits=4, symbols<=3 | 23.309 ms | 1,097 | accepted |
| Adaptive 128, same quotas | 26.690 ms | 1,192 | accepted |
| Default phrase (7 words) | 27.632 ms | n/a | accepted |
| Required only, length 256 | 103.238 ms | 3,810 | accepted |

> [!IMPORTANT]
> The exact constraint engine trades extra CPU work on simple policies for exact uniformity under arbitrary quotas. Treat these figures as local observations rather than cross-platform guarantees.

### Development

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

### Documentation

| Guide | Contents |
| --- | --- |
| [`docs/USAGE.md`](docs/USAGE.md) | CLI flags, quotas, and exit codes |
| [`docs/SPEC.md`](docs/SPEC.md) | Public Python API specification |
| [`docs/EXPLAIN.md`](docs/EXPLAIN.md) | Exact counting and entropy math |
| [`docs/THREAT_MODEL.md`](docs/THREAT_MODEL.md) | Security boundaries and assumptions |
| [`docs/MIGRATION.md`](docs/MIGRATION.md) | Upgrading between versions |
| [`docs/BENCHMARK.md`](docs/BENCHMARK.md) | Benchmark methodology and raw numbers |

---

## Bahasa Indonesia

LocalKey membuat kata sandi acak dan *passphrase* berbasis daftar kata EFF, atau menampilkan pratinjau panjang minimum yang memenuhi target entropi tanpa melonggarkan aturan kebijakan. Inti program berada di `src/localkey/` dan hanya memakai pustaka standar Python; antarmuka web memuat inti yang sama melalui Pyodide.

> [!NOTE]
> Entropi menggambarkan distribusi keluaran generator berdasarkan aturan yang diketahui. Angka ini tidak menilai kekuatan kata sandi lama maupun keamanan akun secara keseluruhan.

### Mulai cepat

```sh
python -m pip install .

# Pratinjau rencana tanpa mencetak kata sandi
localkey --explain-only random --target-bits 128
localkey --explain-only phrase --target-bits 100
```

Dengan pengaturan bawaan, rencana pertama memilih **20 karakter (130,93 bit)** dan rencana kedua memilih **8 kata (103,40 bit)**. Hapus `--explain-only` untuk mencetak satu hasil ke `stdout`.

> [!WARNING]
> Riwayat terminal (*scrollback*) dan pengelola *clipboard* dapat menyimpan keluaran yang dicetak ke `stdout`.

### Python API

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

Mode acak modern menghitung string yang memenuhi aturan secara eksak sebagai bilangan bulat lalu mengambil sampel berdasarkan peringkat seragam (*uniform rank*). Kuota kelas karakter (`min`, `max`, `exact`) tersedia di Python API dan CLI; batas *state/transition* deterministik akan menolak kebijakan yang terlalu kompleks daripada mengembalikan hasil parsial.

#### Kode keluar CLI

| Kode | Arti |
| ---: | --- |
| `0` | Berhasil (`--explain-only` atau keluaran ditulis ke `stdout`) |
| `1` | Kebijakan ditolak atau tidak mungkin dipenuhi |
| `2` | Argumen tidak valid |
| `3` | Kesalahan runtime atau batas sumber daya terlampaui |

### Performa

Diukur secara lokal pada CPython 3.14.7 (Windows 11, 30 operasi hangat per skenario). Metodologi lengkap dan uji beban tersedia di [`docs/BENCHMARK.md`](docs/BENCHMARK.md).

[docs/assets/benchmark-p95.svg]

| Skenario | Plan + generate p95 | Memo states | Hasil |
| --- | ---: | ---: | --- |
| Default length 20 | 6.977 ms | 270 | accepted |
| Adaptive target 128 | 7.211 ms | 286 | accepted |
| Length 24, digits=4, symbols<=3 | 23.309 ms | 1,097 | accepted |
| Adaptive 128, same quotas | 26.690 ms | 1,192 | accepted |
| Default phrase (7 words) | 27.632 ms | n/a | accepted |
| Required only, length 256 | 103.238 ms | 3,810 | accepted |

> [!IMPORTANT]
> Mesin penghitung eksak membutuhkan sedikit komputasi ekstra pada kebijakan sederhana demi keseragaman yang tepat di bawah kuota apa pun. Angka ini adalah observasi lokal, bukan jaminan lintas platform.

### Pengembangan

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

### Dokumentasi

| Panduan | Isi |
| --- | --- |
| [`docs/USAGE.md`](docs/USAGE.md) | Opsi CLI, kuota, dan kode keluar |
| [`docs/SPEC.md`](docs/SPEC.md) | Spesifikasi publik Python API |
| [`docs/EXPLAIN.md`](docs/EXPLAIN.md) | Perhitungan eksak dan matematika entropi |
| [`docs/THREAT_MODEL.md`](docs/THREAT_MODEL.md) | Batas keamanan dan asumsi |
| [`docs/MIGRATION.md`](docs/MIGRATION.md) | Panduan migrasi antar versi |
| [`docs/BENCHMARK.md`](docs/BENCHMARK.md) | Metodologi benchmark dan angka mentah |

Third-party notices: the adapted EFF wordlist is licensed under [CC BY 4.0](src/localkey/data/wordlists/LICENSES/EFF.txt), and Pyodide is distributed under [MPL 2.0](web/licenses/Pyodide.txt).
