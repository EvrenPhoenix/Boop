"""Every Python file in the repository must at least compile.

Scripts such as the evaluators are not imported by other tests, so a syntax error in one
(for example a 'global' statement placed after the name is used) would otherwise go unnoticed.
"""

import py_compile
import subprocess

import pytest

from boop.paths import repo_root

ROOT = repo_root()


def tracked_python_files():
    out = subprocess.run(["git", "ls-files", "*.py"], cwd=ROOT, capture_output=True, text=True)
    files = [ROOT / f for f in out.stdout.split()] if out.returncode == 0 else []
    return files or sorted(
        p for p in ROOT.rglob("*.py") if "node_modules" not in p.parts and ".venv" not in p.parts
    )


@pytest.mark.parametrize("path", tracked_python_files(), ids=lambda p: str(p.relative_to(ROOT)))
def test_compiles(path, tmp_path):
    py_compile.compile(str(path), cfile=str(tmp_path / "out.pyc"), doraise=True)
