/**
 * What surrounds a rendered node. The chat app uses the defaults; the embedded renderer
 * (src/embed) sets these, because there DyUI is a guest on someone else's page.
 */
import { createContext, useCallback, useContext, type ComponentProps, type ReactNode } from "react";
import { AnimatePresence } from "motion/react";
import type { NodeContext, UINode } from "../../../lib/types";

export type NodeEnv = {
  /** where full-screen layers (the lightbox) go; default: document.body */
  portal?: HTMLElement | null;
  /** the shadow root the components render in, if any */
  root?: ShadowRoot;
  /** may this image, audio or video URL load by itself? default: yes */
  allowMedia?: (url: string) => boolean;
  /** draw a node some other way; undefined → DyUI's own component */
  override?: (node: UINode, ctx: NodeContext) => ReactNode | undefined;
};

export const NodeEnvContext = createContext<NodeEnv>({});
export const useNodeEnv = () => useContext(NodeEnvContext);

/** `(url) => url`, or null when the page doesn't let that URL load by itself. */
export function useMedia(): (url: string | null | undefined) => string | null {
  const { allowMedia } = useNodeEnv();
  return useCallback((url) => (url && (!allowMedia || allowMedia(url)) ? url : null), [allowMedia]);
}

/** AnimatePresence `popLayout`, which has to know when it runs inside a shadow root. */
export function PopPresence(props: Omit<ComponentProps<typeof AnimatePresence>, "mode" | "root">) {
  const { root } = useNodeEnv();
  return <AnimatePresence {...props} mode="popLayout" root={root} />;
}
