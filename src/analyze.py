"""Score the forecasts -> results/summary.json + a printed table.

Brier score, accuracy at the 0.5 threshold, an overconfidence index (mean confidence minus
accuracy), 10-bin calibration (reliability diagram data), the election head-to-head (LLM vs
the IOV statistical model vs always-0.5), and the forecast-vs-retrieval split for the
general battery.
"""
from __future__ import annotations
import json
from pathlib import Path
from collections import defaultdict
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
from src.questions import ELECTION  # noqa: E402

def brier(ps, ys):
    ps, ys = np.asarray(ps, float), np.asarray(ys, float)
    return float(np.mean((ps - ys) ** 2)) if len(ps) else float("nan")

def acc(ps, ys):
    ps, ys = np.asarray(ps, float), np.asarray(ys, float)
    return float(np.mean((ps >= 0.5) == (ys >= 0.5))) if len(ps) else float("nan")

def overconf(ps, ys):
    ps, ys = np.asarray(ps, float), np.asarray(ys, float)
    if not len(ps):
        return float("nan")
    conf = np.maximum(ps, 1 - ps)
    correct = (ps >= 0.5) == (ys >= 0.5)
    return float(np.mean(conf) - np.mean(correct))

def reliability(ps, ys, nbins=10):
    ps, ys = np.asarray(ps, float), np.asarray(ys, float)
    edges = np.linspace(0, 1, nbins + 1)
    out = []
    for i in range(nbins):
        lo, hi = edges[i], edges[i + 1]
        m = (ps >= lo) & (ps < hi) if i < nbins - 1 else (ps >= lo) & (ps <= hi)
        if m.sum() == 0:
            continue
        out.append({"bin": [round(lo, 2), round(hi, 2)], "n": int(m.sum()),
                    "mean_pred": float(ps[m].mean()), "obs_freq": float(ys[m].mean())})
    return out

def main():
    d = json.loads((ROOT / "results" / "run.json").read_text())
    recs = [r for r in d["records"] if r.get("prob") is not None]
    models = d["meta"]["models"]

    summary = {"meta": d["meta"], "election": {}, "general": {}, "reliability": {}, "baselines": {}}

    # ---- baselines ----
    # IOV statistical model on the 16 races
    iov_ps = [dwin for (_, _, _, _, dwin, _) in ELECTION]
    iov_ys = [a for (_, _, _, _, _, a) in ELECTION]
    summary["baselines"]["iov_model_brier"] = brier(iov_ps, iov_ys)
    summary["baselines"]["always_0.5_brier"] = 0.25
    summary["baselines"]["iov_model_acc"] = acc(iov_ps, iov_ys)
    # incumbent/base-rate style: 민주 won 12/16 -> base rate
    base = sum(iov_ys) / len(iov_ys)
    summary["baselines"]["baserate_brier"] = brier([base] * 16, iov_ys)

    print(f"{'IOV model (election)':28} Brier {summary['baselines']['iov_model_brier']:.3f}  acc {summary['baselines']['iov_model_acc']:.2f}")
    print(f"{'always-0.5':28} Brier 0.250\n")

    # ---- election: per model, per condition ----
    print("=== ELECTION (16 races; vs actual) ===")
    print(f"{'model':30}{'cond':>10}{'Brier':>8}{'acc':>6}{'overconf':>10}")
    for m in models:
        for cond in ("KNOWLEDGE", "POLLS"):
            rs = [r for r in recs if r["task"] == "election" and r["model"] == m and r["cond"] == cond]
            if not rs:
                continue
            ps = [r["prob"] for r in rs]; ys = [r["answer"] for r in rs]
            e = {"n": len(rs), "brier": brier(ps, ys), "acc": acc(ps, ys), "overconf": overconf(ps, ys)}
            summary["election"][f"{m}|{cond}"] = e
            print(f"{m:30}{cond:>10}{e['brier']:>8.3f}{e['acc']:>6.2f}{e['overconf']:>+10.2f}")

    # ---- general: per model, forecast vs retrieval ----
    print("\n=== GENERAL battery (per model) ===")
    print(f"{'model':30}{'split':>10}{'n':>4}{'Brier':>8}{'acc':>6}{'overconf':>10}")
    pooled_fc_ps, pooled_fc_ys = [], []
    for m in models:
        for split, want in (("forecast", True), ("retrieval", False)):
            rs = [r for r in recs if r["task"] == "general" and r["model"] == m and r["is_forecast"] == want]
            if not rs:
                continue
            ps = [r["prob"] for r in rs]; ys = [r["answer"] for r in rs]
            e = {"n": len(rs), "brier": brier(ps, ys), "acc": acc(ps, ys), "overconf": overconf(ps, ys)}
            summary["general"][f"{m}|{split}"] = e
            print(f"{m:30}{split:>10}{len(rs):>4}{e['brier']:>8.3f}{e['acc']:>6.2f}{e['overconf']:>+10.2f}")
            if split == "forecast":
                pooled_fc_ps += ps; pooled_fc_ys += ys
                summary["reliability"][m] = reliability(ps, ys)

    # pooled forecast reliability (all models, forecast items only) + election KNOWLEDGE pooled
    summary["reliability"]["_pooled_forecast"] = reliability(pooled_fc_ps, pooled_fc_ys)
    summary["pooled_forecast"] = {"n": len(pooled_fc_ps), "brier": brier(pooled_fc_ps, pooled_fc_ys),
                                  "acc": acc(pooled_fc_ps, pooled_fc_ys), "overconf": overconf(pooled_fc_ps, pooled_fc_ys)}
    print(f"\nPOOLED forecast (general): n={summary['pooled_forecast']['n']} "
          f"Brier {summary['pooled_forecast']['brier']:.3f} acc {summary['pooled_forecast']['acc']:.2f} "
          f"overconf {summary['pooled_forecast']['overconf']:+.2f}")

    (ROOT / "results" / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2))
    print("\nwrote results/summary.json")

if __name__ == "__main__":
    main()
