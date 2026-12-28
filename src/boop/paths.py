"""
Locate the Boop repository, its model registry and each model generation's files.

Every model generation lives in models/<id>/ with a config.json describing it,
and models/registry.json lists the generations. Set the BOOP_HOME environment
variable to point at a checkout if the package is used from elsewhere.
"""

import json
import os
from pathlib import Path


def repo_root() -> Path:
    env = os.environ.get("BOOP_HOME")
    if env:
        return Path(env).resolve()
    starts = [Path(__file__).resolve().parent, Path.cwd().resolve()]
    for start in starts:
        for p in [start, *start.parents]:
            if (p / "models" / "registry.json").is_file():
                return p
    raise FileNotFoundError(
        "Could not find the Boop repository (models/registry.json). "
        "Run from inside a checkout or set BOOP_HOME to its path."
    )


def registry() -> dict:
    with open(repo_root() / "models" / "registry.json", encoding="utf-8") as f:
        return json.load(f)


def default_model_id() -> str:
    models = registry()["models"]
    for m in models:
        if m.get("default"):
            return m["id"]
    return models[0]["id"]


def model_dir(model_id: str) -> Path:
    d = repo_root() / "models" / model_id
    if not (d / "config.json").is_file():
        known = ", ".join(m["id"] for m in registry()["models"])
        raise FileNotFoundError(f"Unknown model '{model_id}'. Known models: {known}")
    return d


def model_config(model_id: str) -> dict:
    with open(model_dir(model_id) / "config.json", encoding="utf-8") as f:
        return json.load(f)


def guard_not_in_models(path) -> Path:
    """Refuse to write inside models/, which holds released, checksummed files."""
    p = Path(path).resolve()
    try:
        models = (repo_root() / "models").resolve()
    except FileNotFoundError:
        return p
    if p == models or models in p.parents:
        raise SystemExit(
            f"Refusing to write to {p}: models/ holds released model files that must not change. "
            "Write to runs/ (the default) or another folder instead."
        )
    return p
