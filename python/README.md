<!-- Generated from ../README.md by scripts/sync_pypi_readme.py — edit the root README instead. -->
<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/sohammmzzz/dyui/main/brand/readme-hero-dark.svg">
  <img alt="DyUI — Chatbots that answer in interfaces." src="https://raw.githubusercontent.com/sohammmzzz/dyui/main/brand/readme-hero-light.svg" width="100%">
</picture>

<br/>

[![PyPI](https://img.shields.io/pypi/v/dyui?style=flat-square&color=5B4FE0&label=pypi)](https://pypi.org/project/dyui/)
[![Python](https://img.shields.io/pypi/pyversions/dyui?style=flat-square&color=5B4FE0)](https://pypi.org/project/dyui/)
[![CI](https://img.shields.io/github/actions/workflow/status/sohammmzzz/dyui/ci.yml?style=flat-square&label=ci&color=14A394)](https://github.com/sohammmzzz/dyui/actions/workflows/ci.yml)
[![Docs](https://img.shields.io/badge/docs-dyui-14A394?style=flat-square)](https://sohammmzzz.github.io/dyui/)
[![License: MIT](https://img.shields.io/badge/license-MIT-8E8C94?style=flat-square)](https://github.com/sohammmzzz/dyui/blob/main/LICENSE)

**[Documentation](https://sohammmzzz.github.io/dyui/)** · **[Quickstart](https://github.com/sohammmzzz/dyui#quickstart)** · **[Components](https://github.com/sohammmzzz/dyui#36-components-ready-to-render)** · **[Examples](https://github.com/sohammmzzz/dyui/tree/main/examples)** · **[Changelog](https://sohammmzzz.github.io/dyui/changelog/)**

</div>

---

**DyUI is the Python framework for professional chatbots that answer in interfaces.**
Write one Python file, run `dyui run app.py`, and get a calm, beautifully animated chat app —
frontend and backend — where **your LLM replies with tables, charts, cards, forms and buttons**,
not just text.

```python
import dyui

app = dyui.App(title="Travel Bot", starters=["Plan a weekend in Lisbon"])

@app.on_message
async def reply(msg: dyui.Message, chat: dyui.Chat):
    async for part in dyui.llm.stream("nvidia/moonshotai/kimi-k2.6", chat.history,
                                      system="You are a calm, expert travel agent.",
                                      components=app.catalog):   # ← the LLM can now render UI
        yield part
```

```bash
pip install dyui
echo "NVIDIA_API_KEY=nvapi-..." > .env   # free key at build.nvidia.com; dyui run loads .env
dyui run app.py          # → http://127.0.0.1:8000
```

Model SDKs are optional extras: [Installation](https://sohammmzzz.github.io/dyui/get-started/installation/) lists the one for each provider. Other providers, Windows shells and deployment secrets: [API keys & environment](https://sohammmzzz.github.io/dyui/get-started/api-keys/).

No API key yet? `pip install dyui && dyui demo` opens a guided tour that needs none.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/sohammmzzz/dyui/main/brand/screenshots/chat-dark.png">
  <img alt="A DyUI chatbot answering with stats, a chart, a table and a callout" src="https://raw.githubusercontent.com/sohammmzzz/dyui/main/brand/screenshots/chat-light.png" width="100%">
</picture>
<p align="center"><sub>The real app, from <code>dyui demo</code> — every card was streamed by the (simulated) LLM.</sub></p>

## Why DyUI

<table>
<tr>
<td width="33%" valign="top">

**The LLM renders UI.**
DyUI teaches your model a component catalog through an auto-generated system prompt, parses
its output *while it streams*, validates it, and renders it — inline, between sentences.

</td>
<td width="33%" valign="top">

**Professional out of the box.**
Conversation history, streaming with stop, regenerate and edit, file uploads, feedback,
light and dark themes, mobile layout, password gate — calm motion at every interaction.

</td>
<td width="33%" valign="top">

**Any model. Any framework.**
NVIDIA NIM, OpenAI, Anthropic, Ollama, Groq, OpenRouter, Gemini, Mistral, DeepSeek, xAI, LangGraph —
or your own SDK. DyUI parses raw text, so anything that streams works.

</td>
</tr>
<tr>
<td valign="top">

**Your own components, in pure Python.**
Define a pydantic model with a `render()`; the LLM learns it automatically. The system prompt
grows with your app.

</td>
<td valign="top">

**Interfaces that talk back.**
Buttons, forms, choices and approvals route to Python handlers — or straight back to the LLM.
`await chat.ask(...)` pauses an agent for human approval.

</td>
<td valign="top">

**Safe by design.**
The model only ever sends data. No model HTML, sanitized links, verified actions, sandboxed
developer templates.

</td>
</tr>
</table>

## Quickstart

```bash
pip install dyui
dyui new my-bot --template openai     # or: basic · anthropic · langgraph
cd my-bot && pip install -r requirements.txt && dyui run
```

`dyui run` serves the app and reloads it whenever you save. `app` is a standard ASGI app, so
`uvicorn app:app` works in production too.

## How the LLM writes UI

DyUI adds a short, generated section to your system prompt that lists the components your bot
may use. The model writes ordinary Markdown, and puts components in fenced `dyui` blocks — one
JSON object per line:

````text
Here are two options for this weekend.
```dyui
{"ui":"flight","airline":"TAP","depart":"Fri 18:05","price":189}
{"ui":"quick_replies","options":["Check hotels too","Book the cheaper one"]}
```
Want me to hold a seat?
````

The server parses that stream incrementally. A component appears as a soft skeleton the moment
its type is known, fills in as its props arrive, and blooms into place when the line completes.
Invalid output degrades to a quiet "couldn't display" chip — the prose is never lost.

```mermaid
flowchart LR
    H["Your handler<br/>(any LLM · any SDK)"] -- "text stream" --> P["DyUI fence parser<br/>+ validation"]
    H -- "ui.Table(...) · chat.step(...)" --> S
    P --> S["SSE stream"]
    S --> W["DyUI web app<br/>(36 animated components)"]
    W -- "clicks · forms · approvals" --> A["@app.on_action<br/>or back to the LLM"]
    A --> H
```

## Your component library — the prompt grows with your app

```python
from dyui import ui

@app.component
class Flight(dyui.Component):
    """A bookable flight option. Use when listing specific flights."""
    airline: str
    depart: str
    price: float

    def render(self):
        return ui.Card(self.airline, ui.Stat("Price", f"${self.price:.0f}"),
                       actions=[ui.Button("Book", action="book_flight", data=self.model_dump())])

@app.on_action("book_flight", model=True)   # the model writes these cards, so treat data as input
async def book(action: dyui.Action, chat: dyui.Chat):
    confirm = await chat.ask(ui.Confirm("Book this flight?", text=action.data["airline"]))
    if confirm.values.get("confirmed"):
        yield ui.Callout("Booked — your confirmation is on its way.", level="success")
```

Register a component and the next turn's system prompt includes it. Change a field or the
docstring and the prompt changes with it. Choose what each bot — or each turn — may use:

```python
dyui.App(components=["table", "chart", "stat", "buttons"])   # a subset of built-ins
app.catalog.only("flight", "confirm", "quick_replies")        # per turn, e.g. at checkout
```

`dyui catalog app.py` prints the exact prompt DyUI will send, with a token estimate.

## Numbers that come from your data

A model that types a chart's values can get them wrong, and the chart still looks right. Give DyUI
the rows: the model picks the chart, and Python does the maths and fills in the numbers.

```python
app = dyui.App(title="Sales", numbers="python")      # "model" lets the model type them

@app.on_message
async def reply(msg: dyui.Message, chat: dyui.Chat):
    chat.data.add("sales", rows, units={"revenue": "$"})
    async for part in dyui.llm.stream("ollama/llama3.2", chat.history, components=app.catalog):
        yield part
```

```json
{"ui":"chart","kind":"bar","data":"sales","x":"month","y":"revenue","op":"sum"}
```

A wrong column, a made-up filter or a typed number draws nothing instead of a wrong chart. The model
can still pick the wrong column, and its sentences are its own.
[Numbers from your data →](https://sohammmzzz.github.io/dyui/concepts/data/)

## Already have an app?

Mount the agent in your server and show its answers in your own page, with your sign-in, fonts
and colors. A small JSON [protocol](https://sohammmzzz.github.io/dyui/reference/ui-protocol/), in
the spirit of A2UI, connects the two; the page needs one script and no framework.

```python
server.mount("/agent", app.endpoint(user=current_user))   # your FastAPI server, your auth
```

```html
<div id="answers"></div>
<script type="module">
  import { connect } from "/agent/dyui.js";
  connect("/agent", { target: document.querySelector("#answers") }).send("What's overdue?");
</script>
```

[Add to an existing app →](https://sohammmzzz.github.io/dyui/integrations/existing-app/)

## 36 components, ready to render

| group | components |
|---|---|
| **Content** | `markdown` · `callout` · `code` · `quote` · `sources` · `badges` · `divider` |
| **Data** | `table` · `stat` · `stats` · `keyvalue` · `chart` (bar · line · area · pie · donut · scatter) · `progress` · `timeline` · `json` |
| **Media** | `image` · `gallery` · `video` · `audio` · `file` · `link_preview` |
| **Interactive** | `buttons` · `quick_replies` · `choice` · `form` · `confirm` · `rating` |
| **Layout** | `card` · `grid` · `tabs` · `accordion` · `carousel` · `list` |
| **Agent** | `step` · `reasoning` · `plan` |

Every component blooms in, streams gracefully while the model is still writing it, works in
light and dark, respects reduced-motion, and is keyboard accessible.
[Browse them all with live demos →](https://sohammmzzz.github.io/dyui/components/)

## Works with

| | |
|---|---|
| **Built-in streaming** | `nvidia/…` · `openai/…` · `anthropic/…` · `ollama/…` · `groq/…` · `openrouter/…` · `gemini/…` · `mistral/…` · `deepseek/…` · `together/…` · `xai/…` |
| **Agent frameworks** | LangGraph (`dyui.integrations.langgraph`) — emit components from any node |
| **Anything else** | Yield raw text from any SDK and add `app.catalog.prompt()` to your system prompt |

## Steps, reasoning and human-in-the-loop

```python
@app.on_message
async def reply(msg, chat):
    async with chat.step("Searching flights", type="search") as step:
        step.output = await search_flights(msg.text)          # live status + duration
    yield ui.Table(columns=["Airline", "Depart", "Price"], rows=to_rows(step.output))
```

Reasoning models stream their thinking into a collapsible block automatically.

## CLI

| command | |
|---|---|
| `dyui run [app.py]` | Serve your app with hot reload (`--host`, `--port`, `--open`) |
| `dyui new <dir>` | Scaffold a project (`basic`, `nvidia`, `openai`, `anthropic`, `langgraph`) |
| `dyui demo` | A guided tour — no API key needed |
| `dyui catalog [app.py]` | Print the generated UI prompt and its token cost |
| `dyui mcp install [agent]` | Give your coding agent the DyUI MCP server: version-exact docs, component schemas, examples and validators (`pip install "dyui[mcp]"`; Claude Code, Cursor, VS Code, Gemini, Qwen, Codex, …) |
| `dyui agent` | Register the MCP server and open your coding agent on a task (`dyui claude`, `gemini`, `codex`, `qwen`, `antigravity`, `kimi`, `opencode`, `cursor`) |

## Deploy

```bash
uvicorn app:app --host 0.0.0.0 --port 8000
```

DyUI stores conversations in SQLite (`./.dyui/dyui.db`) by default. Pass `persist=False` for
memory-only, or plug in your own `Store`. See [Deploy](https://sohammmzzz.github.io/dyui/deploy/production/)
for Docker, reverse proxies and hosting guides.

## Roadmap

- Auto-repair loop for invalid components, and streamed tool-call arguments in `ui_mode="tools"`
- `dyui-react` — the same components for your own React / Next.js app (npm)
- Conversation branching, voice, and a side panel for long artifacts
- Auth providers (OAuth) and multi-user workspaces

## Repository

| path | |
|---|---|
| [`python/`](https://github.com/sohammmzzz/dyui/tree/main/python) | the `dyui` package (framework, server, CLI) |
| [`web/`](https://github.com/sohammmzzz/dyui/tree/main/web) | the chat app and component library (React, bundled into the wheel) |
| [`docs/`](https://github.com/sohammmzzz/dyui/tree/main/docs) | the documentation site (Astro Starlight) |
| [`examples/`](https://github.com/sohammmzzz/dyui/tree/main/examples) | runnable example bots |
| [`SPEC.md`](https://github.com/sohammmzzz/dyui/blob/main/SPEC.md) | the engineering spec: protocol, component catalog, brand |
| [`SECURITY.md`](https://github.com/sohammmzzz/dyui/blob/main/SECURITY.md) | security policy, threat model, and how to report a vulnerability |

Contributions are welcome — start with [`SPEC.md`](https://github.com/sohammmzzz/dyui/blob/main/SPEC.md), then
`cd web && npm install && npm run build:py` and `pip install -e "python[all,dev]"`.

## Security

DyUI treats model output as untrusted: components are validated against their schemas, URLs are
sanitised, raw HTML from the model is never rendered, and the app ships with a strict CSP and
CSRF protection. See [`SECURITY.md`](https://github.com/sohammmzzz/dyui/blob/main/SECURITY.md) — please report vulnerabilities privately via
[GitHub security advisories](https://github.com/sohammmzzz/dyui/security/advisories/new).

## License

[MIT](https://github.com/sohammmzzz/dyui/blob/main/LICENSE) © DyUI contributors
