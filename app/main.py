from fastapi import FastAPI

app = FastAPI()

@app.get("/health") 
def health():
    return {"status": "ok"}

@app.get("/orders")
def get_orders():
    return []
