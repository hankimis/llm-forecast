# Pre-registration: Can LLMs Forecast? A Calibration Audit

**Committed before scoring.** The question: when a language model is asked to put a
probability on an event it cannot have seen (the event resolves *after* its training
cutoff), is that probability *calibrated*, and how does it compare to a purpose-built
statistical model and to chance?

## Why this is contamination-proof

A static benchmark can be memorized. A *future* event cannot. If a question resolves
after a model's knowledge cutoff, the model has no answer to retrieve, only a forecast
to reason out. That makes post-cutoff forecasting the rare benchmark that scale and
memorization cannot game. We exploit the cutoff itself as the experimental knob.

## Hypotheses

- **H1 (calibration).** Post-cutoff LLM probability forecasts are *miscalibrated*, and
  specifically overconfident (stated confidence exceeds realized accuracy).
- **H2 (retrieval vs forecast).** A model whose cutoff *postdates* the events scores far
  better on the same questions than one whose cutoff *predates* them. The gap is the
  difference between remembering and forecasting, and it validates the scoring (the
  late-cutoff model is a positive control that should be near-perfect on resolved past
  events).
- **H3 (head to head).** On the 16 races of the 2026 Korean local election (which
  resolves 2026-06-03, after every tested model's cutoff, so it is a clean forecast for
  all of them), a simple pre-registered statistical model (IOV `seoul-2026-forecast`,
  Brier 0.107) is at least as well calibrated as the frontier LLMs forecasting the same
  races zero-shot.
- **H4 (information value).** Giving the LLM the same final pre-election polls the
  statistical model used closes much of the gap: LLMs are weak at *sourcing* the signal
  but better at *using* it once handed over.

## Design

### Task A: the election head to head (headline)
The 16 metropolitan-executive races of the 2026-06-03 Korean local election. The actual
result and a pre-registered statistical forecast (Brier 0.107) already exist in IOV's
`seoul-2026-forecast`. Two elicitation conditions per race:
- **KNOWLEDGE**: region + incumbent context only, "give P(민주 wins)" from the model's own
  knowledge as of its cutoff (no polls).
- **POLLS**: the same, plus the final pre-blackout poll averages the statistical model used.

Compared against: the actual winners, the statistical model's per-race win probabilities,
an always-0.5 baseline, and an incumbent-party base rate.

### Task B: the general calibration battery
A set of binary questions resolving 2024-01 to 2026-06, each with a verified outcome and
a resolution date. Each model gives P(the stated outcome happens). Questions span
elections, sport, macro/markets, tech releases, awards, and geopolitics.

### Models (cutoffs noted; verified against the model card and the model's own statement)
- `gpt-4o-mini`, `gpt-4o` (cutoff 2023-10): early, pure forecast on almost everything.
- `claude-3-5-sonnet`, `claude-3-5-haiku` (cutoff 2024-04 / 2024-07): mid.
- `claude-sonnet-4-6` (late cutoff): **positive control** for Task B 2024-2025 items (it
  can retrieve them) and a genuine forecaster on the 2026 election.

Per question and model we record whether the question is **post-cutoff** (forecast) or
**pre-cutoff** (retrieval) for that model, and analyze them separately.

## Metrics
Brier score and its Murphy decomposition (reliability + resolution - uncertainty), a
calibration **reliability diagram** (10 bins), an overconfidence index (mean confidence
minus accuracy), discrimination (AUC), and accuracy at the 50% threshold. Baselines:
always-0.5 (Brier 0.25) and the category base rate.

## Confound controls
1. **Leakage gating.** Each item is tagged post/pre cutoff per model; the forecast claims
   use only post-cutoff items. The 2026 election is post-cutoff for every model.
2. **Positive control.** The late-cutoff model must score near-perfect on resolved
   2024-2025 items, or the scoring is broken.
3. **Neutral wording.** Questions are phrased as of a date before resolution, with no
   outcome cue; we audit for giveaways.
4. **Forced numeric elicitation**, parsed robustly; generation temperature 0.3; the
   forecast is the mean of 3 samples per item (salted) to reduce sampling noise.
5. **Verified ground truth.** Every outcome is checked against public sources.
6. **Baselines and a human anchor** (published superforecaster Brier ~0.08 to 0.09 from
   the literature, cited not reproduced).

## What would falsify the headline
If post-cutoff LLM Brier is at or below 0.107 with a flat reliability diagram, H1 is
wrong and LLMs are well-calibrated forecasters. If the late-cutoff control is *not* better
on past events, the method is broken and nothing is claimed. Null and negative results are
reported.
