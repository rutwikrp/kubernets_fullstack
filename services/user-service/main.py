from fastapi import FastAPI, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import logging
import uvicorn

app = FastAPI(title="User Service")

# --- Config ---
VALID_TOKEN = "fake-jwt-token"

USERS = [
    {"id": 1, "username": "rutwik", "email": "rut@gmail.com"},
    {"id": 2, "username": "ppp", "email": "pat@gmail.com"}
]

# --- Logging ---
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("user-service")

# --- Auth Dependency ---
bearer_scheme = HTTPBearer()

def verify_token(credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)):
    logger.info("Auth attempt")

    if credentials.credentials != VALID_TOKEN:
        logger.warning("Invalid token")
        raise HTTPException(status_code=401, detail="Invalid token")

    logger.info("Auth success")
    return True

# --- Routes ---
@app.get("/users")
def get_users(auth: bool = Depends(verify_token)):
    logger.info(f"Returning {len(USERS)} users")
    return USERS

@app.get("/health")
def health():
    return {"status": "ok"}


