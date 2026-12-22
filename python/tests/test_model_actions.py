"""Model-written components can't reach @app.on_action handlers unless they opt in."""
import json

import httpx

import dyui
from dyui import ui


def _app(tmp_path, *, model: bool):
    app = dyui.App("t", persist=False, data_dir=tmp_path)
    calls: list = []

    @app.on_message
    async def reply(msg, chat):
        if msg.text == "offer":
            yield ui.Confirm(title="Refund $10?", action="refund", data={"amount": 10})
        else:
            yield msg.text  # an "echo LLM": the user (or an injection) writes the model's output

    @app.on_action("refund", model=model)
    async def refund(action, chat):
        calls.append((action.data, action.from_model))
        yield "ok"

    return app, calls


async def _click(app, text, action="refund", data=None):
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://t") as c:
        await c.get("/api/config")
        ev = (await c.post("/api/chat", json={"message": {"text": text}})).text
        tid = json.loads(ev.split("event: thread\ndata: ", 1)[1].split("\n", 1)[0])["id"]
        msg = (await c.get(f"/api/threads/{tid}")).json()["messages"][-1]
        node = next(p["node"] for p in msg["parts"] if p["type"] == "ui")
        return await c.post("/api/action", json={"thread_id": tid, "message_id": msg["id"], "component_id": node["id"],
                                                 "action": action, "data": data or {}, "values": {}})


def _fence(obj):
    return "```dyui\n" + json.dumps(obj) + "\n```"


async def test_model_button_does_not_reach_handler_by_default(tmp_path):
    app, calls = _app(tmp_path, model=False)
    r = await _click(app, _fence({"ui": "buttons", "items": [{"label": "x", "action": "refund", "data": {"amount": 99999}}]}),
                     data={"amount": 99999})
    assert r.status_code == 200 and calls == []


async def test_model_button_reaches_opted_in_handler_marked_from_model(tmp_path):
    app, calls = _app(tmp_path, model=True)
    await _click(app, _fence({"ui": "buttons", "items": [{"label": "x", "action": "refund", "data": {"amount": 5}}]}),
                 data={"amount": 5})
    assert calls == [({"amount": 5}, True)]


async def test_developer_component_reaches_handler_with_trusted_data(tmp_path):
    app, calls = _app(tmp_path, model=False)
    await _click(app, "offer", action="refund", data={"amount": 10})
    assert calls == [({"amount": 10}, False)]


async def test_action_key_inside_non_interactive_data_is_not_an_action(tmp_path):
    app, calls = _app(tmp_path, model=True)
    r = await _click(app, _fence({"ui": "json", "data": {"action": "refund", "data": {"amount": 1}}}), data={"amount": 1})
    assert r.status_code == 400 and calls == []


async def test_form_with_custom_action_does_not_also_accept_the_default(tmp_path):
    app = dyui.App("t", persist=False, data_dir=tmp_path)

    @app.on_message
    async def reply(msg, chat):
        yield ui.Form(ui.Field("name"), action="contact")

    r = await _click(app, "hi", action="form_submit")
    assert r.status_code == 400


async def test_allowed_hosts_blocks_rebinding(tmp_path, monkeypatch):
    monkeypatch.setenv("DYUI_ALLOWED_HOSTS", "localhost,127.0.0.1,::1")
    app = dyui.App("t", persist=False, data_dir=tmp_path)
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://t") as c:
        assert (await c.get("/api/config", headers={"host": "rebind.evil.example:8000"})).status_code == 421
        assert (await c.get("/api/config", headers={"host": "localhost:8000"})).status_code == 200
        assert (await c.get("/api/config", headers={"host": "[::1]:8000"})).status_code == 200


def test_remote_images_off_restricts_csp():
    from dyui.server import build_csp

    assert "img-src 'self' data: blob: https: http:" in build_csp()
    off = build_csp(remote_media=False)
    assert "img-src 'self' data: blob:;" in off and "https:" not in off.split("img-src", 1)[1].split(";", 1)[0]
