/**
 * What's on screen, as plain data: `apply` folds one protocol message into it.
 */
import { appendText, upsertNode } from "@/lib/store";
import type { Part, UINode } from "@/lib/types";
import type { AgentMessage, ProtocolNode } from "./dyui";

/** A part, plus a revision that forces a fresh component (see `release`). */
export type SurfacePart = Part & { rev?: number };

export type Surface = {
  id: string;
  role: "assistant" | "user";
  parts: SurfacePart[];
  status: "streaming" | "done" | "cancelled" | "error";
  error?: string;
};

export type State = { surfaces: Surface[]; busy: boolean; notice: string | null };
export const EMPTY: State = { surfaces: [], busy: false, notice: null };

const isNode = (v: unknown): v is ProtocolNode => !!v && typeof v === "object" && typeof (v as any).ui === "string" && typeof (v as any).id === "string";

/** Wire form → what DyUI's components read (the answer sits in a private prop there). */
export function lower(node: ProtocolNode): UINode {
  const deep = (v: any): any => {
    if (Array.isArray(v)) return v.map(deep);
    if (isNode(v) && v.props && typeof v.props === "object") return lower(v);
    if (v && typeof v === "object") return Object.fromEntries(Object.entries(v).map(([k, x]) => [k, deep(x)]));
    return v;
  };
  const { resolved, ...rest } = node;
  const props = node.native ? { ...node.props } : (deep(node.props ?? {}) as Record<string, any>);
  delete props.__resolved__;
  if (resolved) props.__resolved__ = resolved;
  return { ...rest, props, ...(node.children ? { children: node.children.map(deep) } : {}) } as UINode;
}

/** The opposite of `lower`, for the page's own components. */
export function raise(node: UINode): ProtocolNode {
  const deep = (v: any): any => {
    if (Array.isArray(v)) return v.map(deep);
    if (isNode(v) && (v as any).props) return raise(v as UINode);
    if (v && typeof v === "object") return Object.fromEntries(Object.entries(v).map(([k, x]) => [k, deep(x)]));
    return v;
  };
  const { __resolved__: resolved, ...props } = node.props ?? {};
  return {
    ...node,
    props: deep(props),
    ...(node.children ? { children: node.children.map(deep) } : {}),
    ...(resolved ? { resolved } : {}),
  } as ProtocolNode;
}

/** Replace the node with `id`, wherever it is inside `value`. Same reference if it isn't there. */
function updateDeep<T>(value: T, id: string, fn: (n: UINode) => UINode, depth = 0): T {
  if (!value || typeof value !== "object" || depth > 100) return value;
  if (Array.isArray(value)) {
    const next = value.map((v) => updateDeep(v, id, fn, depth + 1));
    return (next.some((v, i) => v !== value[i]) ? next : value) as T;
  }
  if (isNode(value) && value.id === id && (value as any).props) return fn(value as unknown as UINode) as T;
  let changed = false;
  const out: Record<string, unknown> = {};
  for (const [k, v] of Object.entries(value)) {
    out[k] = updateDeep(v, id, fn, depth + 1);
    if (out[k] !== v) changed = true;
  }
  return (changed ? out : value) as T;
}

function patched(node: UINode, change: Record<string, any>): UINode {
  const props = { ...node.props };
  for (const [k, v] of Object.entries(change)) {
    if (k.startsWith("__")) continue;
    if (v === null) delete props[k];
    else props[k] = v;
  }
  return { ...node, props };
}

const inSurface = (state: State, id: string, fn: (s: Surface) => Surface): State => {
  const i = state.surfaces.findIndex((s) => s.id === id);
  if (i < 0) {
    console.warn(`[dyui] ignored a message for surface "${id}", which isn't open`);
    return state;
  }
  const surfaces = state.surfaces.slice();
  surfaces[i] = fn(surfaces[i]);
  return { ...state, surfaces };
};

export function apply(state: State, m: AgentMessage): State {
  switch (m.type) {
    case "open": {
      const fresh: Surface = { id: m.surface, role: m.role === "user" ? "user" : "assistant", parts: [], status: "streaming" };
      const i = state.surfaces.findIndex((s) => s.id === m.surface);
      const surfaces = i < 0 ? [...state.surfaces, fresh] : state.surfaces.map((s, j) => (j === i ? fresh : s));
      return { ...state, surfaces };
    }
    case "text":
      return m.delta ? inSurface(state, m.surface, (s) => ({ ...s, parts: appendText(s.parts, m.delta) })) : state;
    case "ui":
      if (!isNode(m.node)) return state;
      return inSurface(state, m.surface, (s) => ({ ...s, parts: upsertNode(s.parts, lower(m.node)) }));
    case "patch":
      return inSurface(state, m.surface, (s) => ({ ...s, parts: updateDeep(s.parts, m.id, (n) => patched(n, m.props ?? {})) }));
    case "remove":
      return inSurface(state, m.surface, (s) => ({ ...s, parts: s.parts.filter((p) => !(p.type === "ui" && p.node.id === m.id)) }));
    case "done":
      return inSurface(state, m.surface, (s) => ({ ...s, status: m.status ?? "done" }));
    case "delete":
      return { ...state, surfaces: state.surfaces.filter((s) => s.id !== m.surface) };
    case "error":
      return m.surface && state.surfaces.some((s) => s.id === m.surface)
        ? inSurface(state, m.surface, (s) => ({ ...s, error: m.message }))
        : { ...state, notice: m.message };
    default:
      return state; // "thread" isn't drawn; later minor versions may add types
  }
}

/** Remount the part holding component `id`, so it forgets a click that didn't get through. */
export function release(state: State, surface: string, id: string): State {
  return inSurface(state, surface, (s) => ({
    ...s,
    parts: s.parts.map((p) =>
      p.type === "ui" && updateDeep(p.node, id, (n) => ({ ...n })) !== p.node ? { ...p, rev: (p.rev ?? 0) + 1 } : p,
    ),
  }));
}
