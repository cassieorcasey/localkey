# AGENTS.md: localkey

## Proyek

Generator password CLI (Python) yang melaporkan entropi, plus demo web yang menjalankan inti Python yang sama lewat Pyodide. Baca `docs/SPEC.md` (keputusan, termasuk mode yang masih rencana), `docs/USAGE.md`, dan `docs/EXPLAIN.md`.

- `src/localkey/entropy.py`: rumus entropi, tanpa keacakan
- `src/localkey/generators.py`: satu-satunya tempat keacakan
- `src/localkey/cli.py`: argumen dan keluaran
- `web/`: halaman demo; `web/py/` hasil generate, jangan disunting atau di-commit
- `scripts/`: `build_web.py`, `check_uniformity.py`

## Setup

Python 3.10 atau lebih baru.

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\Activate.ps1
pip install -e ".[dev]"
```

## Tes dan pemeriksaan (semua harus lolos)

```bash
pytest
pytest -m statistical            # chi-square dengan keacakan asli; bisa gagal kebetulan sekitar 0,1%
ruff check . && ruff format --check .
mypy src tests scripts
python scripts/build_web.py
cd web && npm install && npm test   # Node 20+
```

Demo lokal: `python scripts/build_web.py`, lalu `python -m http.server -d web 8000`.

## Aturan keamanan dan kode

- Produksi hanya memakai `secrets`. Generator ber-seed hanya di tes.
- Inti paket hanya standard library. Jangan menambah jaringan, penyimpanan, atau logging password.
- Setiap perubahan cara membuat password harus menjaga peluang yang seragam dan rumus entropi, disertai tes.
- `mypy` mode strict, panjang baris 88.
- Pesan CLI berbahasa Indonesia; README berbahasa Inggris; teks web ada di `web/i18n.js` (Inggris dan Indonesia).
- Fitur berstatus "planned" di SPEC belum ada; jangan ditulis seolah sudah ada.

## Deploy dan dampak ke repo lain

Push ke `main` menerbitkan demo ke GitHub Pages (`.github/workflows/pages.yml`).

- Workflow menyalin file web satu per satu. File baru di `web/` harus ditambahkan ke baris `cp`.
- File inti yang disalin ditentukan `CORE_FILES` di `scripts/build_web.py` dan `web/bridge.js`.
- `cassandra-home` memuat inti ini dari `/localkey/py/localkey/`. Perubahan signature `random_password`, versi Pyodide, atau teks `web/i18n.js` perlu diselaraskan di sana.

## Git: commit & push (wajib)

Berlaku untuk semua agent dan semua perubahan, sekecil apa pun.

1. **Sebelum commit & push, tanya dulu** ke pengguna: mau commit & push sendiri, atau agent yang melakukannya? Tunggu jawabannya.
2. Bila pengguna memilih sendiri: jangan jalankan `git commit` atau `git push`. Cukup sebutkan file yang berubah.
3. Bila agent yang melakukannya: **tanya lagi mau diisi apa pesan commit-nya**, lalu pakai pesan itu persis. Jangan mengarang pesan, dan jangan commit sebelum dijawab.
4. Persetujuan hanya berlaku untuk commit & push saat itu. Untuk perubahan berikutnya, tanya lagi.

### Identitas (bila agent yang commit & push)

Author **dan** committer harus `cassieorcasey <sheishirorakki@gmail.com>`. Atur di repo ini (tanpa `--global`):

```bash
git config user.name "cassieorcasey"
git config user.email "sheishirorakki@gmail.com"
git commit -m "<pesan dari pengguna>"
git log -1 --format='%an <%ae> | %cn <%ce>'
```

Variabel lingkungan `GIT_AUTHOR_*` dan `GIT_COMMITTER_*` mengalahkan `git config`. Bila `git log` menampilkan identitas lain, hapus variabel itu, jalankan `git commit --amend --reset-author --no-edit` pada commit yang belum di-push, lalu periksa lagi sebelum push.

### Verifikasi lewat API GitHub (wajib, setelah push)

Jalankan untuk setiap commit yang baru di-push (ganti `HEAD` dengan SHA lain bila lebih dari satu):

```bash
gh api "repos/cassieorcasey/localkey/commits/$(git rev-parse HEAD)" --jq '[.author.login, .committer.login, .commit.author.email, .commit.committer.email]'
```

Hasil yang benar:

```json
["cassieorcasey","cassieorcasey","sheishirorakki@gmail.com","sheishirorakki@gmail.com"]
```

`author.login` harus `cassieorcasey` (id akun 217584528). Tanpa `gh`, pakai `GET https://api.github.com/repos/cassieorcasey/localkey/commits/<sha>` (repo privat perlu autentikasi) atau tool `get_commit` bila tersedia.

Laporkan hasilnya ke pengguna. Bila tidak cocok, atau API tidak bisa diakses, katakan apa adanya dan jangan menyebutnya terverifikasi. Jangan rewrite history atau force push tanpa izin.
