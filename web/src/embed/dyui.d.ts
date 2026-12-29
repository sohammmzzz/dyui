/**
 * Types of `dyui.js`, the DyUI protocol renderer. Keep this file next to dyui.js.
 */

/** A component as the agent sent it. */
export type ProtocolNode = {
  id: string;
  ui: string;
  props: Record<string, any>;
  children?: ProtocolNode[];
  status?: "streaming" | "done" | "error";
  error?: string;
  /** "model": the model wrote it, so its props and data are model-chosen */
  origin?: "model";
  /** set once the user has answered it */
  resolved?: { label?: string; values?: Record<string, any> };
  /** a custom component your page draws itself, and the actions it may send */
  native?: true;
  actions?: { id: string; action: string; data: Record<string, any> }[];
};

/** Agent → app. */
export type AgentMessage =
  | { type: "thread"; protocol: string; thread: string; title?: string }
  | { type: "open"; protocol: string; surface: string; role?: "assistant" | "user" }
  | { type: "text"; surface: string; delta: string }
  | { type: "ui"; surface: string; node: ProtocolNode }
  | { type: "patch"; surface: string; id: string; props: Record<string, any> }
  | { type: "remove"; surface: string; id: string }
  | { type: "done"; surface: string; status: "done" | "cancelled" | "error" }
  | { type: "delete"; surface: string }
  | { type: "error"; code: string; message: string; surface?: string };

/** What the user did with a component. */
export type UserAction = {
  surface: string;
  id: string;
  action: string;
  label?: string;
  data?: Record<string, any>;
  values?: Record<string, any>;
};

/** Passed to your own components, beside the element and the node. */
export type NativeContext = {
  /** Send one of the component's actions to the agent. */
  action(name: string, detail?: { label?: string; data?: Record<string, any>; values?: Record<string, any> }): void;
  /** Send text as if the user had typed it. */
  reply(text: string): void;
};

/**
 * Draws a component with your own code, inside `element` (which lives in your page, so your
 * CSS applies). Return a cleanup function, or `{ update, destroy }` to handle changes
 * yourself; otherwise it's called again when the component changes.
 * Treat `node.props` as untrusted: set text with `textContent`, check URLs.
 */
export type NativeComponent = (
  element: HTMLElement,
  node: ProtocolNode,
  context: NativeContext,
) => void | (() => void) | { update?(node: ProtocolNode): void; destroy?(): void };

/** An action your page handles itself instead of sending it to the agent. */
export type LocalAction = (action: UserAction & { fromModel: boolean }) => void;

export type RendererOptions = {
  /** "light" (default), "dark", or "system" to follow the OS */
  theme?: "light" | "dark" | "system";
  /** your own components by name, replacing DyUI's or drawing `native` ones; `false` hides one */
  components?: Record<string, NativeComponent | false>;
  /**
   * Actions handled in the page (open a record, change the route). By default they don't run
   * for components the model wrote, which can name any action; `{ run, model: true }` allows it.
   */
  actions?: Record<string, LocalAction | { run: LocalAction; model?: boolean }>;
  /**
   * Images, audio and video in what the *model* wrote load by themselves only from your own
   * origin, so a manipulated model can't leak data in an image address. List the hosts you
   * trust (["cdn.example.com"]), or pass true for any.
   */
  media?: boolean | string[];
  /** also show the user's own messages (default false: your page has its own input) */
  showUser?: boolean;
  /** your CSP nonce, if your style-src needs one */
  nonce?: string;
};

export type Renderer = {
  /** Draw one message. Works with any transport. */
  push(message: AgentMessage): void;
  /** Show or hide the "thinking" placeholder. */
  busy(on: boolean): void;
  /** Make a component usable again after its action couldn't be delivered. */
  release(surface: string, id: string): void;
  /** Take everything off the screen. */
  clear(): void;
  destroy(): void;
  /** The element DyUI draws in (`.dyui`): set `--dy-*` custom properties on it. */
  readonly element: HTMLElement;
};

/** The renderer alone, for your own connection: call `push` for every message you receive. */
export function createRenderer(
  target: HTMLElement,
  options?: RendererOptions & { onAction?(action: UserAction): void; onReply?(text: string): void },
): Renderer;

export type ConnectOptions = RendererOptions & {
  /** where answers appear */
  target: HTMLElement;
  /** extra request headers (e.g. a bearer token), or a function returning them */
  headers?: Record<string, string> | (() => Record<string, string> | Promise<Record<string, string>>);
  /** what your page tells the agent with every message (`msg.context` in Python) */
  context?: Record<string, any> | (() => Record<string, any>);
  /** continue this conversation */
  thread?: string;
  fetch?: typeof fetch;
};

export type AgentEvents = {
  message: AgentMessage;
  busy: boolean;
  error: { message: string; code: string; status?: number };
};

export type Agent = {
  /** Send a message; resolves when the answer is complete. A running answer is stopped first. */
  send(text: string, options?: { context?: Record<string, any> }): Promise<void>;
  /** Show an earlier conversation again and continue it. */
  resume(thread: string): Promise<void>;
  /** Stop the running answer. */
  stop(): void;
  /** Start a new conversation. */
  reset(): void;
  /** Listen; returns a function that stops listening. */
  on<K extends keyof AgentEvents>(event: K, listener: (detail: AgentEvents[K]) => void): () => void;
  destroy(): void;
  readonly thread: string | null;
  readonly busy: boolean;
  readonly renderer: Renderer;
};

/** Connect a page to an agent over HTTP. `endpoint` is where the agent is mounted, e.g. "/agent". */
export function connect(endpoint: string, options: ConnectOptions): Agent;

/** `<dyui-view endpoint="/agent" theme="dark">`; the connected agent is its `agent` property. */
export class DyuiView extends HTMLElement {
  /** set before the element is added to the page */
  options: Partial<ConnectOptions>;
  readonly agent: Agent | null;
  send(text: string, options?: { context?: Record<string, any> }): Promise<void>;
}

/** The protocol version this file speaks. */
export const VERSION: string;
