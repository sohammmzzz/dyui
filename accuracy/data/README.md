# Data

The numbers behind the tables. Models are named by their short key; `summary.json` gives the full names.

| File | One row per | Values |
|---|---|---|
| `summary.json` | model | headline scores with 95% ranges, exact model version |
| `components.csv` | component | share of replies right, 0 to 1 |
| `prompts.csv` | prompt | tries right, 0 to 5 |
| `replies.csv` | reply (6,000) | right or not, first problem found, seconds, tokens |
| `failures.csv` | kind of problem | number of replies |
| `prompts.json` | prompt | the prompt and the facts it checks |
