"""The agent: an ordinary DyUI app. It knows nothing about the page it shows up in."""
import asyncio
import json
import os

import dyui
from dyui import ui

from data import INVOICES, find, remind

app = dyui.App(title="Billing assistant", description="Answers questions about your invoices.", persist=False)

MODEL = os.environ.get("DYUI_MODEL")  # e.g. openai/gpt-5.5; without it, a scripted stand-in answers
SYSTEM = """You help people with their invoices, inside a billing app they already use.
Show single invoices with invoice_card. Offer to send reminders with a buttons component whose
action is "remind" and whose data is {"ids": [...]}.
Invoices: """


@app.component
class InvoiceCard(dyui.Component):
    """One invoice. Use it when the answer is about a specific invoice."""

    native = True  # the billing app draws this one itself; render() is for everywhere else

    number: str
    customer: str
    amount: float
    days_late: int = 0

    examples = [{"number": "INV-1042", "customer": "Orchid Cafe", "amount": 1200, "days_late": 18}]

    def render(self):
        return ui.Card(self.customer, ui.Stat(self.number, f"${self.amount:,.0f}", delta=f"{self.days_late} days late"),
                       actions=[ui.Button("Open", action="open_invoice", data={"number": self.number})])


@app.on_message
async def reply(msg: dyui.Message, chat: dyui.Chat):
    if MODEL:
        looking_at = f"\nThe user is looking at: {json.dumps(msg.context)}"
        stream = dyui.llm.stream(MODEL, chat.history, system=SYSTEM + json.dumps(INVOICES) + looking_at, components=app.catalog)
    else:
        stream = scripted(msg)
    async for part in stream:
        yield part


# model=True: a model writes these buttons, so the ids are its choice. Check them like user input.
@app.on_action("remind", model=True)
async def send_reminders(action: dyui.Action, chat: dyui.Chat):
    ids = action.data.get("ids")
    late = [i for i in map(find, ids if isinstance(ids, list) else []) if i and i["days_late"] > 0]
    if not late:
        yield "None of those invoices is overdue."
        return
    names = ", ".join(i["customer"] for i in late)
    answer = await chat.ask(ui.Confirm(f"Remind {len(late)} customers?", text=names, confirm_label="Send"))
    if not answer.values.get("confirmed"):
        yield "Nothing was sent."
        return
    async with chat.step("Sending reminders", type="email"):
        for invoice in late:
            await asyncio.sleep(0.3)
            remind(invoice)
    yield ui.Callout(f"Reminded {names}.", level="success")


async def scripted(msg: dyui.Message):
    """Stands in for a model so the example runs without an API key: same text format, fixed answers."""
    late = [i for i in INVOICES if i["days_late"] > 0]
    invoice = find(msg.context.get("invoice")) or late[0]
    if "this" in msg.text.lower():
        card = {k: invoice[k] for k in ("number", "customer", "amount", "days_late")}
        text = f"This one is from **{invoice['customer']}**.\n```dyui\n" + json.dumps({"ui": "invoice_card", **card}) + "\n```\n"
    else:
        table = {"ui": "table", "columns": ["Invoice", "Customer", "Amount", "Days late"],
                 "rows": [[i["number"], i["customer"], i["amount"], i["days_late"]] for i in late]}
        chart = {"ui": "chart", "kind": "bar", "title": "Overdue by customer", "unit": "$",
                 "labels": [i["customer"] for i in late], "series": [{"name": "Overdue", "data": [i["amount"] for i in late]}]}
        buttons = {"ui": "buttons", "items": [{"label": "Remind them all", "action": "remind",
                                               "data": {"ids": [i["number"] for i in late]}, "style": "primary"}]}
        total = sum(i["amount"] for i in late)
        text = (f"**{len(late)} invoices** are overdue, ${total:,.0f} in all.\n```dyui\n"
                + "\n".join(map(json.dumps, (table, chart, buttons))) + "\n```\nThe oldest is the one to call about.")
    for i in range(0, len(text), 9):
        await asyncio.sleep(0.02)
        yield text[i:i + 9]
