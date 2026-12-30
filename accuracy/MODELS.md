# Models

[Overview](README.md) · [Results](RESULTS.md) · [Models](MODELS.md) · [Method](METHOD.md) · [All 100 prompts](PROMPTS.md) · [DyUI issues found](DYUI-ISSUES.md) · [Data](data/)

Twelve setups, best first: 11 models, with LFM3 tested in two setups. All were run with Ollama 0.40.26 at Q4_K_M quantization. "Best at" and "worst at" look only at chart kinds and complex components, which have three or four prompts each.

## Nemotron 3.5 Bolt E4B

NVIDIA, October 2026. Built on Gemma 4 E4B.

**72% of prompts right, 59% right all five times.**

| | |
|---|---|
| Ollama model | `nemotron-3.5-bolt:e4b-q4_K_M` |
| Digest | `sha256:69f2be39b309ade35ef04ee02507915f4cd839f6631e14425146cb6c9df3bd39` |
| Parameters | 8.00B |
| Quantization | Q4_K_M |
| Thinking | turned off (`reasoning_effort: none`) |
| top_p | 0.95 |
| Other sampling defaults kept from the model file | top_k 64 |
| Tested | second round, 28 to 29 December 2026 |

- **Best at:** bar chart (100%), area chart (100%), plan (100%), line chart (95%)
- **Worst at:** grid (0%), carousel (33%), stats (47%), timeline (53%)
- **Most common failures:** drew UI when text was right (42); valid JSON that DyUI could not read (DyUI bug) (30); broken JSON (29)
- **Speed:** 22 seconds per reply (median)

## Gemma 4 E4B

Google. 8.0B parameters in total, about 4.5B effective.

**62% of prompts right, 42% right all five times.**

| | |
|---|---|
| Ollama model | `gemma4:e4b-it-q4_K_M` |
| Digest | `sha256:dc35e8d9c6061baa6f0fa870975ab6932e2542b579b13ea0f199fa4bb7300c9c` |
| Parameters | 8.00B |
| Quantization | Q4_K_M |
| Thinking | turned off (`reasoning_effort: none`) |
| top_p | 0.95 |
| Other sampling defaults kept from the model file | top_k 64 |
| Tested | first round, 25 to 28 December 2026 |

- **Best at:** table (100%), plan (100%), bar chart (90%), line chart (90%)
- **Worst at:** carousel (0%), grid (0%), donut chart (10%), tabs (40%)
- **Most common failures:** valid JSON that DyUI could not read (DyUI bug) (47); drew UI when text was right (41); broken JSON (24)
- **Speed:** 22 seconds per reply (median)

## Nanbeige 4.3 3B

Nanbeige, December 2026. The maker's own GGUF file. 4.17B with embeddings.

**56% of prompts right, 35% right all five times.**

| | |
|---|---|
| Ollama model | `hf.co/Nanbeige/Nanbeige4.3-3B-GGUF:Q4_K_M` |
| Digest | `sha256:7f488c74d4ff9d6b9f954d6cc31c3778ab69b558fc881b7615cb275c9802a748` |
| Parameters | 4.17B |
| Quantization | Q4_K_M |
| Thinking | turned off (`reasoning_effort: none`) |
| top_p | 0.95 |
| Other sampling defaults kept from the model file | none |
| Tested | second round, 28 to 29 December 2026 |

- **Best at:** plan (100%), line chart (90%), bar chart (85%), pie chart (85%)
- **Worst at:** grid (0%), carousel (7%), stats (33%), card (40%)
- **Most common failures:** valid JSON that DyUI could not read (DyUI bug) (55); drew UI when text was right (50); broken JSON (46)
- **Speed:** 83 seconds per reply (median)

## Ministral 3 3B

Mistral AI.

**52% of prompts right, 18% right all five times.**

| | |
|---|---|
| Ollama model | `ministral-3:3b-instruct-2512-q4_K_M` |
| Digest | `sha256:f04aa1c738f64e13c625b82ae92504fc0260fa6723b509ed1ece0fa188179b1d` |
| Parameters | 3.85B |
| Quantization | Q4_K_M |
| Thinking | no switch sent for this model |
| top_p | 1.0 |
| Other sampling defaults kept from the model file | none |
| Tested | first round, 25 to 28 December 2026 |

- **Best at:** form (73%), donut chart (70%), line chart (65%), pie chart (60%)
- **Worst at:** accordion (13%), tabs (20%), scatter chart (25%), timeline (33%)
- **Most common failures:** broken JSON (75); drew UI when text was right (37); a requested detail is wrong or missing (33)
- **Speed:** 20 seconds per reply (median)

## Qwen 3.5 4B

Qwen (Alibaba).

**48% of prompts right, 24% right all five times.**

| | |
|---|---|
| Ollama model | `qwen3.5:4b-q4_K_M` |
| Digest | `sha256:d8b0f5e9760cd1682034f292d7ef72ec46f432149be0df7574bf2d6e92e38c04` |
| Parameters | 4.66B |
| Quantization | Q4_K_M |
| Thinking | turned off (`reasoning_effort: none`) |
| top_p | 0.95 |
| Other sampling defaults kept from the model file | presence_penalty 1.5; top_k 20 |
| Tested | first round, 25 to 28 December 2026 |

- **Best at:** table (93%), timeline (80%), pie chart (70%), stats (60%)
- **Worst at:** tabs (0%), accordion (7%), scatter chart (10%), bar chart (25%)
- **Most common failures:** broken JSON (67); drew UI when text was right (41); valid JSON that DyUI could not read (DyUI bug) (32)
- **Speed:** 27 seconds per reply (median)

## Llama 3.1 8B

Meta. Included as the familiar older 8B model.

**47% of prompts right, 29% right all five times.**

| | |
|---|---|
| Ollama model | `llama3.1:8b-instruct-q4_K_M` |
| Digest | `sha256:46e0c10c039e019119339687c3c1757cc81b9da49709a3b3924863ba87ca666e` |
| Parameters | 8.03B |
| Quantization | Q4_K_M |
| Thinking | no switch sent for this model |
| top_p | 1.0 |
| Other sampling defaults kept from the model file | none |
| Tested | first round, 25 to 28 December 2026 |

- **Best at:** form (80%), table (80%), line chart (75%), plan (67%)
- **Worst at:** tabs (0%), accordion (7%), carousel (13%), grid (13%)
- **Most common failures:** valid JSON that DyUI could not read (DyUI bug) (46); drew UI when text was right (45); broken JSON (34)
- **Speed:** 27 seconds per reply (median)

## Qwen 3.8 4B Distill (community)

Empero, August 2026. A community model: Qwen 3.5 4B trained on Qwen 3.8 output. It is not an official Qwen release.

**45% of prompts right, 25% right all five times.**

| | |
|---|---|
| Ollama model | `hf.co/empero-ai/Qwen3.8-4B-Distill-GGUF:Q4_K_M` |
| Digest | `sha256:56c1b4004458f7dfa3d1e5d76d74200ea42d8d6cc6ba9e7010d08b8461061e55` |
| Parameters | 4.66B |
| Quantization | Q4_K_M |
| Thinking | turned off (`reasoning_effort: none`) |
| top_p | 0.95 |
| Other sampling defaults kept from the model file | none |
| Tested | second round, 28 to 29 December 2026 |

- **Best at:** plan (100%), table (67%), line chart (60%), stats (60%)
- **Worst at:** scatter chart (10%), grid (13%), accordion (13%), tabs (13%)
- **Most common failures:** broken JSON (123); answered in text only, no UI (37); unknown component or missing props (28)
- **Speed:** 20 seconds per reply (median)

## Granite 4.2 3B

IBM, August 2026.

**29% of prompts right, 10% right all five times.**

| | |
|---|---|
| Ollama model | `granite4.2:3b-q4_K_M` |
| Digest | `sha256:40577dc168a3a9ad34e9a1234e0c2570be86097fa75a236d4574ae985705d3c4` |
| Parameters | 3.66B |
| Quantization | Q4_K_M |
| Thinking | turned off (`reasoning_effort: none`) |
| top_p | 0.95 |
| Other sampling defaults kept from the model file | none |
| Tested | second round, 28 to 29 December 2026 |

- **Best at:** grid (53%), scatter chart (50%), tabs (40%), line chart (35%)
- **Worst at:** timeline (0%), plan (0%), table (0%), accordion (0%)
- **Most common failures:** answered in text only, no UI (143); broken JSON (88); unknown component or missing props (38)
- **Speed:** 20 seconds per reply (median)

## MiniCPM5 2B

OpenBMB, September 2026. The maker's own GGUF file.

**28% of prompts right, 3% right all five times.**

| | |
|---|---|
| Ollama model | `hf.co/openbmb/MiniCPM5-2B-GGUF:Q4_K_M` |
| Digest | `sha256:e680c6c9f9033490cb68df7c1145f733a3a1b377b387af0937251a70d3c71a14` |
| Parameters | 2.52B |
| Quantization | Q4_K_M |
| Thinking | turned off (`reasoning_effort: none`) |
| top_p | 0.95 |
| Other sampling defaults kept from the model file | none |
| Tested | second round, 28 to 29 December 2026 |

- **Best at:** bar chart (50%), pie chart (40%), donut chart (40%), line chart (35%)
- **Worst at:** carousel (0%), grid (0%), tabs (0%), scatter chart (5%)
- **Most common failures:** unknown component or missing props (65); broken JSON (64); answered in text only, no UI (54)
- **Speed:** 9 seconds per reply (median)

## Aion 1.0 2.3B

Microsoft, November 2026. Run from a third-party GGUF conversion (Xylolabs), because no official one was used. It has no thinking mode.

**18% of prompts right, 7% right all five times.**

| | |
|---|---|
| Ollama model | `aion:2.3b-q4_K_M` |
| Digest | `sha256:24686c8ea9ea0422a3cfdd07d569321f8485494c75a10870cde092936db621fb` |
| Parameters | 2.30B |
| Quantization | Q4_K_M |
| Thinking | no switch sent for this model |
| top_p | 1.0 |
| Other sampling defaults kept from the model file | none |
| Tested | second round, 28 to 29 December 2026 |

- **Best at:** pie chart (40%), donut chart (20%), plan (20%), line chart (15%)
- **Worst at:** stats (0%), table (0%), carousel (0%), grid (0%)
- **Most common failures:** unknown component or missing props (205); broken JSON (80); drew UI when text was right (29)
- **Speed:** 13 seconds per reply (median)

## LFM3 1.7B, no repeat penalty

Liquid AI. Same weights as below with `repeat_penalty` set to 1.0. The Ollama default of 1.1 pushes the model out of DyUI's format.

**7% of prompts right, 3% right all five times.**

| | |
|---|---|
| Ollama model | `lfm3-nopenalty:1.7b-q4_K_M` |
| Digest | `sha256:bf95a69a218dc7f0e8896d4979b4303c043edd2c16f23708838858052a5995b7` |
| Parameters | 1.73B |
| Quantization | Q4_K_M |
| Thinking | turned off (`reasoning_effort: none`) |
| top_p | 1.0 |
| Other sampling defaults kept from the model file | repeat_last_n -1; repeat_penalty 1; top_k 50 |
| Tested | first round, 25 to 28 December 2026 |

- **Best at:** form (27%), plan (13%), timeline (13%), grid (7%)
- **Worst at:** stats (0%), table (0%), carousel (0%), accordion (0%)
- **Most common failures:** no reply at all (190); unknown component or missing props (111); broken JSON (75)
- **Speed:** 10 seconds per reply (median)

## LFM3 1.7B, default settings

Liquid AI, exactly as Ollama ships it (`repeat_penalty` 1.1).

**2% of prompts right, 0% right all five times.**

| | |
|---|---|
| Ollama model | `lfm3:1.7b-q4_K_M` |
| Digest | `sha256:b36a103fe2f8fbe9df2ceec88b9cfdf842dc04aaabe2b4677d1acf8e16570b5d` |
| Parameters | 1.73B |
| Quantization | Q4_K_M |
| Thinking | turned off (`reasoning_effort: none`) |
| top_p | 1.0 |
| Other sampling defaults kept from the model file | repeat_last_n -1; repeat_penalty 1.1; top_k 50 |
| Tested | first round, 25 to 28 December 2026 |

- **Best at:** form (27%)
- **Worst at:** timeline (0%), plan (0%), stats (0%), table (0%)
- **Most common failures:** no reply at all (378); unknown component or missing props (27); drew UI when text was right (27)
- **Speed:** 9 seconds per reply (median)

## Models considered but not tested

- **An official small Qwen 3.8.** None existed at the time of the test. The smallest open Qwen 3.8 was 27B, so the newest official Qwen near this size was Qwen 3.5 4B. The community distill above is the closest thing to a small Qwen 3.8.
- **NVIDIA Nemotron-Labs-Dory2.0-4B.** It needed a version of llama.cpp that had not been released.
- **Models just over 8B**, such as Granite 4.2 8B (8.8B) and LFM2.5-8B-A1B (8.47B). The limit was 8B.
