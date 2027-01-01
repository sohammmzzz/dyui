import { act } from "react";
import { createRoot } from "react-dom/client";
import { afterEach, describe, expect, it, vi } from "vitest";
import type { NodeContext, UINode } from "../../../lib/types";
import { NodeView } from "..";

(globalThis as any).IS_REACT_ACT_ENVIRONMENT = true;
vi.stubGlobal("ResizeObserver", class { observe() {} unobserve() {} disconnect() {} });

const ctx = { messageId: "m", threadId: "t", onAction() {}, onReply() {}, interactive: false } as unknown as NodeContext;

function draw(ui: string, props: Record<string, unknown>, status: UINode["status"] = "done") {
  const host = document.createElement("div");
  document.body.append(host);
  act(() => createRoot(host).render(<NodeView node={{ id: "n", ui, props, status }} ctx={ctx} />));
  return host;
}
afterEach(() => document.body.replaceChildren());

const PROPS: Record<string, Record<string, unknown>> = {
  chart: { kind: "bar", labels: ["Jan"], series: [{ name: "revenue", data: [100000] }] },
  table: { columns: ["month"], rows: [["Jan"]] },
  stat: { label: "Revenue", value: "$100,000" },
  stats: { items: [{ label: "Revenue", value: "$100,000" }] },
  keyvalue: { items: [{ key: "month", value: "Jan" }] },
  progress: { value: 40 },
};

describe("source line", () => {
  for (const [ui, props] of Object.entries(PROPS)) {
    it(`${ui} says what its numbers are`, () => {
      expect(draw(ui, { ...props, source: "sales · sum of revenue" }).querySelector(".dy-source")?.textContent).toBe("sales · sum of revenue");
    });
    it(`${ui} has no line without a source, or while streaming`, () => {
      expect(draw(ui, props).querySelector(".dy-source")).toBeNull();
      expect(draw(ui, { ...props, source: "sales" }, "streaming").querySelector(".dy-source")).toBeNull();
    });
  }
  it("is text, never markup", () => {
    const host = draw("stat", { ...PROPS.stat, source: "<img src=x onerror=alert(1)>" });
    expect(host.querySelector("img")).toBeNull();
  });
});

describe("a component waiting for its data", () => {
  it("shows a skeleton and no number", () => {
    for (const ui of Object.keys(PROPS)) {
      const host = draw(ui, ui === "chart" ? { kind: "bar", title: "Revenue" } : {}, "streaming");
      expect(host.textContent).not.toMatch(/\d/);
      expect(host.querySelector(".dy-c")).not.toBeNull();
    }
  });
});
