/**
 * The stylesheet of the embedded renderer. In the embed build every component's CSS import
 * becomes an `addStyles` call (see the plugin in vite.embed.config.ts); the result is
 * adopted by each shadow root, so it never touches the host page.
 */
const parts: string[] = [];
let sheet: CSSStyleSheet | null = null;

export function addStyles(css: string): void {
  parts.push(css);
}

export function styleRoot(root: ShadowRoot, nonce?: string): void {
  const css = parts.join("\n");
  if (!css) return;
  if ("adoptedStyleSheets" in root && typeof CSSStyleSheet === "function" && "replaceSync" in CSSStyleSheet.prototype) {
    if (!sheet) {
      sheet = new CSSStyleSheet();
      sheet.replaceSync(css);
    }
    root.adoptedStyleSheets = [sheet];
    return;
  }
  const el = document.createElement("style");
  if (nonce) el.nonce = nonce;
  el.textContent = css;
  root.append(el);
}
