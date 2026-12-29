import { connect } from "/agent/dyui.js";

const rows = document.querySelector("#rows");
let selected = null;

async function refresh() {
  const invoices = await (await fetch("/api/invoices")).json();
  rows.replaceChildren(...invoices.map((invoice) => {
    const tr = document.createElement("tr");
    const status = invoice.reminded ? "Reminded" : invoice.days_late ? `${invoice.days_late} days late` : "On time";
    for (const [text, cls] of [[invoice.number], [invoice.customer], [`$${invoice.amount.toLocaleString("en-US")}`, "n"],
      [status, invoice.days_late && !invoice.reminded ? "late" : ""]]) {
      const td = tr.insertCell();
      td.textContent = text;
      if (cls) td.className = cls;
    }
    tr.dataset.number = invoice.number;
    tr.classList.toggle("selected", invoice.number === selected);
    tr.onclick = () => select(invoice.number);
    return tr;
  }));
}

function select(number) {
  selected = number;
  for (const tr of rows.rows) tr.classList.toggle("selected", tr.dataset.number === number);
}

/** The app's own card, drawn with its own styles. The props come from an agent: text only. */
function invoiceCard(element, { props }) {
  const card = document.createElement("div");
  card.className = "ticket";
  const title = document.createElement("h3");
  title.textContent = props.customer;
  const detail = document.createElement("p");
  detail.textContent = `${props.number} · $${Number(props.amount).toLocaleString("en-US")} · ${props.days_late} days late`;
  const open = document.createElement("button");
  open.textContent = "Show in list";
  open.onclick = () => select(props.number);
  card.append(title, detail, open);
  element.append(card);
}

const agent = connect("/agent", {
  target: document.querySelector("#answers"),
  components: { invoice_card: invoiceCard },
  context: () => ({ page: "invoices", invoice: selected }),
});
agent.on("busy", (busy) => busy || refresh()); // the agent may have changed something

document.querySelector("#ask").onsubmit = (event) => {
  event.preventDefault();
  const input = event.target.q;
  if (input.value.trim()) agent.send(input.value);
  input.value = "";
};
for (const button of document.querySelectorAll("[data-ask]")) button.onclick = () => agent.send(button.dataset.ask);

refresh();
