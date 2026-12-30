# DyUI issues found

[Overview](README.md) · [Results](RESULTS.md) · [Models](MODELS.md) · [Method](METHOD.md) · [All 100 prompts](PROMPTS.md) · [DyUI issues found](DYUI-ISSUES.md) · [Data](data/)

The test turned up problems in DyUI itself. None were fixed for the test, so every score includes their effect.

## Reading replies

The first five still happen in DyUI 1.5.0, checked by running each example. The sixth was seen in 1.4.0, and the chart code has not changed since.

### 1. Components split over several lines

A `children`, `items` or similar list written with one entry per line is cut at the line breaks and rejected, although the JSON is valid.

````text
```dyui
{"ui":"card","children":[
{"ui":"stat","label":"A","value":1},
{"ui":"stat","label":"B","value":2}
]}
```
````

### 2. Closing fence on the same line as the JSON

If the closing backticks come straight after the last brace, the component is rejected.

````text
```dyui
{"ui":"stat","label":"A","value":1}```
````

### 3. Empty `trend` removes every stat

One `"trend": ""` makes DyUI drop all items in the row without an error.

````text
```dyui
{"ui":"stats","items":[{"label":"A","value":1,"trend":""}]}
```
````

### 4. A table of objects crashes the parser

If both `columns` and `rows` hold objects, the parser raises `TypeError` and the user sees "something went wrong while replying". It happened once in 6,000 replies.

````text
```dyui
{"ui":"table","columns":[{"label":"A"}],"rows":[{"a":1}]}
```
````

### 5. Accordion text is dropped

An accordion item with `text` or `content` instead of `children` opens to nothing, without an error.

````text
```dyui
{"ui":"accordion","items":[{"title":"A","text":"hello"}]}
```
````

### 6. Scatter charts ignore `labels`

If the x values are given as `labels`, they are ignored and the points are drawn at 0, 1, 2 and so on, without an error.

````text
```dyui
{"ui":"chart","kind":"scatter","labels":["2","5"],"series":[{"data":[1,3]}]}
```
````

## On screen

Seen in DyUI 1.4.0's chat app and not checked again in 1.5.0:

- The first letter of a stat's label is clipped when the stat is inside a card.
- A chart with unnamed series shows the name "Series 1".

## How much accuracy they cost

An estimate of each model's score if DyUI accepted these replies. The saved replies were rewritten into the form DyUI reads and scored again. The browser check was not repeated.

- **Line breaks and fences** fixes issues 1 and 2.
- **More forgiving reading** also accepts empty optional values (issue 3), `{"text": "..."}` as a paragraph, and `{"chart": {...}}` as a chart. The last two are the model's mistakes, not bugs.

| Model | As released | Line breaks and fences | More forgiving reading |
|---|---|---|---|
| Nemotron 3.5 Bolt E4B | 72% | 78% | 78% |
| Gemma 4 E4B | 62% | 71% | 71% |
| Nanbeige 4.3 3B | 56% | 64% | 64% |
| Ministral 3 3B | 52% | 57% | 57% |
| Qwen 3.5 4B | 48% | 52% | 52% |
| Llama 3.1 8B | 47% | 53% | 53% |
| Qwen 3.8 4B Distill (community) | 45% | 46% | 46% |
| Granite 4.2 3B | 29% | 30% | 30% |
| MiniCPM5 2B | 28% | 30% | 31% |
| Aion 1.0 2.3B | 18% | 18% | 18% |
| LFM3 1.7B, no repeat penalty | 7% | 7% | 15% |
| LFM3 1.7B, default settings | 2% | 2% | 3% |

## Worth trying in DyUI's instructions

- **Show JSON, not function notation.** The instructions list components as `chart(kind: ...)`. Qwen 3.8 4B Distill copied that style instead of JSON in 78 of its 500 replies, and Granite 4.2 3B in 52. A JSON example might fix this. It has not been tested.
- **Say more clearly when not to draw.** Most models drew UI for questions a sentence would answer. A stronger line about plain text might help. This has not been tested either.
