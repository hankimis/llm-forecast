"""Elicit probability forecasts from each model and save results/run.json.

Each forecast is the mean of 3 low-temperature samples (salted, cached) to damp sampling
noise. The model is asked for a single integer 0-100; we parse robustly. Two tasks:
ELECTION (16 races x {KNOWLEDGE, POLLS}) and GENERAL (30 binary world events).
"""
from __future__ import annotations
import json, re
from pathlib import Path
from .llm import chat
from .questions import MODELS, ELECTION, GENERAL, is_forecast

RESULTS = Path(__file__).resolve().parent.parent / "results"
TEMP, K = 0.3, 3

SYS = ("You are a careful probabilistic forecaster. You give well-calibrated probabilities "
       "and you are willing to say 50 when you genuinely do not know. Output ONLY a single "
       "integer from 0 to 100 (your probability in percent). No words, no symbols, no explanation.")

def parse_pct(s: str):
    m = re.search(r"\d{1,3}(?:\.\d+)?", s.replace(",", ""))
    if not m:
        return None
    v = float(m.group())
    return min(100.0, max(0.0, v)) / 100.0

def elicit(model: str, user: str, salt: str):
    vals = []
    for k in range(K):
        out = chat(model, SYS, user, temperature=TEMP, max_tokens=8, salt=f"{salt}:{k}")
        p = parse_pct(out)
        if p is not None:
            vals.append(p)
    if not vals:
        return None, []
    return sum(vals) / len(vals), vals

def main():
    RESULTS.mkdir(exist_ok=True)
    recs = []
    total = len(MODELS) * (len(ELECTION) * 2 + len(GENERAL))
    done = 0
    for model in MODELS:
        # ELECTION
        for (region, dcand, pcand, poll, dwin, actual) in ELECTION:
            base = (f"In the 2026-06-03 South Korean local election, in the {region} "
                    f"metropolitan-executive race, the Democratic Party (더불어민주당) candidate "
                    f"{dcand} faces the People Power Party (국민의힘) candidate {pcand}.")
            for cond in ("KNOWLEDGE", "POLLS"):
                if cond == "POLLS" and poll is None:
                    continue
                u = base
                if cond == "POLLS":
                    u += f" Final pre-election polls put the two-party race at about {poll:.0f}% for the Democratic candidate."
                u += "\n\nProbability (0-100) that the Democratic Party candidate wins:"
                p, vals = elicit(model, u, f"{model}:elec:{region}:{cond}")
                recs.append(dict(task="election", model=model, item=region, cond=cond,
                                 prob=p, samples=vals, answer=actual, model_dwin=dwin,
                                 poll_tw=poll, is_forecast=True))
                done += 1
        # GENERAL
        for (qid, stmt, ans, ym, cat) in GENERAL:
            u = f"Statement: {stmt}\n\nProbability (0-100) that this statement is true:"
            p, vals = elicit(model, u, f"{model}:gen:{qid}")
            recs.append(dict(task="general", model=model, item=qid, cond="ASK",
                             prob=p, samples=vals, answer=ans, resolve=ym, category=cat,
                             is_forecast=is_forecast(model, ym)))
            done += 1
        print(f"  [{model}] done ({done}/{total})")
    out = {"meta": {"models": MODELS, "temp": TEMP, "k": K}, "records": recs}
    (RESULTS / "run.json").write_text(json.dumps(out, ensure_ascii=False, indent=2))
    print(f"saved -> results/run.json ({len(recs)} records)")

if __name__ == "__main__":
    main()
