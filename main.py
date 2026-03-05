from fastapi import FastAPI, UploadFile, File
import fitz  # PyMuPDF

app = FastAPI()

@app.get("/")
def health():
    return {"status": "scanner running"}

@app.post("/analyze")
async def analyze(file: UploadFile = File(...)):

    contents = await file.read()

    # open PDF
    pdf = fitz.open(stream=contents, filetype="pdf")

    page_count = len(pdf)

    text = ""

    for page in pdf:
        text += page.get_text()

    # very simple risk scan
    keywords = [
        "personal guarantee",
        "continuing guarantee",
        "indemnify",
        "joint and several",
        "surety",
        "co-signer"
    ]

    findings = []

    for word in keywords:
        if word.lower() in text.lower():
            findings.append(word)

    risk_level = "low"

    if len(findings) >= 1:
        risk_level = "medium"

    if len(findings) >= 3:
        risk_level = "high"

    return {
        "pages": page_count,
        "risk_level": risk_level,
        "keywords_found": findings
    }