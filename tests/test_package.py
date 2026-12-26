import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_artifact(tmp_path: Path) -> None:
    cmd = [
        sys.executable,
        "-c",
        "from scripts.build_web import build;from pathlib import Path;"
        f"build(Path({str(tmp_path)!r}),True)",
    ]
    subprocess.run(cmd, cwd=ROOT, check=True)
    manifest = tmp_path / "py/manifest.json"
    first = manifest.read_bytes()
    assert json.loads(first)["version"] == "1.1.0"
    assert (tmp_path / "py/localkey/constraints.py").is_file()
    subprocess.run(cmd, cwd=ROOT, check=True)
    assert first == manifest.read_bytes()
    for entry in json.loads(first)["files"]:
        path = tmp_path / entry["path"]
        assert path.name not in {"cli.py", "__main__.py"}
        assert hashlib.sha256(path.read_bytes()).hexdigest() == entry["sha256"]
    dest = tmp_path / "localkey"
    dest.mkdir()
    for name in ["__init__.py", "entropy.py", "generators.py"]:
        shutil.copyfile(tmp_path / "py/localkey" / name, dest / name)
    subprocess.run(
        [
            sys.executable,
            "-I",
            "-c",
            f"""
import sys
sys.path.insert(0,{str(tmp_path)!r})
import localkey
r=localkey.random_password(length=16,lowercase=True,uppercase=True,digits=True,
 symbols=True,require_each=True,exclude_ambiguous=False)
assert len(r.value)==16 and r.strength=='kuat' and r.entropy_bits==104.5925141352476
""",
        ],
        check=True,
    )
