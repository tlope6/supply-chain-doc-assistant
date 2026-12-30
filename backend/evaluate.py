"""Scores OCR and mismatch detection against the answer key."""
import json
from PIL import Image
from invoice import read, check

orders = json.load(open("data/orders.json"))
answers = json.load(open("data/answers.json"))
right = total = caught = planted = false_alarms = 0
for inv, a in answers.items():
    f = read(Image.open(f"data/invoices/{inv}.png"))
    for key in ("po_number", "quantity", "unit_price"):
        total += 1; right += f[key] == a[key]
    flagged = bool(check(f, orders))
    if a["errors"]: planted += 1; caught += flagged
    elif flagged: false_alarms += 1
print(f"Fields read correctly: {right}/{total}")
print(f"Bad invoices caught: {caught}/{planted}")
print(f"False alarms: {false_alarms}")
