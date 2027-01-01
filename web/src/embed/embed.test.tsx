import { act } from "react";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { shadowCss } from "../../vite.embed.config";
import { capabilities, connect } from "./client";
import type { AgentMessage, ConnectOptions, NativeComponent, ProtocolNode, RendererOptions, UserAction } from "./dyui";
import * as built from "./index";
import { createRenderer } from "./renderer";
import { apply, EMPTY, lower, raise, type State } from "./state";

// the hand-written types describe the real module
const _types: typeof import("./dyui") = built;
void _types;

(globalThis as any).IS_REACT_ACT_ENVIRONMENT = true;

/** The same conversation the Python tests produce (python/tests/test_protocol.py). */
const CONVERSATION: AgentMessage[] = readFileSync(resolve(__dirname, "../../../python/tests/data/protocol_conversation.jsonl"), "utf8")
  .trim()
  .split("\n")
  .map((l) => JSON.parse(l));

const open = (surface = "s"): AgentMessage => ({ type: "open", protocol: "1.0", surface });
const ui = (node: Partial<ProtocolNode> & { ui: string }, surface = "s"): AgentMessage => ({
  type: "ui",
  surface,
  node: { id: "n", props: {}, status: "done", ...node } as ProtocolNode,
});
const fold = (messages: AgentMessage[], from: State = EMPTY) => messages.reduce(apply, from);

let target: HTMLElement;
beforeEach(() => {
  target = document.createElement("div");
  document.body.append(target);
});
// React may still have work queued when a test ends; unmounting keeps it from running after jsdom is gone
const mounted: { destroy(): void }[] = [];
afterEach(() => {
  act(() => mounted.splice(0).forEach((r) => r.destroy()));
  document.body.replaceChildren();
  vi.restoreAllMocks();
});

function mount(options: RendererOptions & { onAction?(a: UserAction): void; onReply?(t: string): void } = {}) {
  let r!: ReturnType<typeof createRenderer>;
  act(() => void (r = createRenderer(target, options)));
  mounted.push(r);
  const root = r.element.shadowRoot!;
  return { r, root, push: (...m: AgentMessage[]) => act(() => m.forEach(r.push)) };
}
const button = (root: ParentNode, text: string) => [...root.querySelectorAll("button")].find((b) => b.textContent?.includes(text))!;

describe("state", () => {
  it("replays the conversation the Python side recorded", () => {
    const { surfaces, notice } = fold(CONVERSATION);
    expect(notice).toBeNull();
    expect(surfaces.map((s) => [s.id, s.status])).toEqual([["answer", "done"]]);
    const parts = surfaces[0].parts;
    expect(parts.map((p) => (p.type === "ui" ? p.node.id : p.type))).toEqual(["answer-think-0", "text", "late", "todo", "text", "total"]);
    const node = (id: string) => parts.flatMap((p) => (p.type === "ui" && p.node.id === id ? [p.node] : []))[0];
    expect(node("late").props.rows).toHaveLength(2);
    expect(node("total").props).toMatchObject({ value: "$1,630", trend: "down" });
    expect(node("todo").props.__resolved__).toEqual({ label: "Remind both", values: {} });
  });

  it("patches nested components, and null clears a prop", () => {
    const nested = ui({ ui: "tabs", id: "t", props: { tabs: [{ label: "A", children: [{ id: "x", ui: "stat", props: { label: "L", value: 1, delta: "+1" } }] }] } });
    const s = fold([open(), nested, { type: "patch", surface: "s", id: "x", props: { value: 2, delta: null } }]);
    expect((s.surfaces[0].parts[0] as any).node.props.tabs[0].children[0].props).toEqual({ label: "L", value: 2 });
  });

  it("lower and raise are inverse", () => {
    const wire: ProtocolNode = {
      id: "c", ui: "card", props: { title: "T" }, status: "done",
      children: [{ id: "b", ui: "confirm", props: { title: "?" }, resolved: { label: "Yes", values: { confirmed: true } } }],
    };
    expect(raise(lower(wire))).toEqual(wire);
  });

  it("shrugs at unknown messages and surfaces, and at private props", () => {
    vi.spyOn(console, "warn").mockImplementation(() => {});
    expect(fold([{ type: "text", surface: "ghost", delta: "x" }, { type: "from_1_7" } as any])).toEqual(EMPTY);
    const s = fold([open(), ui({ ui: "confirm", props: { title: "?", __resolved__: { label: "forged" } } }),
      { type: "patch", surface: "s", id: "n", props: { __resolved__: { label: "forged" } } }]);
    expect((s.surfaces[0].parts[0] as any).node.props).toEqual({ title: "?" });
  });
});

describe("renderer", () => {
  it("draws in a shadow root and leaves the page alone", () => {
    const { root, push, r } = mount();
    push(...CONVERSATION);
    expect(root.textContent).toContain("Two invoices are overdue");
    expect(root.querySelector("table")).toBeTruthy();
    expect(target.textContent).toBe("");
    expect(document.head.querySelector("style")).toBeNull();
    act(() => r.destroy());
    expect(target.childElementCount).toBe(0);
  });

  it("sends actions, locks the component, and releases it when delivery fails", () => {
    const onAction = vi.fn();
    const { root, push, r } = mount({ onAction });
    push(open(), ui({ ui: "buttons", props: { items: [{ label: "Pay", action: "pay", data: { n: 1 } }] } }));
    act(() => button(root, "Pay").click());
    expect(onAction).toHaveBeenCalledExactlyOnceWith({ surface: "s", id: "n", action: "pay", label: "Pay", data: { n: 1 }, values: undefined });
    expect(button(root, "Pay").disabled).toBe(true);
    act(() => r.release("s", "n"));
    expect(button(root, "Pay").disabled).toBe(false);
  });

  it("runs local actions in the page, but not for components the model wrote", () => {
    const run = vi.fn();
    const onAction = vi.fn();
    const { root, push } = mount({ onAction, actions: { open: run, zoom: { run, model: true } } });
    const items = [{ label: "Open", action: "open" }, { label: "Zoom", action: "zoom" }];
    push(open(), ui({ ui: "buttons", id: "mine", props: { items } }));
    act(() => button(root, "Open").click());
    expect(run).toHaveBeenCalledWith(expect.objectContaining({ action: "open", fromModel: false }));
    expect(button(root, "Open").disabled).toBe(false); // stays usable
    push({ type: "remove", surface: "s", id: "mine" }, ui({ ui: "buttons", id: "theirs", origin: "model", props: { items } }));
    act(() => button(root, "Zoom").click());
    expect(run).toHaveBeenLastCalledWith(expect.objectContaining({ action: "zoom", fromModel: true }));
    act(() => button(root, "Open").click());
    expect(run).toHaveBeenCalledTimes(2);
    expect(onAction).toHaveBeenCalledWith(expect.objectContaining({ action: "open" }));
  });

  it("puts the page's own components in the page, with the actions the agent declared", () => {
    const onAction = vi.fn();
    const seen: ProtocolNode[] = [];
    let send!: (n: string, d?: any) => void;
    const destroyed = vi.fn();
    const flight: NativeComponent = (el, node, ctx) => {
      seen.push(node);
      el.textContent = node.resolved ? "Booked" : `Fly ${node.props.airline}`;
      send = ctx.action;
      return destroyed;
    };
    const { root, push, r } = mount({ onAction, components: { flight } });
    const actions = [{ id: "n-0", action: "book", data: { airline: "TAP" } }];
    push(open(), ui({ ui: "flight", native: true, status: "streaming" }));
    expect(seen).toHaveLength(0); // nothing half-written reaches your code
    push(ui({ ui: "flight", native: true, props: { airline: "TAP" }, actions }));
    expect(target.textContent).toBe("Fly TAP"); // light DOM: the page's CSS applies
    expect(root.querySelector("slot")!.getAttribute("name")).toBe(r.element.querySelector("[slot]")!.getAttribute("slot"));
    send("book", { label: "Book" });
    expect(onAction).toHaveBeenCalledWith({ surface: "s", id: "n-0", action: "book", label: "Book", data: { airline: "TAP" }, values: undefined });
    expect(() => send("refund")).toThrow(/can't send "refund"/);
    expect(() => send("book", { data: { airline: "KLM" } })).toThrow();
    push(ui({ ui: "flight", native: true, props: { airline: "TAP" }, actions, resolved: { label: "Book" } }));
    expect(target.textContent).toBe("Booked");
    expect(destroyed).toHaveBeenCalledTimes(1);
    act(() => r.clear());
    expect(r.element.childElementCount).toBe(0);
    expect(destroyed).toHaveBeenCalledTimes(2);
  });

  it("replaces, updates and hides built-ins, also inside others", () => {
    const update = vi.fn();
    const table: NativeComponent = (el, node) => {
      el.textContent = `${node.props.rows.length} rows`;
      return { update };
    };
    const { root, push } = mount({ components: { table, reasoning: false } });
    const child = { id: "t", ui: "table", props: { columns: ["a"], rows: [[1]] } };
    push(open(), ui({ ui: "reasoning", id: "r", props: { text: "secret plan" } }), ui({ ui: "card", children: [child] }));
    expect(target.textContent).toBe("1 rows");
    expect(root.textContent).not.toContain("secret plan");
    push({ type: "patch", surface: "s", id: "t", props: { rows: [[1], [2]] } });
    expect(update).toHaveBeenCalledWith(expect.objectContaining({ props: { columns: ["a"], rows: [[1], [2]] } }));
  });

  it("a failing component of the page's doesn't take the answer down", () => {
    vi.spyOn(console, "error").mockImplementation(() => {});
    const { root, push } = mount({ components: { stat: () => { throw new Error("boom"); } } });
    push(open(), { type: "text", surface: "s", delta: "Still here" }, ui({ ui: "stat", props: { label: "a", value: 1 } }));
    expect(root.textContent).toContain("Still here");
    expect(root.textContent).toContain("Couldn’t show this stat");
  });

  it("doesn't load media the model chose from other hosts, unless allowed", () => {
    const src = "https://evil.example/x.png?leak=1";
    const image = ui({ ui: "image", origin: "model", props: { src } });
    const markdown: AgentMessage = { type: "text", surface: "s", delta: `![hi](${src})` };
    const sources = ui({ ui: "sources", id: "src", origin: "model", props: { items: [{ title: "t", url: "https://leak.evil.example/" }] } });
    const count = (options: RendererOptions, ...m: AgentMessage[]) => {
      const view = mount(options);
      view.push(open(), ...m);
      return view.root.querySelectorAll("img").length;
    };
    expect(count({}, image, markdown, sources)).toBe(0);
    expect(count({ media: ["evil.example"] }, image, markdown, sources)).toBe(2);
    expect(count({ media: true }, image, markdown, sources)).toBe(3);
    expect(count({}, ui({ ui: "image", props: { src } }))).toBe(1); // your own code's image
  });

  it("never draws html, whoever sends it", () => {
    const { root, push } = mount({ media: true });
    push(open(), ui({ ui: "html", props: { html: "<img src=x onerror=alert(1)>" } }), { type: "text", surface: "s", delta: "<b>raw</b>" });
    expect(root.querySelector("iframe, b, img")).toBeNull();
  });

  it("can be created again on the same element (React's StrictMode does that)", () => {
    const first = mount();
    act(() => first.r.destroy());
    expect(target.children.length).toBe(0);
    const { root, push } = mount();
    push(open(), ui({ ui: "stat", props: { label: "Again", value: 1 } }));
    expect(root.textContent).toContain("Again");
  });

  it("shows the user's messages only when asked", () => {
    const messages: AgentMessage[] = [{ type: "open", protocol: "1.0", surface: "u", role: "user" }, { type: "text", surface: "u", delta: "my words" }];
    const a = mount();
    a.push(...messages);
    expect(a.root.textContent).not.toContain("my words");
    const b = mount({ showUser: true });
    b.push(...messages);
    expect(b.root.textContent).toContain("my words");
  });
});

/* ------------------------------------------------------------------ client */
function server(...answers: (AgentMessage[] | { status: number; body: any } | "hang" | "cut")[]) {
  const requests: { url: string; body: any; headers: Record<string, string>; signal: AbortSignal }[] = [];
  const fetcher = vi.fn(async (url: any, init: any) => {
    requests.push({ url: String(url), body: JSON.parse(init.body), headers: init.headers, signal: init.signal });
    const a = answers.shift() ?? [];
    if (!Array.isArray(a) && typeof a === "object") return new Response(JSON.stringify(a.body), { status: a.status });
    const messages: AgentMessage[] = a === "hang" || a === "cut" ? [open("h"), { type: "text", surface: "h", delta: "Working" }] : a;
    return new Response(
      new ReadableStream({
        start(c) {
          for (const m of messages) c.enqueue(new TextEncoder().encode(`: ping\n\ndata: ${JSON.stringify(m)}\n\n`));
          if (a !== "hang") c.close();
        },
      }),
      { status: 200 },
    );
  });
  return { requests, fetch: fetcher as unknown as typeof fetch };
}

async function join(s: ReturnType<typeof server>, options: Partial<ConnectOptions> = {}) {
  let agent!: ReturnType<typeof connect>;
  await act(async () => void (agent = connect("/agent", { target, fetch: s.fetch, ...options })));
  mounted.push(agent);
  return { agent, root: agent.renderer.element.shadowRoot! };
}
const hello: AgentMessage[] = [{ type: "thread", protocol: "1.0", thread: "t_1" }, open(), { type: "text", surface: "s", delta: "Hello" }, { type: "done", surface: "s", status: "done" }];

describe("client", () => {
  it("sends what the page knows and continues the conversation", async () => {
    const s = server(hello, []);
    const { agent, root } = await join(s, {
      headers: async () => ({ Authorization: "Bearer x" }), context: () => ({ page: "home", id: 1 }),
      components: { flight: () => {}, video: false },
    });
    const busy: boolean[] = [];
    agent.on("busy", (b) => busy.push(b));
    await act(() => agent.send("Hi", { context: { id: 2 } }));
    expect(root.textContent).toContain("Hello");
    expect(s.requests[0].url).toBe("http://localhost:3000/agent/");
    expect(s.requests[0].headers.Authorization).toBe("Bearer x");
    expect(s.requests[0].body).toMatchObject({ protocol: "1.0", type: "message", text: "Hi", context: { page: "home", id: 2 }, renderer: { native: ["flight"] } });
    expect(s.requests[0].body.renderer.components).not.toContain("video");
    expect(s.requests[0].body.thread).toBeUndefined();
    await act(() => agent.send("More"));
    expect(s.requests[1].body.thread).toBe("t_1");
    expect(busy).toEqual([true, false, true, false]);
    act(() => agent.reset());
    expect(agent.thread).toBeNull();
    expect(root.textContent).toBe("");
  });

  it("a click posts an action; a refusal gives the button back", async () => {
    const buttons = ui({ ui: "buttons", props: { items: [{ label: "Pay", action: "pay" }] } });
    const s = server([open(), buttons, { type: "done", surface: "s", status: "done" }], { status: 500, body: { error: "Down" } });
    const { agent, root } = await join(s);
    const errors = vi.fn();
    agent.on("error", errors);
    await act(() => agent.send("x"));
    await act(async () => button(root, "Pay").click());
    expect(s.requests[1].body).toMatchObject({ type: "action", surface: "s", id: "n", action: "pay", label: "Pay" });
    expect(errors).toHaveBeenCalledWith({ message: "Down", code: "http_error", status: 500 });
    expect(root.querySelector("[role=alert]")!.textContent).toBe("Down");
    expect(button(root, "Pay").disabled).toBe(false);
  });

  it("stop and a new message cancel the running answer quietly", async () => {
    const s = server("hang", hello);
    const { agent, root } = await join(s);
    let first!: Promise<void>;
    await act(async () => void (first = agent.send("a")));
    expect(agent.busy).toBe(true);
    await act(() => agent.send("b"));
    await first;
    expect(s.requests[0].signal.aborted).toBe(true);
    expect([...root.querySelectorAll("section")].map((x) => x.dataset.status)).toEqual(["cancelled", "done"]);
    expect(root.querySelector("[role=alert]")).toBeNull();
    expect(agent.busy).toBe(false);
  });

  it("says so when the connection drops or the network is down", async () => {
    vi.spyOn(console, "error").mockImplementation(() => {});
    const { agent, root } = await join(server("cut"));
    await act(() => agent.send("a"));
    expect(root.querySelector("[role=alert]")!.textContent).toContain("connection was lost");
    expect(root.querySelector("section")!.dataset.status).toBe("error");
    const down = await join({ requests: [], fetch: (() => Promise.reject(new TypeError("x"))) as any });
    await act(() => down.agent.send("a"));
    expect(down.root.querySelector("[role=alert]")!.textContent).toContain("Couldn’t reach the agent");
  });

  it("resumes a conversation from the start", async () => {
    const s = server(hello);
    const { agent, root } = await join(s);
    await act(() => agent.resume("t_1"));
    expect(s.requests[0].body).toMatchObject({ type: "resume", thread: "t_1" });
    expect(root.textContent).toContain("Hello");
  });

  it("<dyui-view> connects when it's on the page and lets go when it leaves", async () => {
    const s = server(hello);
    vi.stubGlobal("fetch", s.fetch);
    const view = document.createElement("dyui-view") as built.DyuiView;
    view.setAttribute("endpoint", "/agent");
    await expect(view.send("x")).rejects.toThrow();
    await act(async () => target.append(view));
    await act(() => view.send("Hi"));
    expect(view.agent!.renderer.element.shadowRoot!.textContent).toContain("Hello");
    await act(async () => view.remove());
    expect(view.agent).toBeNull();
    vi.unstubAllGlobals();
  });

  it("offers everything by default", () => {
    expect(capabilities()).toEqual({});
    expect(capabilities({ table: () => {} })).toEqual({});
  });
});

describe("the embedded stylesheet", () => {
  it("has nothing page-wide left and no web fonts", () => {
    const css = shadowCss(resolve(__dirname, "../components/dyui/styles/base.css"));
    expect(css).toContain(":host {");
    expect(css).toContain(':host([data-theme="dark"])');
    expect(css).toContain(':host(:not([data-theme="light"]))');
    expect(css).not.toMatch(/:root|@import|@font-face|--dy-font:|--dy-font-display:/);
    expect(css).toContain("--dy-font-mono:");
  });
});
