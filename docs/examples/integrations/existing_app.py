"""A server that already exists, with its own page, and a DyUI agent added to it."""
import dyui
from dyui import ui
from fastapi import FastAPI
from fastapi.responses import HTMLResponse

app = dyui.App(title="Orders assistant", starters=["How are orders today?"])


@app.on_message
async def reply(msg: dyui.Message, chat: dyui.Chat):
    page = msg.context.get("page", "unknown")  # what the page said about itself
    yield f"You're on the **{page}** page. Two orders are waiting.\n\n"
    yield ui.Table(["Order", "Customer", "Total"], [["#1042", "Orchid Cafe", 120], ["#1043", "Banyan Books", 43]])
    yield ui.Buttons([ui.Button("Pack them", action="pack", data={"orders": [1042, 1043]}, style="primary")])


@app.on_action("pack")
async def pack(action: dyui.Action, chat: dyui.Chat):
    yield ui.Callout(f"Packing {len(action.data['orders'])} orders.", level="success")


# ---- the server and page you already have --------------------------------------------

PAGE = """<!doctype html>
<meta charset="utf-8"><title>My shop</title>
<style>
  body { font: 16px system-ui; max-width: 640px; margin: 48px auto; padding: 0 16px }
  .dyui { --dy-accent: #0a7d55 }
</style>
<h1>Orders</h1>
<button id="ask">How are orders today?</button>
<div id="answers"></div>
<script type="module">
  import { connect } from "/agent/dyui.js";
  const agent = connect("/agent", {
    target: document.querySelector("#answers"),
    context: { page: "orders" },
  });
  document.querySelector("#ask").onclick = () => agent.send("How are orders today?");
</script>"""

server = FastAPI()


@server.get("/", response_class=HTMLResponse)
def home():
    return PAGE


server.mount("/agent", app.endpoint())  # with your own sign-in: app.endpoint(user=...)
