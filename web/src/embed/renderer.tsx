/** Draws protocol messages inside a shadow root on someone else's page. */
import { useEffect, useMemo, useRef, useState, useSyncExternalStore, useId } from "react";
import { createRoot } from "react-dom/client";
import { MotionConfig } from "motion/react";
import { NodeView, Prose } from "@/components/dyui";
import { Invalid } from "@/components/dyui/developer/Invalid";
import { registry } from "@/components/dyui/registry";
import { NodeEnvContext, type NodeEnv } from "@/components/dyui/util/env";
import { SkelLines } from "@/components/dyui/util/ui";
import type { NodeContext, UINode } from "@/lib/types";
import type { AgentMessage, NativeComponent, ProtocolNode, Renderer, RendererOptions, UserAction } from "./dyui";
import { apply, EMPTY, raise, release, type State, type Surface, type SurfacePart } from "./state";
import { styleRoot } from "./styles";
import "./embed.css";

type Options = RendererOptions & { onAction?(action: UserAction): void; onReply?(text: string): void };
type Page = { host: HTMLElement; root: ShadowRoot; portal: HTMLElement; options: Options };

/** Component names the renderer knows, minus what never crosses the protocol. */
export const BUILTINS = Object.keys(registry).filter((n) => n !== "html" && n !== "invalid");

const sameOrigin = (url: string) => {
  try {
    return new URL(url, document.baseURI).origin === location.origin;
  } catch {
    return false;
  }
};

function mediaPolicy(media: RendererOptions["media"]): (url: string) => boolean {
  if (media === true) return () => true;
  const hosts = new Set((Array.isArray(media) ? media : []).map((h) => h.toLowerCase()));
  return (url) => {
    if (sameOrigin(url)) return true;
    try {
      return hosts.has(new URL(url).hostname.toLowerCase());
    } catch {
      return false;
    }
  };
}

const matches = (a: Record<string, any>, b: Record<string, any>) => JSON.stringify(a) === JSON.stringify(b);

/** One of the page's own components, in the page's DOM (so its CSS applies) through a slot. */
function Native({ draw, node, ctx, page }: { draw: NativeComponent; node: UINode; ctx: NodeContext; page: Page }) {
  const slot = "dyui-" + useId().replace(/[^\w-]/g, "");
  const [failed, setFailed] = useState(false);
  const live = useRef<{ update?(n: ProtocolNode): void } | null>(null);
  const wire = useMemo(() => raise(node), [node]);
  const latest = useRef({ ctx, wire });
  latest.current = { ctx, wire };

  const mount = useRef<{ el: HTMLElement; destroy: () => void } | null>(null);
  const unmount = () => {
    try {
      mount.current?.destroy();
    } catch (e) {
      console.error(e);
    }
    mount.current?.el.remove();
    mount.current = null;
    live.current = null;
  };
  useEffect(() => unmount, []);
  useEffect(() => {
    try {
      if (live.current?.update) {
        live.current.update(wire);
        return;
      }
      unmount();
      const el = document.createElement("div");
      el.slot = slot;
      page.host.append(el);
      mount.current = { el, destroy: () => {} };
      const made = draw(el, wire, {
        reply: (text) => latest.current.ctx.onReply(text),
        action: (name, detail = {}) => {
          const now = latest.current;
          let id = node.id;
          let data = detail.data;
          if (now.wire.native) {
            const options = (now.wire.actions ?? []).filter((a) => a.action === name);
            const found = data ? options.find((a) => matches(a.data, data!)) : options[0];
            if (!found) {
              const known = [...new Set((now.wire.actions ?? []).map((a) => a.action))].join(", ") || "none";
              throw new Error(`[dyui] "${node.ui}" can't send "${name}" with that data. The actions in its render(): ${known}.`);
            }
            id = found.id;
            data = found.data;
          }
          now.ctx.onAction({ component_id: id, action: name, label: detail.label, data, values: detail.values });
        },
      });
      if (typeof made === "function") mount.current.destroy = made;
      else if (made) {
        live.current = made;
        mount.current.destroy = () => made.destroy?.();
      }
      setFailed(false);
    } catch (e) {
      console.error(`[dyui] your "${node.ui}" component failed`, e);
      unmount();
      setFailed(true);
    }
  }, [wire, draw, page, slot]); // eslint-disable-line react-hooks/exhaustive-deps
  if (failed) return <div className="dy-c dy-notice">Couldn’t show this {node.ui.replace(/_/g, " ")}.</div>;
  return <slot name={slot} />;
}

const Pending = () => (
  <div className="dy-c dy-panel dy-pending" aria-hidden>
    <SkelLines lines={2} />
  </div>
);

function PartView({ part, surface, page }: { part: SurfacePart; surface: string; page: Page }) {
  const { options } = page;
  const fromModel = part.type === "text" || (part.type === "ui" && (part.node as ProtocolNode).origin === "model");
  const env = useMemo<NodeEnv>(
    () => ({
      root: page.root,
      portal: page.portal,
      allowMedia: fromModel ? mediaPolicy(options.media) : undefined,
      override: (node, ctx) => {
        const own = Object.hasOwn(options.components ?? {}, node.ui) ? options.components![node.ui] : undefined;
        if (own === undefined && node.ui === "html") {
          // the protocol carries data: markup from an agent is never run on someone's page
          const error = "html components aren't drawn here";
          return <Invalid node={{ id: node.id, ui: "invalid", status: "error", props: { raw: "", error } }} ctx={ctx} />;
        }
        if (own === undefined && !(node as ProtocolNode).native) return undefined;
        if (own === false) return null;
        if (node.status === "streaming" || !own) return <Pending />;
        return <Native key={node.id} draw={own} node={node} ctx={ctx} page={page} />;
      },
    }),
    [page, options, fromModel],
  );
  const ctx = useMemo<NodeContext>(
    () => ({
      messageId: surface,
      threadId: null,
      interactive: true,
      onReply: (text) => options.onReply?.(text),
      onAction: (req) => {
        const act: UserAction = { surface, id: req.component_id, action: req.action, label: req.label, data: req.data, values: req.values };
        const entry = Object.hasOwn(options.actions ?? {}, req.action) ? options.actions![req.action] : undefined;
        const local = typeof entry === "function" ? { run: entry, model: false } : entry;
        if (local && (!fromModel || local.model)) {
          local.run({ ...act, fromModel });
          return "handled";
        }
        options.onAction?.(act);
      },
    }),
    [surface, options, fromModel],
  );
  if (part.type === "text") {
    return (
      <NodeEnvContext.Provider value={env}>
        <div className="dy-c">
          <Prose text={part.text} />
        </div>
      </NodeEnvContext.Provider>
    );
  }
  if (part.type !== "ui") return null;
  return (
    <NodeEnvContext.Provider value={env}>
      <NodeView node={part.node} ctx={ctx} />
    </NodeEnvContext.Provider>
  );
}

const partKey = (p: SurfacePart, i: number) => (p.type === "ui" ? `${p.node.id}:${p.rev ?? 0}` : `t${i}`);

function SurfaceView({ surface, page }: { surface: Surface; page: Page }) {
  return (
    <section className="dy-surface" data-role={surface.role} data-status={surface.status} aria-busy={surface.status === "streaming"}>
      {surface.parts.map((p, i) => (
        <PartView key={partKey(p, i)} part={p} surface={surface.id} page={page} />
      ))}
      {surface.error && (
        <div className="dy-notice" role="alert">
          {surface.error}
        </div>
      )}
    </section>
  );
}

function View({ page, subscribe, get }: { page: Page; subscribe: (fn: () => void) => () => void; get: () => State }) {
  const state = useSyncExternalStore(subscribe, get);
  const shown = page.options.showUser ? state.surfaces : state.surfaces.filter((s) => s.role !== "user");
  const last = shown[shown.length - 1];
  const waiting = state.busy && !(last?.role === "assistant" && last.status === "streaming" && last.parts.length > 0);
  return (
    <div className="dy-root dy-surfaces" aria-live="polite">
      {shown.map((s) => (
        <SurfaceView key={s.id} surface={s} page={page} />
      ))}
      {waiting && (
        <div className="dy-thinking" role="status" aria-label="Working on it">
          <SkelLines lines={2} />
        </div>
      )}
      {state.notice && (
        <div className="dy-notice" role="alert">
          {state.notice}
        </div>
      )}
    </div>
  );
}

export function createRenderer(target: HTMLElement, options: Options = {}): Renderer {
  const host = document.createElement("div");
  host.className = "dyui";
  const theme = options.theme ?? "light";
  if (theme !== "system") host.dataset.theme = theme;
  const root = host.attachShadow({ mode: "open" });
  styleRoot(root, options.nonce);
  const mount = document.createElement("div");
  const portal = document.createElement("div");
  portal.className = "dy-root";
  root.append(mount, portal);
  target.append(host);

  let state = EMPTY;
  const listeners = new Set<() => void>();
  const set = (next: State) => {
    if (next === state) return;
    state = next;
    listeners.forEach((fn) => fn());
  };
  const react = createRoot(mount);
  react.render(
    <MotionConfig nonce={options.nonce}>
      <View
        page={{ host, root, portal, options }}
        get={() => state}
        subscribe={(fn) => {
          listeners.add(fn);
          return () => listeners.delete(fn);
        }}
      />
    </MotionConfig>,
  );
  return {
    element: host,
    push: (m: AgentMessage) => set(apply(state, m)),
    busy: (on) => set({ ...state, busy: on, notice: on ? null : state.notice }),
    release: (surface, id) => set(release(state, surface, id)),
    clear: () => set(EMPTY),
    destroy: () => {
      react.unmount();
      host.remove();
    },
  };
}
