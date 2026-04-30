import os
from dotenv import load_dotenv
from fastapi import FastAPI, Request, HTTPException
import httpx
import logging
import uvicorn

load_dotenv()

# --- Logging ---
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("api-gateway")

# --- Service URLs ---
AUTH_URL = os.getenv("AUTH_SERVICE_URL")
USER_URL = os.getenv("USER_SERVICE_URL")

if not AUTH_URL or not USER_URL:
    logger.error("AUTH_SERVICE_URL or USER_SERVICE_URL not set")
    raise RuntimeError("Missing required environment variables")

app = FastAPI(title="API Gateway")

# --- Shared HTTP client (better than recreating per request) ---
client = httpx.AsyncClient(timeout=5.0)

# --- Routes ---
@app.post("/login")
async def login(request: Request):
    body = await request.json()
    logger.info("Forwarding /login request to auth-service")

    try:
        response = await client.post(f"{AUTH_URL}/login", json=body)
        return response.json(), response.status_code

    except httpx.ConnectError:
        logger.error("auth-service unreachable")
        raise HTTPException(status_code=503, detail="auth-service unavailable")

    except httpx.ReadTimeout:
        logger.error("auth-service timeout")
        raise HTTPException(status_code=504, detail="auth-service timeout")


@app.get("/users")
async def get_users(request: Request):
    auth_header = request.headers.get("Authorization")

    if not auth_header:
        logger.warning("Missing Authorization header")
        raise HTTPException(status_code=401, detail="Authorization header required")

    logger.info("Forwarding /users request to user-service")

    try:
        response = await client.get(
            f"{USER_URL}/users",
            headers={"Authorization": auth_header}
        )
        return response.json(), response.status_code

    except httpx.ConnectError:
        logger.error("user-service unreachable")
        raise HTTPException(status_code=503, detail="user-service unavailable")

    except httpx.ReadTimeout:
        logger.error("user-service timeout")
        raise HTTPException(status_code=504, detail="user-service timeout")


@app.get("/health")
def health():
    return {"status": "ok"}


# --- Run ---
if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000)