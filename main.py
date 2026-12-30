from fastapi import FastAPI, UploadFile
from PIL import Image
import pytesseract

app = FastAPI()

@app.post("/upload")
def upload(file: UploadFile):
    text = pytesseract.image_to_string(Image.open(file.file))
    return {"filename": file.filename, "text": text}