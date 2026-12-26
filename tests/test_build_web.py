import importlib.util
import subprocess
import sys
from pathlib import Path
from types import ModuleType

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src" / "localkey"


def _load_build_web() -> ModuleType:
    spec = importlib.util.spec_from_file_location(
        "build_web", ROOT / "scripts" / "build_web.py"
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_copies_core_files_unchanged(tmp_path: Path) -> None:
    _load_build_web().build(dest=tmp_path, core_only=True)
    for name in ("entropy.py", "generators.py"):
        assert (tmp_path / "py" / "localkey" / name).read_bytes() == (
            SRC / name
        ).read_bytes()


def test_init_exports_random_password(tmp_path: Path) -> None:
    _load_build_web().build(dest=tmp_path, core_only=True)
    subprocess.run(
        [
            sys.executable,
            "-I",
            "-c",
            f"""
import sys
from pathlib import Path
sys.path.insert(0, {str(tmp_path / 'py')!r})
import localkey
assert Path(localkey.__file__).parent == Path({str(tmp_path / 'py/localkey')!r})
assert localkey.random_password(length=12).value
""",
        ],
        check=True,
    )
