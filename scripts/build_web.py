"""Assemble same-origin assets. Production requires npm ci first."""

import argparse
import ast
import hashlib
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"
SRC = ROOT / "src/localkey"


def version() -> str:
    for stmt in ast.parse((SRC / "__init__.py").read_bytes()).body:
        if (
            isinstance(stmt, ast.Assign)
            and isinstance(stmt.targets[0], ast.Name)
            and stmt.targets[0].id == "__version__"
        ):
            return str(ast.literal_eval(stmt.value))
    raise ValueError("Missing version")


def build(dest: Path, core_only: bool = False) -> None:
    assets: dict[str, bytes] = {}
    for path in sorted(SRC.rglob("*")):
        if path.suffix in {".py", ".json", ".txt"} and path.name not in {
            "cli.py",
            "__main__.py",
        }:
            assets["py/localkey/" + path.relative_to(SRC).as_posix()] = (
                path.read_bytes()
            )
    # The old worker fetches exactly three files. Use the complete facade
    # only in the manifest; the three original public URLs remain usable.
    assets["py/localkey/chipper_init.py"] = assets.pop("py/localkey/__init__.py")
    assets["py/localkey/__init__.py"] = (
        b"from .generators import Result, random_password\n"
    )
    lock = json.loads((WEB / "package-lock.json").read_bytes())["packages"][
        "node_modules/pyodide"
    ]
    if not core_only:
        runtime = WEB / "node_modules/pyodide"
        if (
            json.loads((runtime / "package.json").read_bytes())["version"]
            != lock["version"]
        ):
            raise ValueError("Run npm ci")
        for name in (
            "pyodide.mjs",
            "pyodide.asm.wasm",
            "python_stdlib.zip",
            "pyodide-lock.json",
        ):
            assets["runtime/" + name] = (runtime / name).read_bytes()
        for path in sorted(runtime.iterdir()):
            if path.name.startswith(("LICENSE", "NOTICE")) or path.name in (
                "pyodide.asm.mjs",
                "pyodide.asm.js",
            ):
                assets["runtime/" + path.name] = path.read_bytes()
        if not any(
            k.startswith("runtime/pyodide.asm.") and k.endswith("js") for k in assets
        ):
            raise ValueError("Missing runtime glue")
        assets["runtime/LICENSE.txt"] = (WEB / "licenses/Pyodide.txt").read_bytes()
    entries = []
    for name, data in sorted(assets.items()):
        out = dest / name
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(data)
        entries.append(
            dict(path=name, size=len(data), sha256=hashlib.sha256(data).hexdigest())
        )
    manifest = dict(version=version(), runtime=lock["version"], files=entries)
    (dest / "py/manifest.json").write_bytes(
        (json.dumps(manifest, indent=2) + "\n").encode()
    )
    if dest != WEB:
        for name in ("index.html", "style.css", "app.js", "bridge.js", "i18n.js"):
            shutil.copyfile(WEB / name, dest / name)
    print("Asset bytes:", sum(map(len, assets.values())))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--core-only", action="store_true")
    parser.add_argument("--site", action="store_true")
    args = parser.parse_args()
    build(ROOT / "_site" if args.site else WEB, args.core_only)
