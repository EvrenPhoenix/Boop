"""The training loop shared by every back-end.

`train(x, args, plan, report)` runs the plan's phases from scratch (start 'fresh') or from the most
advanced trusted, compatible checkpoint (start 'resume'), with:

* a deadline watchdog from the hardware config's session cap and safety margin, and optional budgets
  (--max-updates for this session, --stop-after-phase);
* graceful interruption: SIGTERM or SIGINT on any rank leads to one coordinated save and a clean stop;
* periodic verified checkpoints, a final save marked 'finished' after the last phase, and a portable
  weights file at the end of every phase (never overwritten);
* NaN/Inf detection on the loss and gradient norm, train and held-out monitoring, throughput timing.

`x` is the back-end object (training/gpu/backend.py or training/tpu/backend.py): device, rank,
world, collectives, memory, and `make_engine(plan)`.
"""

import json
import math
import os
import signal
import time
from pathlib import Path

import numpy as np

from training.common import checkpoint as ckpt
from training.common import data as D
from training.common import weights as W
from training.common.optim import lr_at
from training.common.safety import fingerprints

T_START = time.time()


# ----------------------------------------------------------------------------- rank-file exchange
def rank_file(tag, rank):
    return Path("/tmp/boop-ranks") / f"{tag}-r{rank}.json"


def write_rank(tag, rank, obj):
    p = rank_file(tag, rank)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, default=str))


def collect(x, tag):
    x.barrier("collect-" + tag)
    if x.rank != 0:
        return None
    return [json.loads(rank_file(tag, r).read_text()) for r in range(x.world)]


def agree(x, ok, what):
    """Raise on every rank if a check failed on any rank."""
    import torch
    bad = x.all_reduce_sum(torch.tensor([0.0 if ok else 1.0], device=x.device)).item()
    if bad:
        raise SystemExit(f"check failed: {what}")


def rng_states():
    import random
    import torch
    return {"torch": torch.get_rng_state().numpy().tobytes().hex(), "numpy": str(np.random.get_state()[1][:4].tolist()),
            "python": hash(random.getstate()) & 0xFFFFFFFF}


# ---------------------------------------------------------------------------------------- updates
def run_update(x, eng, arrays, order, u, accum, want_checksum=False):
    mbs, _ = D.update_batches(arrays, order, u, x.rank, x.world, accum)
    lsum = None
    for b in mbs:
        loss, _ = eng.micro(eng.to_dev(b))
        lsum = loss if lsum is None else lsum + loss
    lr = lr_at(order.phase, u, order.updates)
    eng.update(lr)
    tot = x.all_reduce_sum(lsum) / x.world
    x.sync()
    out = [float(tot.item()), None, lr]
    if want_checksum:
        out[1] = eng.checksum().cpu().tolist()
    return tuple(out)


def time_updates(x, eng, arrays, order, b, a, start, n_warm, n_time):
    """Throughput of complete updates (micro-batch b, accumulation a) after n_warm warm-up updates."""
    import torch
    t_c0 = time.time()
    for u in range(start, start + n_warm):
        run_update(x, eng, arrays, order, u, a)
    x.wait()
    x.barrier(f"t0-{b}-{a}")
    t0 = time.time()
    toks = 0
    for u in range(start + n_warm, start + n_warm + n_time):
        mbs, _ = D.update_batches(arrays, order, u, x.rank, x.world, a)
        toks += sum(m["ntok"] for m in mbs)
        for m in mbs:
            eng.micro(eng.to_dev(m))
        eng.update(lr_at(order.phase, u, order.updates))
        x.sync()
    x.wait()
    el = time.time() - t0
    slow = x.all_reduce_max(torch.tensor([el], device=x.device)).item()
    total = x.all_reduce_sum(torch.tensor([float(toks)], device=x.device)).item()
    mem = x.memory()
    peak = mem.get("peak_bytes")
    local_pct = 100.0 * peak / mem["total_bytes"] if peak and mem.get("total_bytes") else float(mem.get("used_percent") or 0)
    pct = x.all_reduce_max(torch.tensor([local_pct], device=x.device)).item()
    return {"updates_timed": n_time, "warmup_and_compile_s": round(t0 - t_c0, 1), "slowest_rank_s": round(slow, 3),
            "tokens_per_s": round(total / slow), "step_s": round(slow / n_time, 4), "memory_max_percent": round(pct, 1),
            "memory_measure": "reported peak" if peak else "sampled current use after the timed updates"}


# ----------------------------------------------------------------------------------------- train
class _Stop:
    requested = False

    @classmethod
    def install(cls):
        def handler(signum, frame):  # noqa: ARG001
            cls.requested = True
        for s in (signal.SIGTERM, signal.SIGINT):
            try:
                signal.signal(s, handler)
            except (ValueError, OSError):  # not in the main thread
                pass


def train(x, args, plan, report):
    import torch
    out = Path(args.out)
    fp = fingerprints(plan, args.data)
    arrays = {n: D.Arrays(args.data, n) for n in plan["data"]["train_arrays"]}
    phases = plan["phases"]
    eng = x.make_engine(plan)
    report.update(fingerprints=fp, attention=eng.attn, batch_per_device=args.batch, accum=args.accum, parameters=eng.n_params,
                  backend=type(eng).__name__)
    sess = plan["session"]
    cap_s = min(sess["cap_hours"], args.max_hours or sess["cap_hours"]) * 3600
    deadline = T_START + cap_s - sess["safety_margin_minutes"] * 60
    # hardware that can vanish without notice (free Colab) saves more often than the recipe asks
    ck_minutes = plan["hardware"].get("checkpoint_every_minutes", plan["checkpoint"]["every_minutes"])
    _Stop.install()
    pi, u0 = 0, 0
    counters = {"input_positions": 0, "nonpad_tokens": 0, "supervised_targets": 0, "by_phase": {}}
    report["resumed_from"] = None
    if args.start == "resume":
        st, meta = ckpt.load_best_available(search_dirs(args), fp, log=x.print0)
        if st is None:
            raise SystemExit("resume requested but no trusted compatible checkpoint loaded")
        eng.load(st)
        pi, u0 = st["progress"]["phase_index"], st["progress"]["update"]
        counters = st["progress"]["counters"]
        report["resumed_from"] = {"file": meta["file"], "sha256": meta["sha256"], "backend": st.get("backend"),
                                  "progress": {"phase_index": pi, "update": u0}}
        del st
    elif getattr(args, "init_weights", None):
        sd, wmeta = W.load(args.init_weights, expect_tokenizer=fp["tokenizer_sha256"], expect_recipe=fp["recipe_sha256"])
        eng.load_weights(sd)
        report["initialised_from_weights"] = {"file": Path(args.init_weights).name, "source": wmeta.get("source")}
    x.print0("start", {"phase": pi, "update": u0, "deadline_in_s": round(deadline - time.time()), "start": args.start})
    mem_samples = {"startup": x.memory()}
    timing = {"_setup_s": round(time.time() - T_START, 1)}
    last_ck = time.time()
    ev_hist = []
    session_updates = 0

    def save(kind="latest", finished=False):
        x.wait()
        write_rank("rng", x.rank, rng_states())
        allr = collect(x, "rng")
        if x.rank == 0:
            prog = {"phase_index": pi, "update": u, "phase": phases[pi]["name"], "counters": counters, "finished": finished}
            st = eng.state(prog, fp, allr)
            st["plan"] = plan
            m = ckpt.save(st, out / "checkpoints", pi, u, fp, keep=plan["checkpoint"]["keep_verified"], kind=kind)
            x.print0("checkpoint", m["file"], m["bytes"], m["seconds"], "s")
        x.barrier("ckpt-" + kind)

    def phase_weights(ph_name):
        if x.rank == 0:
            p = out / "weights" / f"{plan['name']}-{ph_name}-end.pt"
            p.parent.mkdir(parents=True, exist_ok=True)
            if p.exists():
                p = p.with_name(f"{p.stem}-{time.strftime('%Y%m%dT%H%M%S')}.pt")
            W.save(eng.model.state_dict(), p, name=plan["name"], recipe_sha256=fp["recipe_sha256"],
                   tokenizer_sha256=fp["tokenizer_sha256"], model_cfg=plan["model"],
                   source={"phase": ph_name, "backend": type(eng).__name__, "code_sha256": fp.get("code_sha256")}, counters=counters)
        x.barrier("weights")

    u = u0
    stop = None
    while pi < len(phases) and stop is None:
        ph = phases[pi]
        order = D.PhaseOrder(ph, arrays, plan["data_seed"] + 1000 * pi, plan["global_rows_per_update"])
        report.setdefault("phases", {})[ph["name"]] = D.describe(arrays, order)
        pc = counters["by_phase"].setdefault(ph["name"], {"updates": 0, "nonpad_tokens": 0, "supervised_targets": 0, "input_positions": 0})
        acc_loss = torch.zeros((), device=x.device)
        acc_n = 0
        bad = torch.zeros((), device=x.device)
        t_phase = time.time()
        tok_phase0 = pc["nonpad_tokens"]
        u_phase0 = u
        guard = ph.get("forgetting_guard")
        gkey = f"guard_reference_{ph['name']}"
        if guard and gkey not in counters:
            # reference before the phase's first update, kept in the counters so a resume reuses it
            ev0 = evaluate_heldout(x, eng, args, plan)
            counters[gkey] = general_bpb(ev0, guard)
            x.print0("forgetting guard reference", ph["name"], counters[gkey], json.dumps(ev0))
            if x.rank == 0:
                with (out / "eval_log.jsonl").open("a") as f:
                    f.write(json.dumps({"phase": ph["name"], "update": u, "reference": True, **ev0}) + "\n")
        while u < order.updates:
            tu = time.time()
            mbs, meta = D.update_batches(arrays, order, u, x.rank, x.world, args.accum)
            t_in = time.time() - tu
            for b in mbs:
                loss, _ = eng.micro(eng.to_dev(b))
                acc_loss = acc_loss + loss
            lr = lr_at(ph, u, order.updates)
            norm = eng.update(lr)
            bad = bad + (~torch.isfinite(norm)).float()
            x.sync()
            acc_n += 1
            n_tok = meta["global_tokens"]
            for c in (counters, pc):
                c["nonpad_tokens"] += n_tok
                c["supervised_targets"] += meta["global_valid"]
                c["input_positions"] += plan["global_positions_per_update"]
            pc["updates"] += 1
            u += 1
            session_updates += 1
            n_done = u - u0
            if n_done in (1, 11, 61):
                # synchronised timing boundaries: update 1 includes compilation, 2-11 are the first ten
                # updates after it, 12-61 are fifty steady-state updates
                x.wait()
                x.barrier(f"timing-{n_done}")
                now = time.time()
                if n_done == 1:
                    timing["first_update_s"] = round(now - T_START - (timing.get("_setup_s") or 0), 1)
                    mem_samples["after_first_update"] = x.memory()
                else:
                    span = "first10" if n_done == 11 else "steady50"
                    el = x.all_reduce_max(torch.tensor([now - timing["_t"]], device=x.device)).item()
                    n_up = 10 if n_done == 11 else 50
                    timing[span] = {"updates": n_up, "slowest_rank_s": round(el, 2), "nonpad_tokens": timing["_tok"],
                                    "tokens_per_s": round(timing["_tok"] / el), "supervised_targets_per_s": round(timing["_tgt"] / el),
                                    "step_s": round(el / n_up, 3), "host_input_s_per_update": round(timing["_in"] / n_up, 4),
                                    "batch_per_device": args.batch, "accum": args.accum}
                    mem_samples["after10" if n_done == 11 else "steady"] = x.memory()
                    x.print0("timing", span, timing[span])
                timing["_t"], timing["_tok"], timing["_tgt"], timing["_in"] = time.time(), 0, 0, 0.0
            elif "_t" in timing:
                timing["_tok"] += n_tok
                timing["_tgt"] += meta["global_valid"]
                timing["_in"] += t_in
            if u % args.log_every == 0 or u == order.updates:
                tot = (x.all_reduce_sum(acc_loss) / x.world / acc_n).item()
                nb = x.all_reduce_sum(bad).item()
                if nb or not math.isfinite(tot):
                    raise SystemExit(f"non-finite loss or gradient at {ph['name']} update {u}; last checkpoint is intact")
                el = max(1e-9, time.time() - t_phase)
                row = {"phase": ph["name"], "update": u, "of": order.updates, "loss": round(tot, 4), "lr": lr,
                       "grad_norm": round(float(norm.item()), 4), "tokens": counters["nonpad_tokens"],
                       "elapsed_s": round(time.time() - T_START), "tok_s": round((pc["nonpad_tokens"] - tok_phase0) / el),
                       "eta_phase_s": round((order.updates - u) * el / max(1, u - u_phase0)),
                       **eng.log_extras()}
                x.print0(json.dumps(row))
                acc_loss = torch.zeros((), device=x.device)
                acc_n = 0
                bad = torch.zeros((), device=x.device)
                if x.rank == 0:
                    with (out / "train_log.jsonl").open("a") as f:
                        f.write(json.dumps(row) + "\n")
            if u % ph.get("eval_every", args.eval_every) == 0 or u == order.updates:
                ev = evaluate_heldout(x, eng, args, plan)
                x.print0("eval", json.dumps(ev))
                bpbs = [v["bits_per_byte"] for k, v in ev.items() if k.startswith("heldout")]
                kind = ph.get("metric") or ("heldout_bpb" if ph["name"] == "pretrain" else "sft_dev_loss")
                metric = sum(bpbs) / max(1, len(bpbs)) if kind == "heldout_bpb" else ev["sft.dev"]["loss"]
                ev_hist.append(metric)
                if len(ev_hist) >= 4 and ev_hist[-1] > ev_hist[-2] > ev_hist[-3] > ev_hist[-4]:
                    x.print0(f"warning: {ph['name']} development metric rose three evaluations running ({ev_hist[-4:]})")
                key = f"best_{ph['name']}"
                if x.rank == 0:
                    with (out / "eval_log.jsonl").open("a") as f:
                        f.write(json.dumps({"phase": ph["name"], "update": u, "metric": metric, **ev}) + "\n")
                    if metric < counters.get(key, float("inf")):
                        counters[key] = metric
                        snap = out / "snapshots"
                        snap.mkdir(exist_ok=True)
                        torch.save({k2: v.cpu() for k2, v in eng.model.state_dict().items()}, snap / f".best-{ph['name']}.tmp")
                        os.replace(snap / f".best-{ph['name']}.tmp", snap / f"best-{ph['name']}.pt")
                        (snap / f"best-{ph['name']}.json").write_text(json.dumps({"update": u, "metric": metric}))
                x.barrier("best")
                if guard:
                    g = general_bpb(ev, guard)
                    if g > counters[gkey] * (1 + guard["max_rise"]):
                        x.print0(f"forgetting guard: general held-out bits per byte {g} above {counters[gkey]} "
                                 f"by more than {guard['max_rise']:.1%}; saving and stopping")
                        save()
                        phase_weights(ph["name"] + "-guard")
                        stop = "forgetting guard"
                        break
            if ph.get("snapshots") and u % max(1, order.updates // ph["snapshots"]) == 0 and u < order.updates:
                if x.rank == 0:
                    snap = out / "snapshots"
                    snap.mkdir(exist_ok=True)
                    torch.save({k2: v.cpu() for k2, v in eng.model.state_dict().items()}, snap / f"{ph['name']}-u{u:05d}.pt")
                x.barrier("snapshot")
            # update budget: every rank counts the same updates, so no collective is needed
            if args.max_updates and session_updates >= args.max_updates and u < order.updates:
                x.print0("update budget reached: saving and stopping")
                save()
                stop = "update budget"
                break
            # watchdog: one coordinated decision every 20 updates (deadline, signal, periodic save)
            if u % 20 == 0 or u == order.updates:
                me = x.rank == 0
                want = [1.0 if (me and time.time() > deadline) else 0.0, 0.0,
                        1.0 if _Stop.requested else 0.0,
                        1.0 if (me and time.time() - last_ck > ck_minutes * 60) else 0.0]
                dec = x.all_reduce_sum(torch.tensor(want, device=x.device)).cpu().tolist()
                why = [n for n, v in zip(("deadline", "update budget", "interrupt signal"), dec[:3]) if v > 0]
                if why and u < order.updates:
                    x.print0(f"{', '.join(why)}: saving and stopping")
                    save()
                    stop = why[0]
                    break
                if dec[3] > 0 and u < order.updates:
                    save()
                    last_ck = time.time()
        if stop:
            break
        # phase finished: save, portable weights, move on
        last = pi == len(phases) - 1
        save(finished=last)
        phase_weights(ph["name"])
        x.barrier("phase-end")
        if args.stop_after_phase and ph["name"] == args.stop_after_phase and not last:
            stop = f"stop after phase {ph['name']}"
            pi += 1
            u = 0
            save()  # cursor at the start of the next phase, so a resume begins there
            break
        pi += 1
        u = 0
        last_ck = time.time()
    report["stopped_because"] = stop
    report["timing"] = {k: v for k, v in timing.items() if not k.startswith("_")}
    report["memory"] = mem_samples
    report["counters"] = counters
    report["finished"] = pi >= len(phases)
    report.update(eng.report_extras())
    write_rank("mem", x.rank, {"rank": x.rank, "device": str(x.device), "samples": mem_samples, "end": x.memory(),
                               "updates": counters["by_phase"]})
    report["memory_by_rank"] = collect(x, "mem")
    return report


def search_dirs(args):
    return [Path(args.out) / "checkpoints"] + [Path(p) for p in (args.resume_search or [])]


def general_bpb(ev, guard):
    """Mean bits per byte over held-out sources other than those the guard excludes (e.g. the new focus set)."""
    ex = tuple(guard.get("exclude_prefixes", ()))
    v = [r["bits_per_byte"] for k, r in ev.items() if k.startswith("heldout") and not k.startswith(ex)]
    return round(sum(v) / max(1, len(v)), 4)


def evaluate_heldout(x, eng, args, plan):
    """Bits per byte on each held-out prose source and loss on dialogue dev targets; each rank takes a
    disjoint slice, padded rows carry no weight, every row counted once."""
    import torch
    man = D.load_manifest(args.data)
    tb = torch.tensor(man["token_bytes"], dtype=torch.float32, device=x.device)
    res = {}
    names = (sorted(k for k in man["packed"] if k.startswith("heldout.dev.")) + ["sft.dev"]
             + sorted(k for k in man["packed"] if k.startswith("sft.dev_")))  # monitored only, e.g. sft.dev_task
    eng.model.eval()
    with torch.no_grad():
        for name in names:
            arr = D.Arrays(args.data, name)
            n = min(arr.rows, plan["eval"]["heldout_rows_per_source"] if name.startswith("heldout") else plan["eval"]["sft_dev_rows"])
            per = -(-n // x.world)
            idx = list(range(x.rank * per, min(n, (x.rank + 1) * per)))
            nats = torch.zeros((), device=x.device)
            byts = torch.zeros((), device=x.device)
            cnt = torch.zeros((), device=x.device)
            for i in range(0, per, 4):
                sel = idx[i:i + 4]
                real = len(sel)
                sel = (sel + [0] * 4)[:4] if sel else [0] * 4
                tok, seg, msk = D.gather({name: arr}, [(name, j) for j in sel])
                b = D.make_batch(tok, seg, msk, 1.0)
                b["w"][real:] = 0
                d = eng.to_dev(b)
                _, raw, _ = eng.forward_loss(d)
                w = d["w"].reshape(-1)
                nats = nats + raw
                byts = byts + (tb[d["tgt"].reshape(-1)] * (w > 0)).sum()
                cnt = cnt + (w > 0).sum()
            nats, byts, cnt = (x.all_reduce_sum(t) for t in (nats, byts, cnt))
            x.sync()
            nv, bv, cv = nats.item(), byts.item(), cnt.item()
            res[name] = {"loss": round(nv / max(cv, 1), 4), "targets": int(cv)}
            if name.startswith("heldout"):
                res[name]["bits_per_byte"] = round(nv / math.log(2) / max(bv, 1), 4)
    eng.model.train()
    return res
