from fastapi import APIRouter, HTTPException, Depends, Request
from pydantic import BaseModel

router = APIRouter()

# Hardcoded credentials for MVP
VALID_USERNAME = "user"
VALID_PASSWORD = "password"
DUMMY_TOKEN = "dummy-token"

class LoginRequest(BaseModel):
    username: str
    password: str

class LoginResponse(BaseModel):
    token: str

def verify_token(request: Request):
    auth = request.headers.get("Authorization")
    if not auth or not auth.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Unauthorized")
    token = auth.split(" ", 1)[1]
    if token != DUMMY_TOKEN:
        raise HTTPException(status_code=401, detail="Invalid token")
    return True

@router.post("/login", response_model=LoginResponse)
async def login(payload: LoginRequest):
    if payload.username != VALID_USERNAME or payload.password != VALID_PASSWORD:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    # In a real app you'd issue a JWT. Here a static token suffices.
    return LoginResponse(token=DUMMY_TOKEN)

# Apply token verification to all subsequent routes via dependency
router.dependencies = [Depends(verify_token)]
