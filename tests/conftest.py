"""Shared fixtures. The tests are light: no full training runs, CPU only, a few seconds each."""

import hashlib
import json
from pathlib import Path

import pytest
import torch

from boop.inference import load_boop
from boop.paths import model_config, model_dir, registry

ROOT = Path(__file__).resolve().parents[1]
MODEL_IDS = [m["id"] for m in registry()["models"]]


def sha256(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


@pytest.fixture(scope="session", autouse=True)
def _single_thread():
    torch.set_num_threads(1)


@pytest.fixture(scope="session")
def root() -> Path:
    return ROOT


@pytest.fixture(scope="session")
def boop1():
    """The released Boop-1 model and its tokeniser."""
    return load_boop(model="boop-1")


@pytest.fixture(scope="session")
def boop1_config() -> dict:
    return model_config("boop-1")


@pytest.fixture(scope="session")
def boop1_dir() -> Path:
    return model_dir("boop-1")


@pytest.fixture(scope="session")
def parity_fixtures(root) -> dict:
    return json.loads((root / "web/tests/fixtures/boop-1-parity.json").read_text(encoding="utf-8"))


def downloaded_asset(file_name: str) -> Path:
    """A large asset fetched by scripts/download_assets.py; skips the test if it is not present."""
    p = ROOT / "models" / "boop-1" / "checkpoints" / file_name
    if not p.is_file():
        pytest.skip(f"{file_name} not downloaded (run: python scripts/download_assets.py)")
    return p
