import json
from pathlib import Path

from fastapi import FastAPI

app = FastAPI(title="Prairie Ridge Logistics API")
COMPANY_FILE = Path(__file__).parent / "company.json"


@app.get("/company")
def company():
    # Read the file on every request so your edits show up right away
    return json.loads(COMPANY_FILE.read_text(encoding="utf-8"))
