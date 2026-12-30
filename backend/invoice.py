"""OCR, field extraction and mismatch checks."""
import re
import pytesseract

PATTERNS = {
    "invoice_number": r"INVOICE\s+(INV-\d+)",
    "po_number": r"PO Number:\s*(PO-\d+)",
    "quantity": r"Quantity:\s*(\d+)",
    "unit_price": r"Unit Price:\s*(\d+\.\d{2})",
}

def read(image):
    text = pytesseract.image_to_string(image)
    fields = {}
    for name, pattern in PATTERNS.items():
        m = re.search(pattern, text, re.I)
        fields[name] = m.group(1) if m else None
    if fields["quantity"]: fields["quantity"] = int(fields["quantity"])
    if fields["unit_price"]: fields["unit_price"] = float(fields["unit_price"])
    return fields

def check(fields, orders):
    missing = [k for k, v in fields.items() if v is None]
    if missing:
        return ["Could not read: " + ", ".join(missing)]
    order = orders.get(fields["po_number"])
    if not order:
        return [f"No purchase order found for {fields['po_number']}"]
    flags = []
    if fields["quantity"] != order["quantity"]:
        flags.append(f"Billed {fields['quantity']} units, ordered {order['quantity']}")
    if abs(fields["unit_price"] - order["unit_price"]) > 0.001:
        flags.append(f"Billed ${fields['unit_price']:.2f} each, agreed ${order['unit_price']:.2f}")
    return flags
