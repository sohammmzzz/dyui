/** Talks to an agent's endpoint: POST a message, read the answer as Server-Sent Events. */
import { isAbortError, readSSE } from "@/lib/sse";
import type { Agent, AgentEvents, AgentMessage, ConnectOptions, UserAction } from "./dyui";
import { BUILTINS, createRenderer } from "./renderer";

export const VERSION = "1.0";

class RequestError extends Error {
  constructor(message: string, readonly code: string, readonly status?: number) {
    super(message);
  }
}

/** What this page can draw, so the agent (and its model) only use that. */
export function capabilities(components: ConnectOptions["components"] = {}) {
  const native = Object.keys(components).filter((n) => components[n] && !BUILTINS.includes(n));
  const hidden = Object.keys(components).filter((n) => components[n] === false);
  return {
    ...(native.length ? { native } : {}),
    ...(hidden.length ? { components: BUILTINS.filter((n) => !hidden.includes(n)) } : {}),
  };
}

export function connect(endpoint: string, options: ConnectOptions): Agent {
  const url = new URL(endpoint.replace(/\/*$/, "/"), document.baseURI).href;
  const listeners: { [K in keyof AgentEvents]: Set<(d: any) => void> } = { message: new Set(), busy: new Set(), error: new Set() };
  const emit = <K extends keyof AgentEvents>(event: K, detail: AgentEvents[K]) => listeners[event].forEach((fn) => fn(detail));
  const running = new Set<AbortController>();
  let answer: AbortController | null = null; // the message or resume being answered; actions run beside it
  let thread: string | null = options.thread ?? null;

  const renderer = createRenderer(options.target, {
    ...options,
    onReply: (text) => void agent.send(text),
    onAction: (action) => void act(action),
  });

  const settle = (controller: AbortController) => {
    running.delete(controller);
    if (answer === controller) answer = null;
    if (running.size === 0) {
      renderer.busy(false);
      emit("busy", false);
    }
  };

  async function request(body: Record<string, any>, controller: AbortController): Promise<void> {
    if (running.size === 0) emit("busy", true);
    running.add(controller);
    renderer.busy(true);
    const open = new Set<string>(); // surfaces this answer started and hasn't finished
    let status: "cancelled" | "error" = "error";
    try {
      const extra = typeof options.headers === "function" ? await options.headers() : options.headers;
      const res = await (options.fetch ?? fetch)(url, {
        method: "POST",
        credentials: "include",
        headers: { ...extra, "Content-Type": "application/json", Accept: "text/event-stream" },
        body: JSON.stringify({ protocol: VERSION, ...(thread ? { thread } : {}), renderer: capabilities(options.components), ...body }),
        signal: controller.signal,
      });
      if (!res.ok || !res.body) {
        const problem = await res.json().catch(() => ({}));
        throw new RequestError(problem.error || `The agent answered ${res.status}.`, problem.code || "http_error", res.status);
      }
      for await (const { data } of readSSE(res.body, controller.signal)) {
        let message: AgentMessage;
        try {
          message = JSON.parse(data);
        } catch {
          continue;
        }
        if (message.type === "thread") thread = message.thread;
        else if (message.type === "open") open.add(message.surface);
        else if (message.type === "done" || message.type === "delete") open.delete(message.surface);
        renderer.push(message);
        emit("message", message);
      }
      if (open.size && body.type !== "resume") throw new RequestError("The connection was lost. Try again.", "disconnected");
    } catch (e) {
      if (controller.signal.aborted || isAbortError(e)) {
        status = "cancelled";
        return;
      }
      const err = e instanceof RequestError ? e : new RequestError("Couldn’t reach the agent. Check your connection and try again.", "network");
      if (!(e instanceof RequestError)) console.error(e);
      if (err.code !== "already_answered") renderer.push({ type: "error", code: err.code, message: err.message });
      emit("error", { message: err.message, code: err.code, status: err.status });
      throw err;
    } finally {
      if (body.type !== "resume") open.forEach((surface) => renderer.push({ type: "done", surface, status }));
      settle(controller);
    }
  }

  async function act({ surface, id, ...detail }: UserAction): Promise<void> {
    try {
      await request({ type: "action", surface, id, ...detail }, new AbortController());
    } catch (e) {
      // already answered elsewhere: leave it alone. Anything else: let the user try again.
      if (!(e instanceof RequestError && e.code === "already_answered")) renderer.release(surface, id);
    }
  }

  async function ask(body: Record<string, any>): Promise<void> {
    answer?.abort();
    const controller = (answer = new AbortController());
    await request(body, controller).catch(() => {}); // shown on the page and sent to "error" listeners
  }

  const agent: Agent = {
    send(text, { context } = {}) {
      const page = typeof options.context === "function" ? options.context() : options.context;
      const all = { ...page, ...context };
      return ask({ type: "message", text, ...(Object.keys(all).length ? { context: all } : {}) });
    },
    resume(id) {
      agent.stop();
      renderer.clear();
      thread = id;
      return ask({ type: "resume" });
    },
    stop() {
      [...running].forEach((c) => c.abort());
    },
    reset() {
      agent.stop();
      renderer.clear();
      thread = null;
    },
    on(event, listener) {
      listeners[event].add(listener);
      return () => void listeners[event].delete(listener);
    },
    destroy() {
      agent.stop();
      renderer.destroy();
    },
    get thread() {
      return thread;
    },
    get busy() {
      return running.size > 0;
    },
    renderer,
  };
  return agent;
}
