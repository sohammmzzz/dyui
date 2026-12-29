"""The DyUI protocol: messages, surfaces, the endpoint and its security rules."""
from __future__ import annotations

import asyncio
import json
from pathlib import Path

import httpx
import jsonschema
import pytest
from fastapi import FastAPI, Request

import dyui
from dyui import ui
from dyui.protocol import (
    ProtocolError, Renderer, Surface, encode_jsonl, encode_sse, manifest, message_schema, parse_request, wire_node,
)
from dyui.ui.registry import LLM_BUILTINS

ROOT = Path(__file__).resolve().parents[2]
CONVERSATION = Path(__file__).with_name("data") / "protocol_conversation.jsonl"
SCHEMA_FILE = ROOT / "docs" / "public" / "protocol" / "1.0" / "schema.json"
P = {"protocol": "1.0"}


def check(message: dict, side: str = "AgentMessage") -> dict:
    schema = {**message_schema(), "$ref": f"#/$defs/{side}"}
    jsonschema.Draft202012Validator(schema).validate(message)
    return message


def make_app(**kw) -> dyui.App:
    kw.setdefault("persist", False)
    return dyui.App(title="Test", **kw)


def client(app, base: str = "http://test", **headers) -> httpx.AsyncClient:
    return httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url=base, headers=headers)


async def post(c: httpx.AsyncClient, body: dict, url: str = "/", **headers) -> list[dict]:
    r = await c.post(url, json={**P, **body}, headers=headers)
    assert r.status_code == 200, r.text
    assert r.headers["content-type"].startswith("text/event-stream")
    out = [json.loads(f[6:]) for f in r.text.split("\n\n") if f.startswith("data: ")]
    return [check(m) for m in out]


def nodes(messages: list[dict], name: str) -> list[dict]:
    return [m["node"] for m in messages if m["type"] == "ui" and m["node"]["ui"] == name]


def thread_of(messages: list[dict]) -> str:
    return next(m["thread"] for m in messages if m["type"] == "thread")


# ===================================================================== messages
def test_every_builtin_example_crosses_the_wire_unchanged():
    for cls in LLM_BUILTINS:
        for example in cls.__dyui__.examples:
            node = cls.model_validate(example).to_node("x")
            sent = check({"type": "ui", "surface": "s", "node": wire_node(node)})["node"]
            assert (sent["ui"], sent["props"], sent.get("children")) == (node["ui"], node["props"], node.get("children"))


def test_html_never_crosses_even_nested():
    node = ui.Card("Report", ui.Tabs(ui.Tab("A", ui.Html(html="<script>alert(1)</script>")))).to_node()
    text = json.dumps(wire_node(node))
    assert "<script>" not in text and '"html"' not in text and "invalid" in text


@pytest.mark.parametrize("body,code", [
    ([], "invalid_request"),
    ({"type": "message", "text": "hi"}, "invalid_request"),
    ({"protocol": "2.0", "type": "message", "text": "hi"}, "unsupported_version"),
    ({**P, "type": "shutdown"}, "invalid_request"),
    ({**P, "type": "message", "text": "  "}, "invalid_request"),
    ({**P, "type": "message", "text": "hi", "thread": "../x"}, "invalid_request"),
    ({**P, "type": "message", "text": "hi", "context": []}, "invalid_request"),
    ({**P, "type": "message", "text": "hi", "renderer": {"components": "all"}}, "invalid_request"),
    ({**P, "type": "action", "surface": "s", "id": "c"}, "invalid_request"),
    ({**P, "type": "resume"}, "invalid_request"),
])
def test_bad_requests_are_refused(body, code):
    with pytest.raises(ProtocolError) as err:
        parse_request(body)
    assert err.value.code == code


def test_a_newer_minor_version_is_accepted():
    assert parse_request({"protocol": "1.7", "type": "message", "text": "hi", "new_field": 1}).text == "hi"


def test_encodings_are_one_message_per_event():
    messages = [{"type": "text", "surface": "s", "delta": "a\nb\r\u2028é"}, {"type": "text", "surface": "s", "delta": float("nan")}]
    sse = list(encode_sse(messages))
    assert all(e.startswith("data: ") and e.endswith("\n\n") and e.count("\n") == 2 for e in sse)
    assert json.loads(sse[0][6:]) == messages[0]
    assert json.loads(sse[1][6:])["delta"] is None
    assert [json.loads(line) for line in encode_jsonl(messages)][0] == messages[0]


# ===================================================================== surface
def _conversation() -> list[dict]:
    """What the web renderer's tests replay (tests/data/protocol_conversation.jsonl)."""
    s = Surface("answer")
    out = s.add(dyui.Reasoning("Two invoices are late."))
    fence = ('Two invoices are **overdue**.\n```dyui\n'
             '{"id":"late","ui":"table","columns":["Invoice","Amount"],"rows":[["INV-7",1200],["INV-9",430]]}\n'
             '{"id":"todo","ui":"buttons","items":[{"label":"Remind both","action":"remind","data":{"ids":[7,9]}}]}\n'
             '```\nShall I write to them?')
    for i in range(0, len(fence), 23):
        out += s.add(fence[i:i + 23])
    out += s.add(ui.Stat("Overdue", "$1,630", id="total"), ui.Callout("Draft", id="note"))
    out += s.patch("total", value="$1,630", delta="-2", trend="down")
    out += s.remove("note")
    out += s.done()
    _, answered = s.action({**P, "type": "action", "surface": "answer", "id": "todo", "action": "remind",
                            "label": "Remind both", "data": {"ids": [7, 9]}})
    out += answered
    gone = Surface("scratch")
    return out + gone.add("temporary") + gone.delete()


def test_shared_conversation_is_current(monkeypatch):
    monkeypatch.setattr("time.monotonic", lambda: 0.0)  # previews are also throttled by the clock
    messages = [check(m) for m in _conversation()]
    text = "".join(encode_jsonl(messages))
    if not CONVERSATION.exists():  # pragma: no cover - regenerating
        CONVERSATION.write_text(text, encoding="utf-8")
    assert CONVERSATION.read_text(encoding="utf-8") == text, "delete the file and run again to regenerate it"


def test_surface_streams_partial_components_with_one_id():
    s = Surface("s")
    seen = []
    for ch in '```dyui\n{"ui":"stat","label":"Users","value":12}\n```\n':
        seen += s.add(ch)
    seen += s.done()
    stats = nodes(seen, "stat")
    assert len({n["id"] for n in stats}) == 1
    assert stats[0]["status"] == "streaming" and stats[-1]["status"] == "done"
    assert stats[-1]["props"]["value"] == 12 and stats[-1]["origin"] == "model"


def test_patch_checks_props_and_keeps_the_server_copy_in_step():
    s = Surface("s")
    s.add(ui.Stat("Users", 1, id="u", delta="+1"))
    assert s.dump()["parts"][0]["node"]["props"]["trend"] == "up"
    assert s.patch("u", value=2, delta="-1")[0]["props"] == {"value": 2, "delta": "-1", "trend": "down"}
    cleared = {"value": 2, "delta": None, "trend": None}
    assert s.patch("u", value=2, delta=None) == [{"type": "patch", "surface": "s", "id": "u", "props": cleared}]
    assert s.dump()["parts"][0]["node"]["props"] == {"label": "Users", "value": 2}
    for bad in ({"nope": 1}, {"label": None}, {"trend": "sideways-ish"}):
        with pytest.raises(ProtocolError):
            s.patch("u", **bad)
    with pytest.raises(ProtocolError) as err:
        s.patch("missing", value=1)
    assert err.value.status == 404
    assert s.dump()["parts"][0]["node"]["props"] == {"label": "Users", "value": 2}


def test_surface_action_uses_the_servers_data_once_and_survives_storage():
    s = Surface("s")
    s.add(ui.Buttons(ui.Button("Pay", action="pay", data={"amount": 5}), id="b"))
    s = Surface.load(json.loads(json.dumps(s.dump())))
    base = {**P, "type": "action", "surface": "s", "id": "b"}
    with pytest.raises(ProtocolError):
        s.action({**base, "action": "refund"})
    with pytest.raises(ProtocolError):
        s.action({**base, "surface": "other", "action": "pay"})
    action, messages = s.action({**base, "action": "pay", "data": {"amount": 99999}})
    assert action.data == {"amount": 5} and action.from_model is False
    assert messages[0]["node"]["resolved"] == {"label": "pay", "values": {}}
    with pytest.raises(ProtocolError) as err:
        s.action({**base, "action": "pay"})
    assert err.value.code == "already_answered"


def test_surface_respects_what_the_app_can_draw():
    s = Surface("s", renderer=Renderer(components=frozenset({"stat"})))
    assert s.catalog.names == ["stat"]
    out = s.add('```dyui\n{"ui":"table","columns":["a"],"rows":[]}\n```\n') + s.done()
    assert not nodes(out, "table") and nodes(out, "invalid")


def test_schema_file_is_current():
    text = json.dumps(message_schema(), indent=2) + "\n"
    if not SCHEMA_FILE.exists():  # pragma: no cover - regenerating
        SCHEMA_FILE.parent.mkdir(parents=True, exist_ok=True)
        SCHEMA_FILE.write_text(text, encoding="utf-8")
    assert SCHEMA_FILE.read_text(encoding="utf-8") == text, "delete the file and run again to regenerate it"
    jsonschema.Draft202012Validator.check_schema(message_schema())


# ===================================================================== endpoint
def sample(**kw) -> dyui.App:
    app = make_app(**kw)

    @app.component
    class Flight(dyui.Component):
        """A bookable flight option."""

        native = True
        airline: str
        price: float
        image: str | None = None

        def render(self):
            return ui.Card(self.airline, ui.Stat("Price", self.price),
                           actions=[ui.Button("Book", action="book", data={"airline": self.airline})])

    @app.component
    class Secretive(dyui.Component):
        """Has a prop its render() doesn't show."""

        title: str
        margin: float = 0

        def render(self):
            return ui.Card(self.title)

    @app.on_message
    async def reply(msg, chat):
        if msg.text == "flight":
            yield Flight(airline="TAP", price=189, id="f1")
        elif msg.text == "nested":
            yield ui.Grid(Flight(airline="TAP", price=189), Flight(airline="KLM", price=99))
        elif msg.text == "model flight":
            yield '```dyui\n{"ui":"flight","airline":"TAP","price":189,"image":"javascript:alert(1)"}\n```\n'
        elif msg.text == "secret":
            yield Secretive(title="Q3", margin=0.42)
        elif msg.text == "think":
            for i in range(200):
                yield dyui.Reasoning(f"step {i}. ")
            yield "Done."
        elif msg.text == "steps":
            async with chat.step("Searching", type="search") as step:
                step.output = {"n": 1}
            yield "Found one."
        elif msg.text == "ask":
            action = await chat.ask(ui.Confirm("Sure?", id="q"), timeout=5)
            yield f"confirmed={action.values['confirmed']}"
        elif msg.text == "boom":
            raise RuntimeError("secret path /etc/x")
        elif msg.text == "catalog":
            yield ",".join(app.catalog.names)
        elif msg.action:
            yield f"model action {msg.action.name}"
        else:
            yield f"You said {msg.text} on {msg.context.get('page')}"

    @app.on_action("book")
    async def book(action, chat):
        yield f"Booked {action.data['airline']}"

    return app


async def test_message_streams_and_the_thread_continues():
    async with client(sample().endpoint()) as c:
        first = await post(c, {"type": "message", "text": "hi", "context": {"page": "/invoices"}})
        assert [m["type"] for m in first][:3] == ["thread", "open", "text"]
        assert first[1]["role"] == "user"
        assert "You said hi on /invoices" in "".join(m["delta"] for m in first if m["type"] == "text")
        assert first[-1]["type"] in ("done", "thread")
        thread = thread_of(first)
        again = await post(c, {"type": "message", "text": "more", "thread": thread})
        assert not [m for m in again if m["type"] == "thread" and m["thread"] != thread]
        replay = await post(c, {"type": "resume", "thread": thread})
        opened = [m for m in replay if m["type"] == "open"]
        assert [m["role"] for m in opened] == ["user", "assistant", "user", "assistant"]
        assert {m["surface"] for m in opened} >= {m["surface"] for m in first + again if m["type"] == "open"}


async def test_native_components_need_both_sides_to_agree():
    async with client(sample().endpoint()) as c:
        plain = await post(c, {"type": "message", "text": "flight"})
        assert nodes(plain, "card") and "native" not in json.dumps(plain)
        native = await post(c, {"type": "message", "text": "flight", "renderer": {"native": ["flight", "secretive"]}})
        node = nodes(native, "flight")[0]
        assert node["native"] is True and node["props"] == {"airline": "TAP", "price": 189.0}
        assert node["actions"] == [{"id": "f1", "action": "book", "data": {"airline": "TAP"}}]
        # not `native = True`: asking for it changes nothing, and the hidden prop stays on the server
        secret = await post(c, {"type": "message", "text": "secret", "renderer": {"native": ["secretive"]}})
        assert nodes(secret, "card") and "margin" not in json.dumps(secret)


async def test_nested_and_model_written_native_components():
    async with client(sample().endpoint()) as c:
        caps = {"renderer": {"native": ["flight"]}}
        nested = await post(c, {"type": "message", "text": "nested", **caps})
        children = nodes(nested, "grid")[-1]["children"]
        assert [n["props"]["airline"] for n in children] == ["TAP", "KLM"] and all(n["native"] for n in children)
        model = await post(c, {"type": "message", "text": "model flight", **caps})
        assert "javascript:" not in json.dumps(model)
        last = nodes(model, "flight")[-1]
        assert last["origin"] == "model" and last["props"]["airline"] == "TAP"


async def test_action_round_trip_and_native_answer_stays_native():
    async with client(sample().endpoint()) as c:
        caps = {"renderer": {"native": ["flight"]}}
        sent = await post(c, {"type": "message", "text": "flight", **caps})
        node = nodes(sent, "flight")[0]
        surface = [m for m in sent if m["type"] == "open"][-1]["surface"]
        act = {"type": "action", "thread": thread_of(sent), "surface": surface, "id": node["id"], "action": "book", **caps}
        forged = await c.post("/", json={**P, **act, "action": "refund"})
        assert forged.status_code == 400 and forged.json()["code"] == "unknown_action"
        got = await post(c, {**act, "label": "Book", "data": {"airline": "EVIL"}})
        assert "Booked TAP" in "".join(m["delta"] for m in got if m["type"] == "text")
        answered = nodes(got, "flight")[0]
        assert got[0]["surface"] == surface and answered["resolved"]["label"] == "Book"
        twice = await c.post("/", json={**P, **act})
        assert twice.status_code == 409 and twice.json()["code"] == "already_answered"


async def test_model_written_actions_still_need_opt_in():
    app = make_app()
    ran = []

    @app.on_message
    async def reply(msg, chat):
        yield "went to on_message" if msg.action else '```dyui\n{"id":"b","ui":"buttons","items":[{"label":"x","action":"refund"}]}\n```\n'

    @app.on_action("refund")
    async def refund(action, chat):
        ran.append(action)

    async with client(app.endpoint()) as c:
        sent = await post(c, {"type": "message", "text": "hi"})
        surface = [m for m in sent if m["type"] == "open"][-1]["surface"]
        got = await post(c, {"type": "action", "thread": thread_of(sent), "surface": surface, "id": "b", "action": "refund"})
    assert not ran and "went to on_message" in json.dumps(got)


async def test_ask_waits_for_an_action_sent_beside_the_open_stream():
    app = sample()
    async with client(app.endpoint()) as c:
        thread = thread_of(await post(c, {"type": "message", "text": "hi"}))
        waiting = asyncio.create_task(post(c, {"type": "message", "text": "ask", "thread": thread}))
        while not app._pending:
            await asyncio.sleep(0.01)
        surface = next(iter(app._pending.values()))[1].message["id"]
        answer = await post(c, {"type": "action", "thread": thread, "surface": surface, "id": "q", "action": "confirm",
                                "values": {"confirmed": True}})
        assert answer == []
        got = await waiting
    assert nodes(got, "confirm")[-1]["resolved"]["values"] == {"confirmed": True}
    assert "confirmed=True" in json.dumps(got)


async def test_reasoning_steps_and_errors():
    async with client(sample().endpoint()) as c:
        think = nodes(await post(c, {"type": "message", "text": "think"}), "reasoning")
        assert len({n["id"] for n in think}) == 1 and len(think) < 25
        assert think[-1]["status"] == "done" and think[-1]["props"]["text"].endswith("step 199. ")
        steps = nodes(await post(c, {"type": "message", "text": "steps"}), "step")
        assert steps[-1]["props"]["status"] == "done" and steps[-1]["props"]["output"] == {"n": 1}
        boom = await post(c, {"type": "message", "text": "boom"})
        assert [m for m in boom if m["type"] == "error"] and "/etc/x" not in json.dumps(boom)


async def test_the_catalog_follows_the_renderer():
    async with client(sample().endpoint()) as c:
        got = await post(c, {"type": "message", "text": "catalog", "renderer": {"components": ["stat", "table"]}})
        assert "table,stat,flight,secretive" in json.dumps(got)
        everything = await post(c, {"type": "message", "text": "catalog"})
        assert "carousel" in json.dumps(everything)


async def test_manifest_describes_the_agent():
    async with client(sample(description="Books flights").endpoint()) as c:
        body = (await c.get("/")).json()
    assert body["protocol"] == "1.0" and body["title"] == "Test" and body["catalog"]["id"] == "dyui/1"
    flight = body["catalog"]["components"]["flight"]
    assert flight["native"] is True and flight["props"]["required"] == ["airline", "price"]
    assert set(manifest()["catalog"]["components"]) == {c.__dyui__.name for c in LLM_BUILTINS}


# ----------------------------------------------------------------- existing server
def host_server(app: dyui.App, **kw) -> FastAPI:
    server = FastAPI()

    @server.get("/api/invoices")
    async def invoices():
        return [{"id": 7}]

    server.mount("/agent", app.endpoint(user=lambda r: r.headers.get("x-user"), **kw))
    return server


async def test_mounted_in_an_existing_server_with_its_own_users():
    async with client(host_server(sample())) as c:
        assert (await c.get("/api/invoices")).json() == [{"id": 7}]
        assert (await c.post("/agent/", json={**P, "type": "message", "text": "hi"})).status_code == 401
        assert (await c.get("/agent/")).status_code == 401
        r = await c.post("/agent/", json={**P, "type": "message", "text": "hi"}, headers={"x-user": "ann"})
        assert "set-cookie" not in r.headers
        mine = await post(c, {"type": "message", "text": "hi"}, "/agent/", **{"x-user": "ann"})
        for body in ({"type": "message", "text": "x"}, {"type": "resume"}):
            theirs = await c.post("/agent/", json={**P, **body, "thread": thread_of(mine)}, headers={"x-user": "bob"})
            assert theirs.status_code == 404


async def test_the_apps_own_page_cannot_impersonate_a_host_user():
    app = sample()
    async with client(host_server(app)) as c:
        thread = thread_of(await post(c, {"type": "message", "text": "hi"}, "/agent/", **{"x-user": "ann"}))
    for uid in ("ann", "app:ann"):
        async with client(app) as page:
            page.cookies.set("dyui_uid", uid)
            assert (await page.get("/api/threads")).json() == {"threads": []}
            assert (await page.get(f"/api/threads/{thread}")).status_code == 404


async def test_user_must_be_an_id_not_true():
    async with client(make_app().endpoint(user=lambda r: True)) as c:
        with pytest.raises(TypeError, match="user's id"):
            await c.get("/")


async def test_only_listed_origins_may_connect():
    message = {**P, "type": "message", "text": "hi"}
    async with client(sample().endpoint(origins=["https://app.example.com"])) as c:
        ok = {"origin": "https://app.example.com", "sec-fetch-site": "cross-site"}
        preflight = await c.options("/", headers={**ok, "access-control-request-headers": "authorization, content-type"})
        assert preflight.status_code == 204
        assert preflight.headers["access-control-allow-origin"] == ok["origin"]
        assert "authorization" in preflight.headers["access-control-allow-headers"]
        r = await c.post("/", json=message, headers=ok)
        assert r.status_code == 200 and r.headers["access-control-allow-origin"] == ok["origin"]
        assert (await c.post("/", content="{}", headers={**ok, "content-type": "text/plain"})).status_code == 415
        for origin in ("https://evil.example", "https://app.example.com.evil.example", "null"):
            bad = {"origin": origin, "sec-fetch-site": "cross-site"}
            r = await c.post("/", json=message, headers=bad)
            assert r.status_code == 403 and "access-control-allow-origin" not in r.headers
            assert (await c.options("/", headers=bad)).status_code == 403
        # its own origin always works, and so does another server
        assert (await c.post("/", json=message, headers={"origin": "http://test", "sec-fetch-site": "same-origin"})).status_code == 200
        assert (await c.post("/", json=message)).status_code == 200
    for bad_list in ("https://x.com", ["*"], ["https://*.x.com"], ["x.com"]):
        with pytest.raises((TypeError, ValueError)):
            sample().endpoint(origins=bad_list)


async def test_app_protocol_option_serves_it_and_is_off_by_default(monkeypatch):
    message = {**P, "type": "message", "text": "hi"}
    async with client(sample()) as c:
        assert (await c.post("/api/protocol/", json=message)).status_code == 404
    async with client(sample(protocol=["http://localhost:5173"])) as c:
        r = await c.post("/api/protocol/", json=message, headers={"origin": "http://localhost:5173", "sec-fetch-site": "same-site"})
        assert r.status_code == 200 and '"type":"open"' in r.text
        # the page's own API keeps its rules
        r = await c.post("/api/chat", json={"message": {"text": "hi"}}, headers={"origin": "http://localhost:5173", "sec-fetch-site": "same-site"})
        assert r.status_code == 403
        monkeypatch.setenv("DYUI_ALLOWED_HOSTS", "localhost")
        assert (await c.post("/api/protocol/", json=message)).status_code == 421


async def test_app_protocol_under_a_prefix():
    outer = FastAPI()
    outer.mount("/bots/ops", sample(protocol=True))
    async with client(outer) as c:
        assert (await c.get("/bots/ops/api/protocol/")).json()["title"] == "Test"
        assert (await c.get("/bots/ops/api/config")).json()["title"] == "Test"


async def test_password_apps_stay_locked():
    async with client(sample(password="hunter2", protocol=True)) as c:
        assert (await c.post("/api/protocol/", json={**P, "type": "message", "text": "hi"})).status_code == 401
        await c.post("/api/login", json={"password": "hunter2"})
        assert (await c.post("/api/protocol/", json={**P, "type": "message", "text": "hi"})).status_code == 200


async def test_large_and_broken_bodies():
    async with client(sample().endpoint()) as c:
        big = await c.post("/", json={**P, "type": "message", "text": "x" * 1_100_000})
        assert big.status_code == 413
        assert (await c.post("/", content="{", headers={"content-type": "application/json"})).status_code == 400
        deep = '{"protocol":"1.0","type":"message","text":"x","context":' + '{"a":' * 5000 + "1" + "}" * 5001
        assert (await c.post("/", content=deep, headers={"content-type": "application/json"})).status_code == 400


# ----------------------------------------------------------------- DyUI's own page
async def test_raw_native_props_never_reach_dyuis_own_page():
    app = sample()
    async with client(app) as c:
        r = await c.post("/api/chat", json={"message": {"text": "flight"}})
        assert "__component__" in r.text and "__native__" not in r.text
        r = await c.post("/api/chat", json={"message": {"text": "nested"}})
        assert "__native__" not in r.text
        for t in (await c.get("/api/threads")).json()["threads"]:
            assert "__native__" not in (await c.get(f"/api/threads/{t['id']}")).text


async def test_a_user_id_function_can_be_async_and_read_the_request():
    async def user(request: Request):
        await asyncio.sleep(0)
        return request.headers.get("authorization", "").removeprefix("Bearer ") or None

    async with client(sample().endpoint(user=user)) as c:
        assert await post(c, {"type": "message", "text": "hi"}, authorization="Bearer t1")
        assert (await c.post("/", json={**P, "type": "message", "text": "hi"})).status_code == 401


# --------------------------------------------------------------------- CLI
def test_renderer_command_copies_the_file_and_its_types(tmp_path, monkeypatch, capsys):
    from dyui import cli

    package = tmp_path / "dyui"
    (package / "_static" / "embed").mkdir(parents=True)
    monkeypatch.setattr(cli, "__file__", str(package / "cli.py"))
    assert cli.main(["renderer", str(tmp_path / "out")]) == 1  # nothing built
    assert "npm run build:py" in capsys.readouterr().err
    for name in ("dyui.js", "dyui.d.ts"):
        (package / "_static" / "embed" / name).write_text(name)
    assert cli.main(["renderer", str(tmp_path / "out" / "vendor")]) == 0
    assert (tmp_path / "out" / "vendor" / "dyui.js").read_text() == "dyui.js"
    assert (tmp_path / "out" / "vendor" / "dyui.d.ts").is_file()


def test_the_documented_backend_without_an_app():
    """The "Any backend" fragment of the existing-app page."""
    req = parse_request({"type": "message", "protocol": "1.0", "text": "hi", "renderer": {"components": ["stat"]}})
    surface = Surface(renderer=req.renderer)
    assert "stat(" in surface.catalog.prompt() and "table(" not in surface.catalog.prompt()
    events = [e for chunk in ("Late:\n```dyui\n", '{"ui":"stat","label":"A","value":1}\n', "```\n")
              for e in encode_sse(surface.add(chunk))]
    events += encode_sse(surface.add(ui.Stat("Overdue", "$4,280")) + surface.done())
    kinds = [json.loads(e.removeprefix("data: "))["type"] for e in events]
    assert kinds[0] == "open" and kinds[-1] == "done" and "ui" in kinds
