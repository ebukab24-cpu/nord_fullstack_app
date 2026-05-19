from fastapi import FastAPI, HTTPException, Header
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel, EmailStr
import os

# Crucial: This must be lowercase 'app' so Uvicorn can find it!
app = FastAPI(title="Nord Fullstack Core Demo")

# --- SIMULATED POSTGRES DATABASE ---
MOCK_POSTGRES_DB = {}

# --- JSON SCHEMAS ---
class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: str

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

# --- ENDPOINTS ---
@app.post("/api/users")
def create_user(user_in: UserCreate):
    if user_in.email in MOCK_POSTGRES_DB:
        raise HTTPException(status_code=400, detail="Email is already registered.")
    
    MOCK_POSTGRES_DB[user_in.email] = {
        "email": user_in.email,
        "password": user_in.password,
        "full_name": user_in.full_name
    }
    return {"status": "success", "message": f"User {user_in.email} saved to database."}

@app.post("/api/auth/login")
def login(login_in: LoginRequest):
    user = MOCK_POSTGRES_DB.get(login_in.email)
    if not user or user["password"] != login_in.password:
        raise HTTPException(status_code=401, detail="Invalid credentials.")
    
    mock_jwt_token = f"nord_secure_token_abc123_{user['email']}"
    return {
        "access_token": mock_jwt_token,
        "token_type": "bearer"
    }

@app.get("/api/users/me")
def get_me(authorization: str = Header(None)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Unauthorized: Token missing or format wrong.")
    
    token = authorization.split(" ")[1]
    email = token.replace("nord_secure_token_abc123_", "")
    
    user = MOCK_POSTGRES_DB.get(email)
    if not user:
        raise HTTPException(status_code=404, detail="User profile not found.")
    
    return {
        "email": user["email"],
        "full_name": user["full_name"],
        "role": "Nord Systems Engineer"
    }

# --- SERVE FRONTEND STATIC FILES ---
@app.get("/")
def serve_frontend():
    static_file_path = os.path.join(os.path.dirname(__file__), "static", "index.html")
    return FileResponse(static_file_path)