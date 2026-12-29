/** `<dyui-view endpoint="/agent">`: the same connection, for pages that prefer markup. */
import { connect } from "./client";
import type { Agent, ConnectOptions } from "./dyui";

const Base = (typeof HTMLElement === "undefined" ? class {} : HTMLElement) as typeof HTMLElement;

export class DyuiView extends Base {
  options: Partial<ConnectOptions> = {};
  #agent: Agent | null = null;

  get agent(): Agent | null {
    return this.#agent;
  }

  connectedCallback(): void {
    const endpoint = this.getAttribute("endpoint");
    if (this.#agent || !endpoint) return;
    const theme = this.getAttribute("theme");
    this.style.display ||= "block";
    this.#agent = connect(endpoint, {
      ...(theme === "light" || theme === "dark" || theme === "system" ? { theme } : {}),
      ...this.options,
      target: this,
    });
  }

  disconnectedCallback(): void {
    this.#agent?.destroy();
    this.#agent = null;
  }

  send(text: string, options?: { context?: Record<string, any> }): Promise<void> {
    if (!this.#agent) return Promise.reject(new Error("<dyui-view> isn't on the page yet, or has no endpoint"));
    return this.#agent.send(text, options);
  }
}

if (typeof customElements !== "undefined" && !customElements.get("dyui-view")) customElements.define("dyui-view", DyuiView);
