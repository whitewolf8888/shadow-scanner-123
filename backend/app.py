from fastapi import FastAPI
from pydantic import BaseModel
import uvicorn

app = FastAPI(title="Shadow Scanner", version="2.0")

class ScanRequest(BaseModel):
    target: str

@app.get("/")
def root():
    return {"message": "Shadow Scanner API is running"}

@app.get("/health")
def health():
    return {"status": "healthy"}

@app.post("/scan")
def scan(request: ScanRequest):
    return {
        "target": request.target,
        "shadow_score": 450,
        "risk_level": "MEDIUM",
        "message": "Scan completed"
    }

if __name__ == "__main__":
    print("🚀 Starting server...")
    uvicorn.run(app, host="0.0.0.0", port=8000)
