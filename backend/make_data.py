"""Creates 24 fake invoices, matching purchase orders, and an answer key."""
import json, random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

random.seed(7)
out = Path("data"); (out / "invoices").mkdir(parents=True, exist_ok=True)
items = [("Saline 500ml", 2.50), ("Nitrile Gloves", 8.75), ("Syringe 10ml", 0.40), ("Gauze Pads", 3.20)]
orders, answers = {}, {}
for i in range(1, 25):
    po, inv = f"PO-{1000+i}", f"INV-{i:03}"
    item, price = random.choice(items)
    qty = random.randrange(10, 100, 5)
    orders[po] = {"item": item, "quantity": qty, "unit_price": price}
    bq, bp, errors = qty, price, []
    if i % 4 == 0: bq += 10; errors = ["quantity"]
    if i % 6 == 0: bp = round(price * 1.2, 2); errors.append("unit_price")
    answers[inv] = {"po_number": po, "quantity": bq, "unit_price": bp, "errors": errors}
    text = (f"INVOICE {inv}\nSupplier: Example Pharma Supply\nPO Number: {po}\nItem: {item}\n"
            f"Quantity: {bq}\nUnit Price: {bp:.2f}\nTotal: {bq*bp:.2f}")
    img = Image.new("RGB", (800, 420), "white")
    ImageDraw.Draw(img).multiline_text((40, 40), text, fill="black",
        font=ImageFont.load_default(size=28), spacing=14)
    img.save(out / "invoices" / f"{inv}.png")
(out / "orders.json").write_text(json.dumps(orders, indent=2))
(out / "answers.json").write_text(json.dumps(answers, indent=2))
print("Created 24 invoices in data/")
