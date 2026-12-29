// An agent that isn't written in Python and doesn't use the dyui package: it speaks the
// protocol by sending JSON. Copy the renderer here first (`dyui renderer .`), then:
//
//   node agent.mjs            → http://127.0.0.1:8020
import { createServer } from "node:http";
import { readFile } from "node:fs/promises";

const PAGE = `<!doctype html><meta charset="utf-8"><title>Any backend</title>
<style>body{font:16px Georgia,serif;max-width:560px;margin:48px auto;padding:0 16px}</style>
<h1>Server room</h1><dyui-view endpoint="/agent"></dyui-view>
<script type="module">
  import "/dyui.js";
  document.querySelector("dyui-view").send("How is the server room?");
</script>`;

const shown = new Map(); // surface → the buttons it offers: only those may come back
let count = 0;

function* answer(request) {
  const surface = `s${++count}`;
  if (request.type === "action") {
    // send the component again with `resolved`, so it shows what was chosen
    const node = shown.get(request.surface);
    shown.delete(request.surface); // answered once
    yield { type: "ui", surface: request.surface, node: { ...node, resolved: { label: request.label ?? "", values: {} } } };
  }
  yield { type: "open", protocol: "1.0", surface };
  if (request.type === "action") {
    yield { type: "text", surface, delta: `Fan set to **${request.action === "fan_high" ? "high" : "low"}**.` };
  } else {
    yield { type: "text", surface, delta: "It is warmer than usual." };
    yield { type: "ui", surface, node: { id: "temp", ui: "stat", props: { label: "Temperature", value: 27, unit: "°C" } } };
    yield { type: "patch", surface, id: "temp", props: { value: 29, delta: "+2 °C", trend: "up" } };
    const items = [{ label: "Fan high", action: "fan_high", style: "primary" }, { label: "Fan low", action: "fan_low" }];
    const node = { id: "fan", ui: "buttons", props: { items } };
    shown.set(surface, node);
    yield { type: "ui", surface, node };
  }
  yield { type: "done", surface, status: "done" };
}

const json = (res, status, body) => res.writeHead(status, { "content-type": "application/json" }).end(JSON.stringify(body));

createServer(async (req, res) => {
  if (req.method === "GET" && req.url === "/") return res.writeHead(200, { "content-type": "text/html" }).end(PAGE);
  if (req.method === "GET" && req.url === "/dyui.js")
    return res.writeHead(200, { "content-type": "text/javascript" }).end(await readFile(new URL("dyui.js", import.meta.url)));
  if (req.method !== "POST" || req.url !== "/agent/") return json(res, 404, { error: "Not found." });
  // JSON only: a page on another site can't send it without a CORS preflight, which this never grants
  if (!req.headers["content-type"]?.startsWith("application/json")) return json(res, 415, { error: "Send JSON." });

  let text = "";
  for await (const chunk of req) if ((text += chunk).length > 1e6) return json(res, 413, { error: "Too large." });
  let request;
  try {
    request = JSON.parse(text);
  } catch {
    return json(res, 400, { error: "Invalid JSON.", code: "invalid_request" });
  }
  const offered = shown.get(request.surface)?.props.items ?? [];
  if (request.type === "action" && !offered.some((item) => item.action === request.action))
    return json(res, 400, { error: "Unknown action.", code: "unknown_action" });

  res.writeHead(200, { "content-type": "text/event-stream", "cache-control": "no-cache" });
  for (const message of answer(request)) {
    res.write(`data: ${JSON.stringify(message)}\n\n`);
    await new Promise((done) => setTimeout(done, 150));
  }
  res.end();
}).listen(8020, "127.0.0.1", () => console.log("http://127.0.0.1:8020"));
