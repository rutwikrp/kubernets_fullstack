from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn

app = FastAPI(title="Auth Service")


VALID_USERNAME = "admin"
VALID_PASSWORD = "secret123"

class LoginRequest(BaseModel):
    username: str
    password: str

@app.post("/login")
def login(payload: LoginRequest):
    if payload.username== VALID_USERNAME and payload.password== VALID_PASSWORD:
        return {"message": "Login Successful"}
    raise HTTPException(status_code=401, detail="Invalid credentials")

@app.get("/health")
def get_health():
    return { "status": "ok"}

if __name__=="__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8001, reload=True)