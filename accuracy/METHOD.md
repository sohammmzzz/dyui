# Method

[Overview](README.md) · [Results](RESULTS.md) · [Models](MODELS.md) · [Method](METHOD.md) · [All 100 prompts](PROMPTS.md) · [DyUI issues found](DYUI-ISSUES.md) · [Data](data/)

## The test in short

1. DyUI adds its usual instructions, about 1,300 tokens, that describe its components.
2. The model gets one prompt, such as "Make a bar chart of our bakery's loaves sold per day", and writes one reply. It gets no second chance and no error feedback.
3. DyUI's own parser reads the reply.
4. A script compares the result with the facts in the prompt.
5. The reply is drawn in Chromium through DyUI's chat app and checked on screen.

Every prompt was tried five times with every model.

## The prompts

| Group | Prompts | What it covers |
|---|---|---|
| Charts | 24 | 4 each for bar, line, area, pie, donut and scatter |
| Several components in one reply | 11 | Two or more components, some inside others |
| Complex components | 30 | 3 each for form, card, tabs, accordion, grid, carousel, table, stats, plan and timeline |
| Other components | 25 | 1 for each of the remaining components |
| Plain text is the right answer | 10 | Simple questions where drawing UI is a mistake |

Together they cover all 36 DyUI components. The prompts are written like real requests and vary in length and difficulty. The businesses, people and figures in the UI prompts are made up. [Every prompt is listed here](PROMPTS.md).

## Settings

| Setting | Value |
|---|---|
| DyUI | 1.4.0 (commit `06d8d98`), components written as `dyui` code blocks |
| Engine | Ollama 0.40.26 |
| Model files | Q4_K_M quantization |
| Temperature | 0.7 |
| Seeds | 1000 to 1004, one per try |
| Context length | 8,192 tokens |
| Longest reply allowed | 2,048 tokens |
| Thinking | off wherever the model has a switch |
| Computer | 4-core Intel Xeon at 2.1 GHz, 15 GB of memory, no graphics card |
| Dates | 25 to 29 December 2026 |

Other sampling settings stayed at each model file's defaults, listed in [Models](MODELS.md). Generating the 6,000 replies took 44 hours of computing.

## How a reply is judged

A reply is right only if all of these hold:

- DyUI accepts every component in it.
- The requested component is there and is the right kind.
- Every fact in the prompt is there: labels, numbers, units, titles, options, required fields and order.
- In the browser, the component is visible, charts are not blank, no error is shown and the requested numbers are on screen.

For plain-text questions, the reply must contain the answer and must not draw UI.

For example, `chart-bar-01` says: "Make a bar chart of our bakery's loaves sold per day: Mon 42, Tue 51, Wed 38." The reply must contain a bar chart with the labels Mon, Tue and Wed and the values 42, 51 and 38.

Extra content is fine as long as nothing requested is missing or wrong. These differences are also accepted:

- Capital letters, accents, and short additions to a name ("Churn Rate" for "Churn")
- Numbers in another form ("$42k" for "$42,000")
- Pie slices, and bars for plain categories, in another order, if each value still matches its label
- Neighbouring single stats instead of one stats row

These are not accepted: missing units, labels with a value glued on ("Jan 1500"), missing series, and months or weeks out of order.

## Ranges

The 95% ranges come from resampling the 100 prompts 4,000 times. Models are compared on the same prompts. Many comparisons were made, so treat a narrow win with care.

## Limits

- **The prompts and checks were written for this test.** Another set would give somewhat different scores. The ranges allow for the choice of prompts, but not for the way they are written.
- **Some checks were loosened after reading replies.** Checks that wrongly failed good replies were corrected, and one that accepted a wrong plain-text answer was tightened. Each change was applied to every model and all 6,000 replies were scored again with the final rules.
- **One quantization.** Q4_K_M is a common choice for running models locally. Full-precision models may do better.
- **One prompt per try, in English, with no chat history.**
- **Simple components have one prompt each.** Their individual rows are only a rough guide.
- **Models were run without thinking.** Turning it on may help accuracy and would slow replies down.
- **The first-pass scores were slightly different.** Early figures from one try per prompt are replaced by the ones here.
