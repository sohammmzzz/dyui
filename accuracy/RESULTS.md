# Results

[Overview](README.md) · [Results](RESULTS.md) · [Models](MODELS.md) · [Method](METHOD.md) · [All 100 prompts](PROMPTS.md) · [DyUI issues found](DYUI-ISSUES.md) · [Data](data/)

All figures come from 100 prompts with 5 tries each, so 500 replies per model. Brackets are 95% ranges. They come from resampling the 100 prompts, because five tries at one prompt are not independent.

## Headline scores

| Model | Prompts right | Replies right (of 500) | Right all 5 times | Charts right | Cards and complex UI right | Shows without errors, first try | Knows when to draw UI |
|---|---|---|---|---|---|---|---|
| Nemotron 3.5 Bolt E4B | 72% (64–80) | 361 | 59% (49–68) | 83% (70–95) | 65% (54–77) | 85% (78–91) | 58% |
| Gemma 4 E4B | 62% (54–70) | 310 | 42% (33–52) | 59% (43–74) | 57% (44–68) | 78% (71–85) | 59% |
| Nanbeige 4.3 3B | 56% (47–64) | 278 | 35% (25–44) | 80% (71–89) | 41% (29–53) | 71% (64–78) | 50% |
| Ministral 3 3B | 52% (45–59) | 258 | 18% (11–26) | 55% (42–68) | 39% (31–48) | 70% (64–76) | 62% |
| Qwen 3.5 4B | 48% (40–55) | 238 | 24% (16–33) | 38% (26–50) | 36% (25–47) | 62% (54–69) | 56% |
| Llama 3.1 8B | 47% (39–56) | 237 | 29% (20–38) | 57% (42–71) | 32% (21–43) | 67% (59–75) | 53% |
| Qwen 3.8 4B Distill (community) | 45% (37–53) | 225 | 25% (17–33) | 43% (30–58) | 29% (19–39) | 50% (42–57) | 95% |
| Granite 4.2 3B | 29% (22–36) | 144 | 10% (4–16) | 29% (18–41) | 15% (7–23) | 30% (23–37) | 78% |
| MiniCPM5 2B | 28% (22–35) | 142 | 3% (0–7) | 31% (18–44) | 16% (9–23) | 46% (39–54) | 53% |
| Aion 1.0 2.3B | 18% (12–24) | 89 | 7% (2–12) | 15% (8–23) | 3% (0–7) | 26% (20–34) | 69% |
| LFM3 1.7B, no repeat penalty | 7% (3–11) | 33 | 3% (0–6) | 0% (0–14) | 4% (1–8) | 8% (4–13) | 41% |
| LFM3 1.7B, default settings | 2% (0–4) | 10 | 0% (0–4) | 0% (0–14) | 2% (0–6) | 1% (0–3) | 28% |

- **Prompts right**: the reply met every requirement and showed correctly in the browser.
- **Right all 5 times**: the share of prompts the model got right on every try. This is the consistency score.
- **Shows without errors, first try**: DyUI accepted the reply and drew it, whether or not the content was right. It covers the 90 prompts that call for UI.
- **Knows when to draw UI**: the average of two rates: drawing UI when asked, and not drawing it for plain questions. A model that always draws scores 50%.

## Is the difference real?

Each model compared with Gemma 4 E4B, prompt by prompt. If the range includes zero, this test cannot tell the two apart.

| Model | Difference from Gemma 4 E4B (points) | 95% range | Verdict |
|---|---|---|---|
| Nemotron 3.5 Bolt E4B | +10.2 | +4.6 to +16.0 | better |
| Nanbeige 4.3 3B | −6.4 | −13.6 to +1.2 | too close to call |
| Ministral 3 3B | −10.4 | −18.2 to −2.2 | worse |
| Qwen 3.5 4B | −14.4 | −22.6 to −5.8 | worse |
| Llama 3.1 8B | −14.6 | −21.6 to −8.0 | worse |
| Qwen 3.8 4B Distill (community) | −17.0 | −27.8 to −6.4 | worse |
| Granite 4.2 3B | −33.2 | −44.0 to −22.0 | worse |
| MiniCPM5 2B | −33.6 | −41.2 to −25.8 | worse |
| Aion 1.0 2.3B | −44.2 | −53.2 to −34.8 | worse |
| LFM3 1.7B, no repeat penalty | −55.4 | −62.8 to −47.6 | worse |
| LFM3 1.7B, default settings | −60.0 | −67.8 to −51.8 | worse |

The same comparison between each model and the next one down:

| Higher | Lower | Difference (points) | 95% range | Verdict |
|---|---|---|---|---|
| Nemotron 3.5 Bolt E4B | Gemma 4 E4B | +10.2 | +4.6 to +16.0 | clear |
| Gemma 4 E4B | Nanbeige 4.3 3B | +6.4 | −1.2 to +13.6 | too close to call |
| Nanbeige 4.3 3B | Ministral 3 3B | +4.0 | −4.0 to +11.8 | too close to call |
| Ministral 3 3B | Qwen 3.5 4B | +4.0 | −2.4 to +10.6 | too close to call |
| Qwen 3.5 4B | Llama 3.1 8B | +0.2 | −6.4 to +6.8 | too close to call |
| Llama 3.1 8B | Qwen 3.8 4B Distill (community) | +2.4 | −7.4 to +12.0 | too close to call |
| Qwen 3.8 4B Distill (community) | Granite 4.2 3B | +16.2 | +8.0 to +24.4 | clear |
| Granite 4.2 3B | MiniCPM5 2B | +0.4 | −7.6 to +8.8 | too close to call |
| MiniCPM5 2B | Aion 1.0 2.3B | +10.6 | +4.0 to +17.2 | clear |
| Aion 1.0 2.3B | LFM3 1.7B, no repeat penalty | +11.2 | +5.0 to +17.6 | clear |
| LFM3 1.7B, no repeat penalty | LFM3 1.7B, default settings | +4.6 | +0.8 to +9.2 | clear |

## Every component, most complex first

Share of replies that were right. Bold rows are group totals. Chart kinds have 4 prompts each and complex components have 3. The other components have only one prompt, so each figure there rests on just 5 replies.

| Component | Prompts | Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **Charts** | 24 | 83% | 59% | 80% | 55% | 38% | 57% | 43% | 29% | 31% | 15% | 0% | 0% |
| bar chart | 4 | 100% | 90% | 85% | 55% | 25% | 60% | 55% | 5% | 50% | 10% | 0% | 0% |
| line chart | 4 | 95% | 90% | 90% | 65% | 40% | 75% | 60% | 35% | 35% | 15% | 0% | 0% |
| area chart | 4 | 100% | 55% | 80% | 55% | 30% | 60% | 35% | 20% | 15% | 5% | 0% | 0% |
| pie chart | 4 | 90% | 40% | 85% | 60% | 70% | 60% | 50% | 30% | 40% | 40% | 0% | 0% |
| donut chart | 4 | 60% | 10% | 65% | 70% | 50% | 30% | 50% | 35% | 40% | 20% | 0% | 0% |
| scatter chart | 4 | 55% | 70% | 75% | 25% | 10% | 55% | 10% | 50% | 5% | 0% | 0% | 0% |
| **Several components in one reply** | 11 | 65% | 53% | 24% | 25% | 16% | 16% | 5% | 7% | 11% | 0% | 0% | 0% |
| **Complex components** | 30 | 65% | 58% | 47% | 44% | 43% | 37% | 37% | 17% | 18% | 4% | 6% | 3% |
| form | 3 | 93% | 87% | 53% | 73% | 47% | 80% | 20% | 7% | 33% | 7% | 27% | 27% |
| card | 3 | 87% | 67% | 40% | 53% | 40% | 20% | 33% | 33% | 13% | 7% | 0% | 0% |
| tabs | 3 | 80% | 40% | 47% | 20% | 0% | 0% | 13% | 40% | 0% | 0% | 0% | 0% |
| accordion | 3 | 73% | 53% | 73% | 13% | 7% | 7% | 13% | 0% | 27% | 0% | 0% | 0% |
| grid | 3 | 0% | 0% | 0% | 40% | 40% | 13% | 13% | 53% | 0% | 0% | 7% | 0% |
| carousel | 3 | 33% | 0% | 7% | 33% | 33% | 13% | 27% | 20% | 0% | 0% | 0% | 0% |
| table | 3 | 87% | 100% | 73% | 60% | 93% | 80% | 67% | 0% | 27% | 0% | 0% | 0% |
| stats | 3 | 47% | 60% | 33% | 60% | 60% | 40% | 60% | 20% | 33% | 0% | 0% | 0% |
| plan | 3 | 100% | 100% | 100% | 53% | 33% | 67% | 100% | 0% | 13% | 20% | 13% | 0% |
| timeline | 3 | 53% | 73% | 47% | 33% | 80% | 53% | 27% | 0% | 33% | 7% | 13% | 0% |
| **Other components** | 25 | 95% | 92% | 78% | 81% | 88% | 79% | 54% | 30% | 51% | 40% | 18% | 0% |
| markdown | 1 | 80% | 80% | 40% | 60% | 60% | 20% | 40% | 0% | 0% | 0% | 0% | 0% |
| callout | 1 | 100% | 100% | 80% | 60% | 100% | 80% | 100% | 80% | 60% | 0% | 100% | 0% |
| code | 1 | 100% | 100% | 20% | 80% | 0% | 0% | 0% | 0% | 0% | 0% | 0% | 0% |
| quote | 1 | 100% | 100% | 100% | 80% | 100% | 100% | 0% | 0% | 80% | 80% | 0% | 0% |
| sources | 1 | 100% | 80% | 100% | 60% | 80% | 20% | 20% | 20% | 60% | 40% | 0% | 0% |
| badges | 1 | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 0% | 100% | 0% | 40% | 0% |
| divider | 1 | 100% | 100% | 100% | 100% | 100% | 80% | 20% | 0% | 60% | 100% | 0% | 0% |
| stat | 1 | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 80% | 100% | 0% | 0% |
| keyvalue | 1 | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 0% | 40% | 0% | 0% | 0% |
| progress | 1 | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 60% | 80% | 100% | 0% | 0% |
| json | 1 | 100% | 100% | 80% | 100% | 60% | 60% | 0% | 60% | 80% | 0% | 0% | 0% |
| image | 1 | 100% | 100% | 100% | 80% | 100% | 100% | 80% | 20% | 20% | 100% | 80% | 0% |
| gallery | 1 | 100% | 100% | 100% | 20% | 100% | 100% | 100% | 0% | 40% | 0% | 0% | 0% |
| video | 1 | 100% | 100% | 100% | 80% | 100% | 100% | 100% | 0% | 40% | 80% | 100% | 0% |
| audio | 1 | 100% | 100% | 80% | 100% | 100% | 100% | 100% | 20% | 20% | 100% | 0% | 0% |
| file | 1 | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 0% | 80% | 20% | 0% | 0% |
| link_preview | 1 | 100% | 100% | 100% | 80% | 100% | 100% | 0% | 80% | 60% | 20% | 0% | 0% |
| buttons | 1 | 100% | 100% | 80% | 100% | 100% | 100% | 60% | 100% | 100% | 0% | 0% | 0% |
| quick_replies | 1 | 100% | 100% | 100% | 80% | 100% | 100% | 0% | 0% | 80% | 80% | 0% | 0% |
| choice | 1 | 0% | 0% | 0% | 60% | 80% | 40% | 0% | 0% | 0% | 0% | 0% | 0% |
| confirm | 1 | 100% | 100% | 20% | 80% | 60% | 20% | 20% | 0% | 20% | 0% | 0% | 0% |
| rating | 1 | 100% | 100% | 0% | 100% | 100% | 100% | 0% | 0% | 0% | 20% | 0% | 0% |
| list | 1 | 100% | 40% | 80% | 100% | 60% | 60% | 20% | 20% | 0% | 0% | 0% | 0% |
| step | 1 | 100% | 100% | 100% | 80% | 100% | 100% | 100% | 100% | 100% | 100% | 40% | 0% |
| reasoning | 1 | 100% | 100% | 80% | 20% | 100% | 100% | 80% | 80% | 80% | 60% | 100% | 0% |
| **Plain text is the right answer** | 10 | 16% | 16% | 0% | 22% | 18% | 10% | 94% | 84% | 16% | 30% | 2% | 12% |

## Consistency

How many of the 100 prompts each model got right on all, some or none of its five tries.

| Model | All 5 | 4 of 5 | 3 of 5 | 2 of 5 | 1 of 5 | None | Same result across tries |
|---|---|---|---|---|---|---|---|
| Nemotron 3.5 Bolt E4B | 59 | 7 | 9 | 4 | 3 | 18 | 83% |
| Gemma 4 E4B | 42 | 12 | 9 | 6 | 13 | 18 | 75% |
| Nanbeige 4.3 3B | 35 | 13 | 6 | 13 | 7 | 26 | 50% |
| Ministral 3 3B | 18 | 17 | 13 | 21 | 19 | 12 | 57% |
| Qwen 3.5 4B | 24 | 10 | 13 | 10 | 19 | 24 | 59% |
| Llama 3.1 8B | 29 | 7 | 8 | 10 | 20 | 26 | 59% |
| Qwen 3.8 4B Distill (community) | 25 | 8 | 10 | 11 | 16 | 30 | 59% |
| Granite 4.2 3B | 10 | 9 | 8 | 10 | 14 | 49 | 65% |
| MiniCPM5 2B | 3 | 12 | 14 | 13 | 11 | 47 | 53% |
| Aion 1.0 2.3B | 7 | 4 | 6 | 4 | 12 | 67 | 66% |
| LFM3 1.7B, no repeat penalty | 3 | 1 | 1 | 3 | 5 | 87 | 83% |
| LFM3 1.7B, default settings | 0 | 1 | 0 | 2 | 2 | 95 | 90% |

"Same result across tries" is how often two tries at the same prompt gave the same components and data, right or wrong.

## How much DyUI helps, and how much it costs

These cover the 90 prompts that call for UI.

| Model | Right and cleanly written | Right after DyUI's repairs | Accepted by DyUI but wrong | Lost to a DyUI parsing bug | Text before and after the UI |
|---|---|---|---|---|---|
| Nemotron 3.5 Bolt E4B | 76% | 78% | 8% | 7% | 79% |
| Gemma 4 E4B | 60% | 67% | 15% | 10% | 72% |
| Nanbeige 4.3 3B | 43% | 62% | 14% | 12% | 100% |
| Ministral 3 3B | 9% | 55% | 18% | 7% | 91% |
| Qwen 3.5 4B | 50% | 51% | 17% | 7% | 70% |
| Llama 3.1 8B | 44% | 52% | 24% | 10% | 75% |
| Qwen 3.8 4B Distill (community) | 38% | 40% | 15% | 2% | 13% |
| Granite 4.2 3B | 6% | 23% | 15% | 2% | 73% |
| MiniCPM5 2B | 22% | 30% | 24% | 5% | 83% |
| Aion 1.0 2.3B | 6% | 16% | 15% | 1% | 0% |
| LFM3 1.7B, no repeat penalty | 6% | 7% | 1% | 1% | 0% |
| LFM3 1.7B, default settings | 0% | 1% | 0% | 0% | 0% |

DyUI quietly repairs small mistakes. The second column includes the first, so the gap between them is what those repairs rescued. DyUI asks models to write text before and after the UI, which the last column measures.

## Why replies failed

The first problem found in each failed reply, as a count out of 500.

| Problem | Nemotron 3.5 Bolt E4B | Gemma 4 E4B | Nanbeige 4.3 3B | Ministral 3 3B | Qwen 3.5 4B | Llama 3.1 8B | Qwen 3.8 4B Distill | Granite 4.2 3B | MiniCPM5 2B | Aion 1.0 2.3B | LFM3 (no penalty) | LFM3 (default) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Broken JSON | 29 | 24 | 46 | 75 | 67 | 34 | 123 | 88 | 64 | 80 | 75 | 12 |
| No reply at all | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 190 | 378 |
| Unknown component or missing props | 2 | 8 | 5 | 8 | 16 | 9 | 28 | 38 | 65 | 205 | 111 | 27 |
| Drew UI when text was right | 42 | 41 | 50 | 37 | 41 | 45 | 1 | 6 | 41 | 29 | 35 | 27 |
| Answered in text only, no UI | 0 | 1 | 3 | 5 | 29 | 20 | 37 | 143 | 54 | 16 | 28 | 24 |
| Valid JSON that DyUI could not read (DyUI bug) | 30 | 47 | 55 | 33 | 32 | 46 | 11 | 11 | 24 | 6 | 6 | 1 |
| A requested detail is wrong or missing | 14 | 13 | 12 | 33 | 24 | 17 | 12 | 13 | 42 | 18 | 4 | 0 |
| Asked-for component is missing | 2 | 11 | 14 | 11 | 19 | 24 | 22 | 31 | 20 | 21 | 1 | 0 |
| Too many or too few entries | 9 | 7 | 15 | 8 | 5 | 23 | 8 | 6 | 22 | 9 | 0 | 0 |
| Wrong or missing unit | 4 | 14 | 5 | 6 | 0 | 21 | 2 | 2 | 8 | 5 | 0 | 0 |
| Wrong numbers or cells | 1 | 2 | 10 | 14 | 10 | 9 | 6 | 6 | 4 | 1 | 0 | 0 |
| Wrong chart labels | 2 | 17 | 3 | 1 | 7 | 1 | 9 | 2 | 5 | 6 | 0 | 0 |
| Wrong plain-text answer | 0 | 1 | 0 | 2 | 0 | 0 | 2 | 2 | 1 | 6 | 14 | 17 |
| Wrong chart type | 4 | 4 | 3 | 1 | 2 | 11 | 2 | 0 | 6 | 5 | 0 | 0 |
| Wrong or missing series | 0 | 0 | 1 | 8 | 9 | 2 | 8 | 5 | 2 | 3 | 0 | 0 |
| Reply hit the length limit | 0 | 0 | 0 | 0 | 0 | 0 | 4 | 2 | 0 | 0 | 3 | 4 |
| Labels and data don't line up | 0 | 0 | 0 | 0 | 1 | 1 | 0 | 1 | 0 | 1 | 0 | 0 |
| **Total failed** | **139** | **190** | **222** | **242** | **262** | **263** | **275** | **356** | **358** | **411** | **467** | **490** |

"Broken JSON" includes replies that wrote `chart(kind: ...)` instead of JSON: 78 from Qwen 3.8 4B Distill, 52 from Granite 4.2 3B, 45 from LFM3 (no penalty). DyUI's instructions describe components in that notation.

## Speed

On a 4-core cloud processor with no graphics card. A graphics card would be much faster.

| Model | Median seconds per reply | Average seconds per reply | Average tokens written | Cut off at the length limit |
|---|---|---|---|---|
| Nemotron 3.5 Bolt E4B | 21.9 | 23.9 | 140 | 0 |
| Gemma 4 E4B | 22.2 | 25.3 | 146 | 0 |
| Nanbeige 4.3 3B | 83.1 | 89.2 | 381 | 0 |
| Ministral 3 3B | 20.4 | 22.1 | 202 | 0 |
| Qwen 3.5 4B | 27.0 | 29.8 | 159 | 0 |
| Llama 3.1 8B | 27.2 | 30.2 | 141 | 0 |
| Qwen 3.8 4B Distill (community) | 20.5 | 27.2 | 198 | 4 |
| Granite 4.2 3B | 19.5 | 24.4 | 206 | 2 |
| MiniCPM5 2B | 9.2 | 9.9 | 126 | 0 |
| Aion 1.0 2.3B | 12.8 | 14.6 | 136 | 0 |
| LFM3 1.7B, no repeat penalty | 9.5 | 11.2 | 148 | 3 |
| LFM3 1.7B, default settings | 9.2 | 10.8 | 139 | 4 |

No reply was lost to an engine error.

Every prompt was answered correctly at least once by some model.
