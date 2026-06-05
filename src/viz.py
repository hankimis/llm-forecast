"""Figures from results/summary.json -> paper/figs/.
  fig1_reliability.png  - MONEY SHOT: calibration / reliability diagram (forecast items)
  fig2_election.png     - head-to-head Brier: LLMs vs the IOV statistical model vs chance
  fig3_retrieval.png    - the natural experiment: forecast vs retrieval Brier per model
  fig4_overconfidence.png - overconfidence index per model (election + general)
"""
from __future__ import annotations
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams.update({"font.family": "AppleGothic", "axes.unicode_minus": False, "figure.dpi": 140})
ROOT = Path(__file__).resolve().parent.parent
FIGS = ROOT / "paper" / "figs"; FIGS.mkdir(parents=True, exist_ok=True)
BLUE, RED, GREEN, GOLD, PURPLE, GREY, INK = "#2e6fb0", "#c0392b", "#2a7f3f", "#c9962a", "#7a4fb0", "#8a8f98", "#222831"
MC = {"gpt-4o-mini": BLUE, "gpt-4o": "#1f4e79", "claude-haiku-4-5-20251001": GOLD, "claude-sonnet-4-6": "#9a6f12"}

def short(m):
    return m.replace("-20251001", "").replace("claude-", "").replace("-4-5", "-4.5").replace("-4-6", "-4.6")

def load():
    return json.loads((ROOT / "results" / "summary.json").read_text())

def fig_reliability(s):
    fig, ax = plt.subplots(figsize=(7.4, 7.0))
    ax.plot([0, 1], [0, 1], "--", color=GREY, lw=1.4, label="perfect calibration", zorder=1)
    pooled = s["reliability"].get("_pooled_forecast", [])
    if pooled:
        xs = [b["mean_pred"] for b in pooled]; ys = [b["obs_freq"] for b in pooled]
        ns = [b["n"] for b in pooled]
        ax.plot(xs, ys, "-o", color=INK, lw=2.6, ms=[6 + n for n in ns][0] if ns else 7,
                label="all LLM forecasts (pooled)", zorder=4)
        ax.scatter(xs, ys, s=[20 + 8 * n for n in ns], color=INK, zorder=5, edgecolor="white")
    ax.fill_between([0, 0.5], [0, 0.5], [0, 0], color=RED, alpha=0.04)
    ax.fill_between([0.5, 1], [1, 1], [0.5, 1], color=RED, alpha=0.04)
    ax.text(0.78, 0.18, "overconfident\nzone", color=RED, fontsize=9, alpha=0.7, ha="center")
    ax.set_xlabel("LLM stated probability"); ax.set_ylabel("actual frequency of the event")
    ax.set_title("Are LLM forecasts calibrated?\nReliability diagram, post-cutoff (genuine forecast) items only",
                 fontsize=13, weight="bold")
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_aspect("equal")
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.grid(alpha=0.2); ax.legend(frameon=False, fontsize=9, loc="upper left")
    fig.tight_layout(); fig.savefig(FIGS / "fig1_reliability.png", bbox_inches="tight"); plt.close(fig); print("fig1_reliability.png")

def fig_election(s):
    models = s["meta"]["models"]
    labels, briers, colors = [], [], []
    for m in models:
        for cond in ("KNOWLEDGE", "POLLS"):
            e = s["election"].get(f"{m}|{cond}")
            if not e:
                continue
            labels.append(f"{short(m)}\n{cond.lower()}"); briers.append(e["brier"])
            colors.append(MC.get(m, BLUE) if cond == "KNOWLEDGE" else GREEN)
    labels += ["IOV model\n(stats)", "always 50%"]
    briers += [s["baselines"]["iov_model_brier"], 0.25]
    colors += [PURPLE, GREY]
    fig, ax = plt.subplots(figsize=(10, 5.2))
    x = np.arange(len(briers))
    bars = ax.bar(x, briers, color=colors, edgecolor="white")
    ax.axhline(0.25, color=GREY, ls="--", lw=1, alpha=0.7)
    ax.axhline(s["baselines"]["iov_model_brier"], color=PURPLE, ls=":", lw=1.4, alpha=0.8)
    for xi, b in zip(x, briers):
        ax.text(xi, b + 0.004, f"{b:.3f}", ha="center", fontsize=8.5)
    ax.set_xticks(x); ax.set_xticklabels(labels, fontsize=8)
    ax.set_ylabel("Brier score (lower = better)")
    ax.set_title("2026 Korean election: LLMs vs a simple statistical model\nForecasting the same 16 races. The stats model and chance are the reference lines.",
                 fontsize=12.5, weight="bold")
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.grid(axis="y", alpha=0.25); fig.tight_layout(); fig.savefig(FIGS / "fig2_election.png", bbox_inches="tight"); plt.close(fig); print("fig2_election.png")

def fig_retrieval(s):
    """Each model's PRIMARY regime on the 2024-2025 battery: the 2023-cutoff models can
    only forecast; the 2025-cutoff models mostly retrieve. (n=2 forecast cells for the
    late models are too thin to plot and are omitted.)"""
    models = s["meta"]["models"]
    fig, ax = plt.subplots(figsize=(8.6, 5.2))
    bars = []
    for m in models:
        fc = s["general"].get(f"{m}|forecast", {})
        rt = s["general"].get(f"{m}|retrieval", {})
        # primary regime = the one with the larger sample
        if rt.get("n", 0) >= fc.get("n", 0):
            bars.append((short(m), rt.get("brier", np.nan), rt.get("n", 0), "retrieval", GREEN))
        else:
            bars.append((short(m), fc.get("brier", np.nan), fc.get("n", 0), "forecast", RED))
    x = np.arange(len(bars))
    ax.bar(x, [b[1] for b in bars], 0.62, color=[b[4] for b in bars], edgecolor="white")
    ax.axhline(0.25, color=GREY, ls="--", lw=1, alpha=0.7); ax.text(len(bars)-0.55, 0.258, "chance", fontsize=8.5, color=GREY)
    for xi, b in zip(x, bars):
        ax.text(xi, b[1] + 0.006, f"{b[1]:.2f}", ha="center", fontsize=9, weight="bold")
        ax.text(xi, b[1] + 0.028, f"{b[3]}\n(n={b[2]})", ha="center", fontsize=8, color=GREY)
    ax.set_xticks(x); ax.set_xticklabels([b[0] for b in bars], fontsize=9.5)
    ax.set_ylabel("Brier score on the 2024-2025 battery")
    ax.set_ylim(0, 0.32)
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=RED, label="must forecast (cutoff 2023-10)"),
                       Patch(color=GREEN, label="can retrieve (cutoff 2025)")], frameon=False, fontsize=9, loc="upper right")
    ax.set_title("Remembering is not forecasting\nThe 2023-cutoff models forecast (and barely beat chance); the 2025 models remember.",
                 fontsize=12, weight="bold")
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.grid(axis="y", alpha=0.25); fig.tight_layout(); fig.savefig(FIGS / "fig3_retrieval.png", bbox_inches="tight"); plt.close(fig); print("fig3_retrieval.png")

def fig_overconfidence(s):
    models = s["meta"]["models"]
    fig, ax = plt.subplots(figsize=(8.4, 5))
    oc = []
    for m in models:
        e = s["election"].get(f"{m}|KNOWLEDGE", {})
        g = s["general"].get(f"{m}|forecast", {})
        oc.append((short(m), e.get("overconf", np.nan), g.get("overconf", np.nan)))
    x = np.arange(len(models)); w = 0.38
    ax.bar(x - w/2, [o[1] for o in oc], w, color=BLUE, label="election (knowledge)")
    ax.bar(x + w/2, [o[2] for o in oc], w, color=GOLD, label="general (forecast)")
    ax.axhline(0, color=INK, lw=1)
    ax.set_xticks(x); ax.set_xticklabels([o[0] for o in oc], fontsize=9)
    ax.set_ylabel("overconfidence  (mean confidence - accuracy)")
    ax.set_title("Overconfidence index\nPositive = the model's stated confidence exceeds how often it is right.",
                 fontsize=12, weight="bold")
    ax.legend(frameon=False, fontsize=9)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.grid(axis="y", alpha=0.25); fig.tight_layout(); fig.savefig(FIGS / "fig4_overconfidence.png", bbox_inches="tight"); plt.close(fig); print("fig4_overconfidence.png")

if __name__ == "__main__":
    s = load()
    fig_reliability(s); fig_election(s); fig_retrieval(s); fig_overconfidence(s)
