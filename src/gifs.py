"""Animated GIFs for the README, from results/summary.json -> paper/figs/.
  gif1_calibration.gif - blink: perfect calibration vs the actual LLM curve
  gif2_election_race.gif - animated reveal of the election Brier bars
  gif3_retrieval.gif    - blink: the same models remembering vs forecasting
Run: python -m src.gifs   (after analyze)
"""
from __future__ import annotations
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

plt.rcParams.update({"font.family": "DejaVu Sans", "figure.dpi": 120})
ROOT = Path(__file__).resolve().parent.parent
FIGS = ROOT / "paper" / "figs"
BLUE, RED, GREEN, GOLD, PURPLE, GREY, INK = "#2e6fb0", "#c0392b", "#2a7f3f", "#c9962a", "#7a4fb0", "#8a8f98", "#222831"

def short(m):
    return m.replace("-20251001", "").replace("claude-", "").replace("gpt-", "").replace("-4-5", "-4.5").replace("-4-6", "-4.6")

def to_pil(fig):
    fig.canvas.draw()
    img = Image.fromarray(np.asarray(fig.canvas.buffer_rgba())).convert("RGB")
    plt.close(fig)
    return img

def save_gif(frames, name, durations):
    frames[0].save(FIGS / name, save_all=True, append_images=frames[1:], duration=durations, loop=0, optimize=True)
    print(name)

s = json.loads((ROOT / "results" / "summary.json").read_text())

# ---- gif1: calibration blink ----
def calib_frame(actual):
    fig, ax = plt.subplots(figsize=(5.6, 5.6))
    ax.plot([0, 1], [0, 1], "--", color=GREY, lw=1.6)
    if actual:
        b = s["reliability"]["_pooled_forecast"]
        xs = [x["mean_pred"] for x in b]; ys = [x["obs_freq"] for x in b]
        ax.plot(xs, ys, "-o", color=INK, lw=2.8, ms=7)
        ax.set_title("what LLMs actually do\n(stated probability barely tracks reality)", fontsize=12, weight="bold", color=RED)
    else:
        xs = np.linspace(0.05, 0.95, 8); ax.plot(xs, xs, "o", color=GREEN, ms=8)
        ax.set_title("what calibration should look like\n(70% calls happen 70% of the time)", fontsize=12, weight="bold", color=GREEN)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_aspect("equal")
    ax.set_xlabel("stated probability"); ax.set_ylabel("actual frequency")
    for sp in ("top", "right"): ax.spines[sp].set_visible(False)
    ax.grid(alpha=0.2); fig.tight_layout()
    return to_pil(fig)
save_gif([calib_frame(False), calib_frame(True)], "gif1_calibration.gif", [1300, 1300])

# ---- gif2: election bar race (reveal) ----
order = []
for m in s["meta"]["models"]:
    for cond in ("KNOWLEDGE", "POLLS"):
        e = s["election"].get(f"{m}|{cond}")
        if e: order.append((f"{short(m)}\n{cond.lower()}", e["brier"], (BLUE if cond=="KNOWLEDGE" else GREEN)))
order.append(("IOV model\n(stats)", s["baselines"]["iov_model_brier"], PURPLE))
order.append(("always\n50%", 0.25, GREY))
labels = [o[0] for o in order]; vals = [o[1] for o in order]; cols = [o[2] for o in order]
iov = s["baselines"]["iov_model_brier"]
def ease(t): return 1 - (1 - t) ** 3
frames = []
N = 14
for k in range(N + 1):
    t = ease(k / N)
    fig, ax = plt.subplots(figsize=(8.6, 4.6))
    x = np.arange(len(vals))
    ax.bar(x, [v * t for v in vals], color=cols, edgecolor="white")
    ax.axhline(0.25, color=GREY, ls="--", lw=1, alpha=0.6)
    ax.axhline(iov, color=PURPLE, ls=":", lw=1.4, alpha=0.8)
    if k == N:
        for xi, v in zip(x, vals): ax.text(xi, v + 0.005, f"{v:.3f}", ha="center", fontsize=8)
    ax.set_xticks(x); ax.set_xticklabels(labels, fontsize=7.5)
    ax.set_ylim(0, 0.37); ax.set_ylabel("Brier (lower=better)")
    ax.set_title("2026 election: LLMs vs a simple statistical model", fontsize=12.5, weight="bold")
    for sp in ("top", "right"): ax.spines[sp].set_visible(False)
    ax.grid(axis="y", alpha=0.2); fig.tight_layout()
    frames.append(to_pil(fig))
save_gif(frames, "gif2_election_race.gif", [90]*N + [2200])

# ---- gif3: retrieval vs forecast blink ----
def regime_frame(mode):
    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    if mode == "retrieval":
        items = [("sonnet-4.6", s["general"]["claude-sonnet-4-6|retrieval"]["brier"], GREEN),
                 ("haiku-4.5", s["general"]["claude-haiku-4-5-20251001|retrieval"]["brier"], GREEN)]
        ttl = "REMEMBERING the settled past (retrieval)\nnear-perfect"
    else:
        items = [("gpt-4o-mini", s["general"]["gpt-4o-mini|forecast"]["brier"], RED),
                 ("gpt-4o", s["general"]["gpt-4o|forecast"]["brier"], RED)]
        ttl = "FORECASTING the unseen future\nworse than a coin"
    x = np.arange(len(items))
    ax.bar(x, [i[1] for i in items], 0.5, color=[i[2] for i in items], edgecolor="white")
    ax.axhline(0.25, color=GREY, ls="--", lw=1); ax.text(len(items)-0.5, 0.258, "chance", fontsize=8, color=GREY)
    for xi, i in zip(x, items): ax.text(xi, i[1]+0.006, f"{i[1]:.2f}", ha="center", fontsize=11, weight="bold")
    ax.set_xticks(x); ax.set_xticklabels([i[0] for i in items], fontsize=10)
    ax.set_ylim(0, 0.36); ax.set_ylabel("Brier score")
    ax.set_title(ttl, fontsize=12, weight="bold", color=(GREEN if mode=="retrieval" else RED))
    for sp in ("top", "right"): ax.spines[sp].set_visible(False)
    ax.grid(axis="y", alpha=0.2); fig.tight_layout()
    return to_pil(fig)
save_gif([regime_frame("retrieval"), regime_frame("forecast")], "gif3_retrieval.gif", [1500, 1500])
print("DONE")
