from fastapi import FastAPI

app = FastAPI(title="nbaAPI")
@app.get("/health")
def health():
    return {"status": "ok"}

