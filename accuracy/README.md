# How accurately do small models build DyUI interfaces?

[Overview](README.md) · [Results](RESULTS.md) · [Models](MODELS.md) · [Method](METHOD.md) · [All 100 prompts](PROMPTS.md) · [DyUI issues found](DYUI-ISSUES.md) · [Data](data/)

**Nemotron 3.5 Bolt E4B is the most accurate small model tested, with 72% of prompts right. Gemma 4 E4B is second at 62%.** The lead is 10 points, with a 95% range of 5 to 16.

This branch documents a test of small open models, 1.7B to 8B parameters, that run on an ordinary computer. Each one was asked for 100 different interfaces, five times each. That is 6,000 replies from 11 models, one of them in two setups. A script compared every reply with what the prompt asked for and checked it in a real browser.

| Model | Prompts right | Right all 5 times | Charts right | Cards and complex UI right | Shows without errors, first try | Median seconds per reply |
|---|---|---|---|---|---|---|
| **Nemotron 3.5 Bolt E4B** | 72% | 59% | 83% | 65% | 85% | 22 |
| Gemma 4 E4B | 62% | 42% | 59% | 57% | 78% | 22 |
| **Nanbeige 4.3 3B** | 56% | 35% | 80% | 41% | 71% | 83 |
| Ministral 3 3B | 52% | 18% | 55% | 39% | 70% | 20 |
| Qwen 3.5 4B | 48% | 24% | 38% | 36% | 62% | 27 |
| Llama 3.1 8B | 47% | 29% | 57% | 32% | 67% | 27 |
| **Qwen 3.8 4B Distill (community)** | 45% | 25% | 43% | 29% | 50% | 20 |
| **Granite 4.2 3B** | 29% | 10% | 29% | 15% | 30% | 20 |
| **MiniCPM5 2B** | 28% | 3% | 31% | 16% | 46% | 9 |
| **Aion 1.0 2.3B** | 18% | 7% | 15% | 3% | 26% | 13 |
| LFM3 1.7B, no repeat penalty | 7% | 3% | 0% | 4% | 8% | 10 |
| LFM3 1.7B, default settings | 2% | 0% | 0% | 2% | 1% | 9 |

Models in bold are the newest generation, tested in the second round. "Right" is strict: every fact in the prompt has to be in the right component, with the right numbers, and visible on screen.

## What the results say

- **An 8B model can be consistent, but it depends on the model.** Nemotron 3.5 Bolt E4B got 59 of 100 prompts right on all five tries. Llama 3.1 8B, which is about the same size, got 29.
- **Newer is not automatically better.** Of the six newest models, only Nemotron 3.5 Bolt E4B beat Gemma 4 E4B.
- **The smallest models are not ready.** None of the models under 3B parameters got more than 28% right.
- **Charts are a strength of the best models.** Nemotron 3.5 Bolt E4B got 83% of chart prompts right and Nanbeige 4.3 3B got 80%.
- **Knowing when not to draw is the weak spot.** On ten questions where plain text was the right answer, only Qwen 3.8 4B Distill and Granite 4.2 3B usually answered in plain text. Every other model got 30% or less. DyUI's own instructions may encourage this. That has not been tested.
- **Some of the loss is DyUI's, not the model's.** Up to 12% of a model's UI replies were valid JSON that DyUI could not read. See [DyUI issues found](DYUI-ISSUES.md).

## Which version was tested

The replies were generated and checked in the browser with **DyUI 1.4.0**, using its Python chat app. DyUI 1.5.0 sends models exactly the same instructions. Re-scoring all 6,000 saved replies with 1.5.0's Python code gave the same verdict every time, though the browser check was not repeated. The UI protocol and `dyui.js`, new in 1.5.0, were **not** part of this test.

## What is here

| File | What it holds |
|---|---|
| [RESULTS.md](RESULTS.md) | Every accuracy table: headline scores with ranges, all components, consistency, failure reasons, speed |
| [MODELS.md](MODELS.md) | Each model's exact version, settings, strengths and failures |
| [METHOD.md](METHOD.md) | How the test works, how a reply is judged, and its limits |
| [PROMPTS.md](PROMPTS.md) | All 100 prompts, what each one checks, and how often each model got it right |
| [DYUI-ISSUES.md](DYUI-ISSUES.md) | Problems in DyUI that the test turned up |
| [data/](data/) | The same numbers as CSV and JSON |

The raw model replies and the test code are not on this branch.
