"""Load and validate a Boop run: one model config (configs/models/*.json) plus one hardware config
(configs/gpu/*.json or configs/tpu/*.json).

The model config is hardware-independent: architecture, tokeniser, data and training recipe. Its
canonical SHA-256 (the "recipe fingerprint") is stored in every checkpoint, so a checkpoint resumes
on any back-end that runs the same recipe. Hardware settings (precision details, micro-batch
candidates, session limits) never enter the fingerprint.

`plan(...)` returns one flat dict used by the training loop: the model config's "training" section
at the top level, plus "model", "tokenizer", "data", "hardware" and "session".
"""

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RECIPE_KEYS = ("model", "tokenizer", "data", "training")


class ConfigError(ValueError):
    pass


def resolve(path_or_name, kind):
    """'boop-2' -> configs/models/boop-2.json; 't4x2' -> configs/gpu/t4x2.json; a path is used as is."""
    p = Path(path_or_name)
    if p.suffix == ".json" and p.exists():
        return p
    sub = {"model": ["models"], "hardware": ["gpu", "tpu"]}[kind]
    for s in sub:
        q = ROOT / "configs" / s / f"{path_or_name}.json"
        if q.exists():
            return q
    raise ConfigError(f"no {kind} config called {path_or_name!r} (looked in configs/{'/, configs/'.join(sub)}/)")


def recipe_sha256(model_cfg):
    canon = json.dumps({k: model_cfg[k] for k in RECIPE_KEYS}, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canon.encode()).hexdigest()


def load(model="boop-2", hardware="t4x2"):
    mp, hp = resolve(model, "model"), resolve(hardware, "hardware")
    m = json.loads(mp.read_text())
    h = json.loads(hp.read_text())
    plan = dict(m["training"])
    plan.update(model=m["model"], tokenizer=m["tokenizer"], data=m["data"], hardware=h, session=h["session"],
                name=m["name"], architecture=m["architecture"], recipe_sha256=recipe_sha256(m),
                config_paths={"model": str(mp.relative_to(ROOT)) if mp.is_relative_to(ROOT) else str(mp),
                              "hardware": str(hp.relative_to(ROOT)) if hp.is_relative_to(ROOT) else str(hp)})
    validate(plan)
    return plan


def validate(plan):
    """Raise ConfigError listing every problem found; return the plan if it is consistent."""
    errs = []
    m, h = plan["model"], plan["hardware"]
    need = ("vocab", "width", "layers", "heads", "head_dim", "ffn", "context", "rope_theta", "norm_eps", "parameters", "init_seed")
    errs += [f"model.{k} missing" for k in need if k not in m]
    if not errs:
        if plan.get("architecture") != "boop2":
            errs.append(f"unknown architecture {plan.get('architecture')!r} (supported: boop2)")
        if m["heads"] * m["head_dim"] != m["width"]:
            errs.append("model.heads * model.head_dim must equal model.width")
        n = m["vocab"] * m["width"] + m["layers"] * (4 * m["width"] ** 2 + 3 * m["width"] * m["ffn"] + 2 * m["width"]) + m["width"]
        if n != m["parameters"]:
            errs.append(f"model.parameters says {m['parameters']:,} but the architecture has {n:,}")
        if plan["tokenizer"].get("vocab") != m["vocab"]:
            errs.append("tokenizer.vocab must equal model.vocab")
        if plan["seq"] > m["context"]:
            errs.append("training.seq exceeds model.context")
    rows, seq = plan.get("global_rows_per_update"), plan.get("seq")
    if rows and seq and plan.get("global_positions_per_update") != rows * seq:
        errs.append("global_positions_per_update must equal global_rows_per_update * seq")
    dev = h.get("devices")
    if not dev or rows % dev:
        errs.append(f"hardware.devices ({dev}) must divide global_rows_per_update ({rows})")
    for b, *_ in h.get("candidates", []):
        if dev and (rows // dev) % b:
            errs.append(f"micro-batch candidate {b} does not divide {rows // dev} rows per device")
    for b, a in (h.get("calibration") or {}).get("candidates", []):
        if dev and b * a * dev != rows:
            errs.append(f"calibration candidate {b}x{a} on {dev} devices is not {rows} rows")
    names = set()
    for i, ph in enumerate(plan.get("phases", [])):
        for k in ("name", "data", "peak_lr", "warmup_updates", "final_lr_fraction"):
            if k not in ph:
                errs.append(f"phases[{i}].{k} missing")
        if ph.get("name") in names:
            errs.append(f"duplicate phase name {ph.get('name')}")
        names.add(ph.get("name"))
        rep = ph.get("replay")
        if rep and not 0 < rep["rows_per_update"] < rows:
            errs.append(f"phases[{i}].replay.rows_per_update out of range")
        if not 0 < ph.get("peak_lr", 0) < 1e-2:
            errs.append(f"phases[{i}].peak_lr {ph.get('peak_lr')} is implausible")
    if not plan.get("phases"):
        errs.append("no training phases")
    s = plan.get("session") or {}
    if not (0 < s.get("cap_hours", 0) <= 12 and 0 <= s.get("safety_margin_minutes", -1) < 60 * s.get("cap_hours", 0)):
        errs.append("hardware.session needs 0 < cap_hours <= 12 and a smaller safety margin")
    if errs:
        raise ConfigError("; ".join(errs))
    return plan


def model_config(plan):
    """boop.model2.Config for the plan's architecture."""
    from boop import model2
    keys = ("vocab", "width", "layers", "heads", "head_dim", "ffn", "context", "rope_theta", "norm_eps")
    return model2.Config(**{k: plan["model"][k] for k in keys})
