"""The billing app's data (a real app would have a database)."""
INVOICES = [
    {"number": "INV-1042", "customer": "Orchid Cafe", "amount": 1200, "days_late": 18, "reminded": False},
    {"number": "INV-1047", "customer": "Banyan Books", "amount": 430, "days_late": 6, "reminded": False},
    {"number": "INV-1051", "customer": "Tidal Studio", "amount": 2650, "days_late": 3, "reminded": False},
    {"number": "INV-1055", "customer": "Maple Clinic", "amount": 980, "days_late": 0, "reminded": False},
]


def find(number):
    return next((i for i in INVOICES if i["number"] == number), None)


def remind(invoice):
    invoice["reminded"] = True
