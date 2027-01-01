"""Numbers that come from your data. No API key needed: REPLIES stands in for the model.

The model writes where a number is (a dataset and its columns). Python reads the rows,
does the maths and draws the chart. Numbers the model types itself are refused.

Save as app.py, then run:  dyui run app.py
"""
import dyui

SALES = [
    {"month": "Jan", "region": "EU", "revenue": 41200, "cost": 30100},
    {"month": "Jan", "region": "US", "revenue": 58800, "cost": 40900},
    {"month": "Feb", "region": "EU", "revenue": 43900, "cost": 31000},
    {"month": "Feb", "region": "US", "revenue": 61400, "cost": 42300},
    {"month": "Mar", "region": "EU", "revenue": 47800, "cost": 32800},
    {"month": "Mar", "region": "US", "revenue": 66100, "cost": 44700},
]
# A value the model may want that isn't a column yet: work it out here.
ROWS = [{**row, "profit": row["revenue"] - row["cost"]} for row in SALES]

app = dyui.App(
    title="Sales",
    numbers="python",  # the app always supplies the numbers; "model" turns that off
    starters=["Profit by region", "A chart with typed numbers", "A column that isn't there"],
)

# What a model might write for each question.
REPLIES = {
    "Profit by region": """The US earned more every month.
```dyui
{"ui":"chart","kind":"bar","title":"Profit by region","data":"sales","x":"month","y":"profit","by":"region"}
{"ui":"stat","label":"Profit in March","data":"sales","value":"profit","op":"sum","where":{"month":"Mar"},"vs":{"month":"Feb"}}
```
""",
    "A chart with typed numbers": """Here is the revenue, typed from memory.
```dyui
{"ui":"chart","kind":"bar","labels":["Jan","Feb"],"series":[{"name":"Revenue","data":[99000,104000]}]}
```
""",
    "A column that isn't there": """Here is the margin.
```dyui
{"ui":"chart","kind":"bar","data":"sales","x":"month","y":"margin","op":"avg"}
```
""",
}


@app.on_message
async def reply(msg: dyui.Message, chat: dyui.Chat):
    chat.data.add("sales", ROWS, description="Monthly sales", units={"revenue": "$", "cost": "$", "profit": "$"})
    yield REPLIES.get(msg.text, "Pick one of the three starters.")
