import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import { copyFileSync, readFileSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const root = dirname(fileURLToPath(import.meta.url));

/**
 * CSS for a shadow root on someone else's page: imports inlined, page-level selectors moved
 * to the host element, web fonts left out (the page's own font is inherited).
 */
export function shadowCss(file: string, seen = new Set<string>()): string {
  if (seen.has(file)) return "";
  seen.add(file);
  return readFileSync(file, "utf8")
    .replace(/\/\*[\s\S]*?\*\//g, "")
    .replace(/@import\s+"([^"]+)";/g, (_, path: string) => (path.startsWith(".") ? shadowCss(resolve(dirname(file), path), seen) : ""))
    .replace(/:root:not\(([^)]+)\)/g, ":host(:not($1))")
    .replace(/:root(\[[^\]]+\])/g, ":host($1)")
    .replace(/:root\b/g, ":host")
    .replace(/--dy-font(-display)?:[^;]+;/g, "") // unset: `font-family: var(--dy-font)` then inherits
    .replace(/\s+/g, " ")
    .trim();
}

const seen = new Set<string>();
const styles = {
  name: "dyui-shadow-css",
  enforce: "pre" as const,
  buildStart: () => seen.clear(),
  resolveId(id: string, importer?: string) {
    if (!id.endsWith(".css") || !importer) return null;
    const file = id.startsWith(".") ? resolve(dirname(importer.replace(/\?.*$/, "")), id) : null;
    return file ? `\0css:${file}.js` : null;
  },
  load(id: string) {
    if (!id.startsWith("\0css:")) return null;
    const css = shadowCss(id.slice(5, -3), seen);
    return `import { addStyles } from ${JSON.stringify(resolve(root, "src/embed/styles.ts"))};\naddStyles(${JSON.stringify(css)});`;
  },
};

const types = {
  name: "dyui-types",
  writeBundle: () => copyFileSync(resolve(root, "src/embed/dyui.d.ts"), resolve(root, "dist/embed/dyui.d.ts")),
};

// One self-contained ES module (React included), served by the endpoint as dyui.js.
export default defineConfig({
  plugins: [styles, react(), types],
  resolve: { alias: { "@": resolve(root, "src") } },
  define: { "process.env.NODE_ENV": '"production"' },
  publicDir: false,
  build: {
    outDir: "dist/embed",
    emptyOutDir: true,
    lib: { entry: resolve(root, "src/embed/index.ts"), formats: ["es"], fileName: () => "dyui.js" },
    rolldownOptions: { output: { codeSplitting: false, minify: true } },
  },
} as any);
