---
title: UI protocol
description: The JSON messages that carry a DyUI agent's answers into any app, and how they compare with A2UI.
sidebar:
  order: 2
---

The DyUI protocol connects an **agent** (anything that produces an answer) to an **app** (anything that shows it). The agent says what to show, as JSON; the app draws it with components it already trusts. Nothing in a message is code or markup.

To use it, you don't need this page: [Add to an existing app](../../integrations/existing-app/) does it with `app.endpoint()` and `dyui.js`. Read on to write an agent in another language, use another connection, or build your own renderer.

This is version **1.0**. DyUI's own chat page doesn't use it; that page has a [richer API](../protocol/).

## An answer, message by message

The user asked a billing app about late invoices:

```json
{"type":"message","protocol":"1.0","text":"What's overdue?","context":{"page":"invoices"}}
```

The agent answers with a stream:

```json
{"type":"thread","protocol":"1.0","thread":"t_81"}
{"type":"open","protocol":"1.0","surface":"m_1"}
{"type":"text","surface":"m_1","delta":"Three invoices are **overdue**."}
{"type":"ui","surface":"m_1","node":{"id":"total","ui":"stat","props":{"label":"Overdue","value":"$4,280"}}}
{"type":"ui","surface":"m_1","node":{"id":"go","ui":"buttons","props":{"items":[{"label":"Remind them","action":"remind"}]}}}
{"type":"done","surface":"m_1","status":"done"}
```

They click the button:

```json
{"type":"action","protocol":"1.0","thread":"t_81","surface":"m_1","id":"go","action":"remind","label":"Remind them"}
```

and the agent marks it as answered, then carries on in a new surface:

```json
{"type":"ui","surface":"m_1","node":{"id":"go","ui":"buttons","props":{"items":[{"label":"Remind them","action":"remind"}]},"resolved":{"label":"Remind them","values":{}}}}
{"type":"open","protocol":"1.0","surface":"m_2"}
{"type":"text","surface":"m_2","delta":"Reminders sent."}
{"type":"done","surface":"m_2","status":"done"}
```

## Three ideas

- A **surface** is one answer: text and components, in order.
- A **node** is one component: a name from the catalog, an `id`, and `props`. Send a node with the same `id` again to replace it.
- A **thread** is a conversation. The agent names it; the app sends the name back.

## Agent → app

| `type` | Fields | Meaning |
|---|---|---|
| `thread` | `protocol`, `thread`, `title?` | Names the conversation |
| `open` | `protocol`, `surface`, `role?` | Starts a surface. `role` is `assistant` (default) or, when a conversation is resumed, `user`. Opening an existing surface empties it. |
| `text` | `surface`, `delta` | Appends Markdown |
| `ui` | `surface`, `node` | Adds a component, or replaces the one with the same `id`, also when it's nested |
| `patch` | `surface`, `id`, `props` | Changes some props of a component; `null` clears one |
| `remove` | `surface`, `id` | Takes a component off |
| `done` | `surface`, `status` | The answer is complete: `done`, `cancelled` or `error`. `ui`, `patch` and `remove` may still follow. |
| `delete` | `surface` | Takes the surface off the screen |
| `error` | `code`, `message`, `surface?` | Something went wrong. `message` is shown to the user. |

### Nodes

| Field | |
|---|---|
| `id` | Unique in its surface |
| `ui` | The component: `table`, `chart`, `form`… All of them, with their props, are under [Components](../../components/). |
| `props` | The component's data. Containers such as `tabs` hold nodes in here. |
| `children` | Nested nodes, for `card`, `grid`, `carousel`… |
| `status` | `streaming` while the props are incomplete; the app shows a preview. Then `done` or `error`. |
| `error` | Why it couldn't be shown |
| `origin` | `"model"` when a model wrote it. The app is stricter with those: see [Security](#security). |
| `resolved` | `{label, values}` once the user has answered it |
| `native`, `actions` | A custom component the app draws itself, and the actions it may send: `[{id, action, data}]` |

## App → agent

Every message has `protocol`.

| `type` | Fields | Meaning |
|---|---|---|
| `message` | `text`, `thread?`, `context?`, `renderer?` | The user said something. Without `thread`, a new conversation starts. `context` is whatever the app knows: the page, the selected record. |
| `action` | `surface`, `id`, `action`, `label?`, `data?`, `values?`, `thread?`, `renderer?` | The user used a component. `values` holds what they filled in or picked. |
| `resume` | `thread`, `renderer?` | Send this conversation again from the start |

`renderer` says what the app can draw: `{"components": [...]}` lists the built-ins (leave it out for all of them), and `{"native": [...]}` the custom components it draws itself. An agent should offer its model only those.

## Transport

Any connection that keeps messages whole and in order will do. The default, which `connect()` and `app.endpoint()` use, is HTTP with Server-Sent Events:

| Request | Answer |
|---|---|
| `POST <endpoint>/` with one app → agent message as `application/json` | `text/event-stream`, one message per event: `data: {...}` and an empty line. Lines that start with `:` are heartbeats. |
| `GET <endpoint>/` | The agent's manifest: `{protocol, title, description, catalog: {id, components}}`, with a JSON Schema per component |
| `GET <endpoint>/dyui.js` | The renderer |

An `action` is its own request, so it works while an answer is still streaming; that's how `chat.ask()` waits for an approval.

Problems found before the stream starts are ordinary HTTP errors, `{"error": "...", "code": "..."}`:

| Status | `code` | |
|---|---|---|
| `400` | `invalid_request`, `unsupported_version`, `unknown_action` | A malformed message, another major version, or an action the component doesn't offer |
| `401` | `unauthorized` | `user=` returned `None` |
| `403` | `forbidden` | A page on an origin that isn't listed |
| `404` | `not_found` | An unknown conversation, or someone else's |
| `409` | `already_answered` | The component was answered before |
| `413` | `invalid_request` | The text or the body is too long |

## Schema and versions

[`schema.json`](../../protocol/1.0/schema.json) describes every message (JSON Schema 2020-12): validate against `#/$defs/AgentMessage` or `#/$defs/AppMessage`. In Python, it's `dyui.protocol.message_schema()`.

Minor versions only add things. So **ignore** message types and fields you don't know, and refuse another major version. The built-in components have their own name, `dyui/1`, in the manifest.

## Security

If you write an **agent**:

- Check each action against what you sent: the surface, the component, the action, and that it wasn't answered yet. Use your own copy of its `data`, not the one in the request.
- Treat `context`, `values` and `text` as user input.
- Mark what a model wrote with `origin: "model"`.

If you write a **renderer**:

- Draw only components you know, and set text as text. Allow `http(s):` and `mailto:` links only.
- For `origin: "model"`, don't load media from other hosts by yourself, and don't let its actions do things in the page unless they expect it.

`dyui.protocol` and `dyui.js` do all of these.

## Compared with A2UI

[A2UI](https://a2ui.org/) is an open protocol, started at Google, with the same goal: an agent describes an interface as JSON and each app draws it with its own components. DyUI's protocol borrows its main ideas. This compares with [A2UI 1.0](https://a2ui.org/specification/v1.0-a2ui/).

**The same:** surfaces that are built up by a stream of messages; a catalog of components the app trusts, and data instead of code; the app says what it can draw; any transport; the model writes a format of its own, which the server checks and turns into the wire messages.

**Different:**

| | A2UI 1.0 | DyUI 1.0 |
|---|---|---|
| Components | Small parts (`Text`, `Row`, `Button`) from the Basic catalog, charts from a separate one, or your own catalog | 36 finished ones: tables, charts, forms, approvals, steps. Your own in Python. |
| Structure | A flat list of components that point at each other by id | Whole components, nested |
| Data | A separate data model per surface; components bind to paths in it | Props hold the data; `patch` changes them. A model's [reference to your data](../../concepts/data/) is resolved on the server, so the app always receives values |
| Logic in the app | Bindings, checks and functions run in the renderer | None. The renderer draws; the agent decides. |
| Text of the answer | Carried by the transport or a `Text` component | Part of the protocol, in order with the components |
| Renderers | React, Lit, Angular, Flutter, SwiftUI, Jetpack Compose | One JavaScript file, for any web page |
| Bindings | AG-UI, A2A, MCP | HTTP with SSE |

Choose **A2UI** for native mobile apps, for agents from several vendors in one app, or when the agent should compose new layouts out of your own small parts. Choose **DyUI** when you want finished components in a web app with little code, and the model to pick from them rather than design them.

They aren't compatible: an A2UI renderer can't draw these messages, or the other way round.
