from PIL import Image, ImageDraw, ImageFont

img = Image.new("RGB", (800, 400), "white")
text = """INVOICE INV-001
Supplier: Example Pharma Supply
PO Number: PO-1001
Item: Saline 500ml
Quantity: 40
Unit Price: 2.50
Total: 100.00"""
ImageDraw.Draw(img).multiline_text(
    (40, 40), text, fill="black",
    font=ImageFont.load_default(size=28), spacing=14)
img.save("sample_invoice.png")