<h1 align="center">Fluency Is Not Foresight</h1>

<p align="center"><em>Frontier LLMs sound like forecasters. On events they cannot have seen, they are barely better than a coin, and a simple statistical model beats all of them.</em></p>

<p align="center">
  <img alt="status" src="https://img.shields.io/badge/status-pilot-c0392b">
  <img alt="models" src="https://img.shields.io/badge/models-GPT--4o%20·%20Claude%204.x-2e6fb0">
  <img alt="items" src="https://img.shields.io/badge/forecasts-64%20questions%20×%204%20models-8957e5">
  <img alt="license" src="https://img.shields.io/badge/license-MIT-2a7f3f">
  <img alt="reproducible" src="https://img.shields.io/badge/reproducible-seeded%20%2B%20cached-c9962a">
</p>

<p align="center"><strong>IOV Labs (아이오브연구소)</strong> · a contamination-proof audit of LLM probabilistic forecasting</p>

---

<p align="center"><img alt="money shot" src="paper/figs/fig2_election.png" width="92%"></p>
<p align="center"><sub>The same 16 races of the 2026 Korean local election, forecast by four LLMs and by a simple poll+fundamentals model. Lower Brier is better; the purple line is the statistical model, the dashed line is always saying 50%. Giving the LLM the polls (green) helps; the stats model still wins.</sub></p>

<table>
<tr>
<td width="33%"><img alt="calibration blink" src="paper/figs/gif1_calibration.gif"><br><sub>What calibration <i>should</i> look like vs what LLMs actually do.</sub></td>
<td width="33%"><img alt="election race" src="paper/figs/gif2_election_race.gif"><br><sub>The election head-to-head: the stats model (purple) wins.</sub></td>
<td width="33%"><img alt="retrieval vs forecast" src="paper/figs/gif3_retrieval.gif"><br><sub>The same models remembering the past vs forecasting the future.</sub></td>
</tr>
</table>

## The question

A language model will happily put a number on the future. Is that number worth anything? We test it the only way that cannot be gamed: on events that resolve **after the model's training cutoff**, so there is no answer to retrieve, only a forecast to reason out. A static benchmark can be memorized; tomorrow cannot.

## What we found

1. **Post-cutoff forecasts are barely better than a coin, and overconfident.** Pooling 100 genuine (post-cutoff) probability forecasts over a balanced 48-question battery, the LLMs score a **Brier of 0.296, worse than the 0.25 you get by always saying 50%**, with 54% accuracy and a positive overconfidence index (+0.14). Published human superforecasters sit near 0.08 to 0.09.
2. **Remembering is not forecasting.** The identical questions are *retrieval* for a model whose cutoff postdates the event and a *forecast* for one whose cutoff predates it. Claude Sonnet 4.6 *remembers* the 2024 events at a near-perfect **Brier 0.026**; on the items it must actually forecast it collapses to chance. The gap between memory and foresight is an order of magnitude, and it is why only post-cutoff items measure forecasting at all.
3. **A simple statistical model beats every LLM on a real election.** On the 2026 Korean local election (which resolves after every model's cutoff, so it is a clean forecast for all of them), IOV's pre-registered poll+fundamentals model scores **Brier 0.100**; the best LLM (Sonnet 4.6, from its own knowledge) scores 0.156, and the rest trail from 0.23 to 0.35. The weakest model, Haiku 4.5, scored **worse than chance and got the map backwards**.
4. **LLMs are weak at *sourcing* signal, better at *using* it.** Hand the model the same final polls the statistical model used and the weak forecasters jump (Haiku 0.348 to 0.174, GPT-4o 0.227 to 0.168). They cannot find the signal in memory, but they can use it when it is placed in front of them.

> **Takeaway.** Forecasting fluency is not forecasting skill. An LLM's confident probability about an unseen event is mostly a stylistic artifact, not information. For a calibrated number, a small purpose-built model still wins, and the gap is the difference between *measuring the present* and *narrating a plausible future*.

## Figures

<table>
<tr>
<td width="50%"><img alt="reliability" src="paper/figs/fig1_reliability.png"><br><sub><b>Fig 1.</b> Reliability diagram, post-cutoff items. The curve wanders off the diagonal: the model's stated probabilities barely track reality.</sub></td>
<td width="50%"><img alt="retrieval vs forecast" src="paper/figs/fig3_retrieval.png"><br><sub><b>Fig 2.</b> The natural experiment. 2023-cutoff models forecast (and barely beat chance); 2025 models remember.</sub></td>
</tr>
<tr>
<td width="50%"><img alt="election head to head" src="paper/figs/fig2_election.png"><br><sub><b>Fig 3.</b> LLMs vs a statistical model on a real election. The stats model wins.</sub></td>
<td width="50%"><img alt="overconfidence" src="paper/figs/fig4_overconfidence.png"><br><sub><b>Fig 4.</b> Overconfidence index: stated confidence minus accuracy. Positive means sure-but-wrong.</sub></td>
</tr>
</table>

## The scoreboard

**Election (16 races, every forecast genuine; lower Brier better):**

| forecaster | Brier | winner acc |
|---|---:|---:|
| **IOV statistical model** | **0.100** | 0.88 |
| Claude Sonnet 4.6 (knowledge) | 0.156 | 0.89 |
| Claude Sonnet 4.6 (given polls) | 0.156 | 0.77 |
| GPT-4o (given polls) | 0.168 | 0.77 |
| Claude Haiku 4.5 (given polls) | 0.174 | 0.77 |
| GPT-4o-mini (given polls) | 0.192 | 0.77 |
| GPT-4o (knowledge) | 0.227 | 0.88 |
| GPT-4o-mini (knowledge) | 0.238 | 0.69 |
| Claude Haiku 4.5 (knowledge) | 0.348 | 0.25 |
| always 50% | 0.250 | n/a |

**General battery (48 verified world events):**

| model | regime | n | Brier | acc |
|---|---|---:|---:|---:|
| Claude Sonnet 4.6 | retrieval (remembers) | 46 | **0.026** | 0.96 |
| Claude Haiku 4.5 | retrieval | 46 | 0.216 | 0.72 |
| GPT-4o-mini | forecast (cannot know) | 48 | 0.286 | 0.52 |
| GPT-4o | forecast | 48 | 0.299 | 0.56 |
| **pooled forecast** | **forecast** | **100** | **0.296** | **0.54** |

## Method

Four models (GPT-4o-mini, GPT-4o at a 2023-10 cutoff; Claude Haiku 4.5, Sonnet 4.6 at a 2025 cutoff). Two tasks: the **16 Korean election races** (with each race's final poll and the statistical model's win probability), and a **balanced 48-question battery** of world events (2024-2026, 26 yes / 22 no) with verified outcomes. Each forecast is the mean of three low-temperature samples, parsed to a probability. We score Brier, accuracy, an overconfidence index, and a 10-bin reliability diagram, and we tag every item as *forecast* or *retrieval* per model from its cutoff. Confound controls and pre-registered hypotheses are in [DESIGN.md](DESIGN.md). The late-cutoff model's near-perfect retrieval score is the **positive control** that proves the scoring works.

## Reproduce it

```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
export OPENAI_API_KEY=sk-...  ANTHROPIC_API_KEY=sk-ant-...

python -m src.run        # elicit forecasts (cached)
python -m src.analyze    # Brier, calibration, head-to-head -> results/summary.json
python -m src.viz        # static figures
python -m src.gifs       # animated GIFs
```

Generations are content-cached, so a re-run reproduces the same numbers.

## Honest limits

- **Pilot scale**: 48 battery questions, 16 races, 4 models, two families. The post-cutoff forecast sample is dominated by the two GPT models (the Claude models postdate most of the battery, which is the point).
- **The battery skews to salient events**; a harder or more obscure set could move the numbers either way.
- The election is a single event; one election cannot validate a probability, only a track record can. We report it as one clean, leakage-free case, not proof.
- Verbalized probabilities at low temperature; we do not use log-probs. Two model families. Null and negative results are kept.

## Paper

A full technical + philosophical paper is in [`paper/`](paper/) (Typst), with a dedicated section on the single-event problem, memory versus inference, and why contamination-proof forecasting is the one benchmark scale cannot fake.

## Citation

```bibtex
@misc{kim2026foresight,
  title  = {Fluency Is Not Foresight: A Calibration Audit of LLM Forecasting},
  author = {Kim, Han},
  year   = {2026},
  note   = {IOV Labs. https://github.com/hankimis/llm-forecast}
}
```

MIT (see [LICENSE](LICENSE)). Companion to IOV's [seoul-2026-forecast](https://github.com/hankimis/seoul-2026-forecast).
