import hashlib
import json
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from release_assets import main  # noqa: E402

FIXTURE = ROOT / "web/tests/fixtures/boop2-tiny"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def repo(tmp_path):
    """A model folder holding the tiny format 4 fixture, and a release folder with its one large asset."""
    browser = tmp_path / "models/tiny/browser"
    shutil.copytree(FIXTURE, browser)
    release = tmp_path / "release"
    release.mkdir()
    (release / "tiny.pt").write_bytes(b"weights")
    man = json.loads((browser / "boop2-tiny.int4.manifest.json").read_text())
    man["source_weights_sha256"] = sha(release / "tiny.pt")
    (browser / "boop2-tiny.int4.manifest.json").write_text(json.dumps(man))
    cfg = {
        "assets": [{"file": "tiny.pt", "sha256": sha(release / "tiny.pt")}],
        "browser": {"manifest": "browser/boop2-tiny.int4.manifest.json"},
        "weights": {"sha256": sha(release / "tiny.pt")},
    }
    (tmp_path / "models/tiny/config.json").write_text(json.dumps(cfg))
    return release, browser, man


def test_format4_release_holds_every_browser_file(tmp_path):
    release, _, man = repo(tmp_path)
    main("tiny", release, tmp_path)
    for f in [man["tokenizer"], *man["shards"]]:
        assert sha(release / f["file"]) == f["sha256"]


def test_a_changed_shard_is_refused(tmp_path):
    release, browser, man = repo(tmp_path)
    p = browser / man["shards"][0]["file"]
    p.write_bytes(
        p.read_bytes()[:-1] + b"\x00"
        if p.read_bytes()[-1:] != b"\x00"
        else p.read_bytes()[:-1] + b"\x01"
    )
    with pytest.raises(SystemExit):
        main("tiny", release, tmp_path)


def test_a_file_kept_in_parts_is_joined_and_checked(tmp_path):
    release, _, _ = repo(tmp_path)
    data = (release / "tiny.pt").read_bytes()
    (release / "tiny.pt").unlink()
    (release / "tiny.pt.part-000").write_bytes(data[:3])
    (release / "tiny.pt.part-001").write_bytes(data[3:])
    main("tiny", release, tmp_path)
    assert (release / "tiny.pt").read_bytes() == data
    assert not list(release.glob("*.part-*"))


def test_a_missing_part_is_refused(tmp_path):
    release, _, _ = repo(tmp_path)
    (release / "tiny.pt").rename(release / "tiny.pt.part-000")
    (release / "tiny.pt.part-002").write_bytes(b"x")
    with pytest.raises(SystemExit):
        main("tiny", release, tmp_path)
