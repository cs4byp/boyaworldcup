from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI, APIRouter, HTTPException, Request, Response
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
from bson import ObjectId
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional
import bcrypt
import jwt
from datetime import datetime, timezone, timedelta
import secrets

ROOT_DIR = Path(__file__).parent

mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

app = FastAPI()
api_router = APIRouter(prefix="/api")

JWT_ALGORITHM = "HS256"

def get_jwt_secret() -> str:
    return os.environ["JWT_SECRET"]

def hash_password(password: str) -> str:
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode("utf-8"), salt)
    return hashed.decode("utf-8")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))

def create_access_token(user_id: str, email: str) -> str:
    payload = {"sub": user_id, "email": email, "exp": datetime.now(timezone.utc) + timedelta(minutes=15), "type": "access"}
    return jwt.encode(payload, get_jwt_secret(), algorithm=JWT_ALGORITHM)

def create_refresh_token(user_id: str) -> str:
    payload = {"sub": user_id, "exp": datetime.now(timezone.utc) + timedelta(days=7), "type": "refresh"}
    return jwt.encode(payload, get_jwt_secret(), algorithm=JWT_ALGORITHM)

async def get_current_user(request: Request) -> dict:
    token = request.cookies.get("access_token")
    if not token:
        auth_header = request.headers.get("Authorization", "")
        if auth_header.startswith("Bearer "):
            token = auth_header[7:]
    if not token:
        raise HTTPException(status_code=401, detail="Not authenticated")
    try:
        payload = jwt.decode(token, get_jwt_secret(), algorithms=[JWT_ALGORITHM])
        if payload.get("type") != "access":
            raise HTTPException(status_code=401, detail="Invalid token type")
        user = await db.users.find_one({"_id": ObjectId(payload["sub"])})
        if not user:
            raise HTTPException(status_code=401, detail="User not found")
        user["_id"] = str(user["_id"])
        user.pop("password_hash", None)
        return user
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")

class LoginRequest(BaseModel):
    email: str
    password: str

class UserResponse(BaseModel):
    id: str
    email: str
    name: str
    role: str

class FixtureCreate(BaseModel):
    stage: str
    date: str
    time: str
    home_team: str
    away_team: str
    group: Optional[str] = None
    stadium: Optional[str] = None
    status: str = "scheduled"

class FixtureResponse(BaseModel):
    id: str
    stage: str
    date: str
    time: str
    home_team: str
    away_team: str
    group: Optional[str] = None
    stadium: Optional[str] = None
    status: str
    home_score: Optional[int] = None
    away_score: Optional[int] = None

class ResultCreate(BaseModel):
    fixture_id: str
    home_score: int
    away_score: int

class StandingCreate(BaseModel):
    group: str
    team: str
    played: int = 0
    won: int = 0
    draw: int = 0
    lost: int = 0
    goals_for: int = 0
    goals_against: int = 0
    goal_diff: int = 0
    points: int = 0

class StandingResponse(BaseModel):
    id: str
    group: str
    team: str
    played: int
    won: int
    draw: int
    lost: int
    goals_for: int
    goals_against: int
    goal_diff: int
    points: int

class KnockoutCreate(BaseModel):
    round: str
    home_team: str
    away_team: str
    home_score: Optional[int] = None
    away_score: Optional[int] = None
    status: str = "scheduled"
    match_number: int

class KnockoutResponse(BaseModel):
    id: str
    round: str
    home_team: str
    away_team: str
    home_score: Optional[int] = None
    away_score: Optional[int] = None
    status: str
    match_number: int

@api_router.post("/auth/login")
async def login(request: LoginRequest, response: Response):
    email = request.email.lower()
    user = await db.users.find_one({"email": email})
    if not user or not verify_password(request.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    user_id = str(user["_id"])
    access_token = create_access_token(user_id, user["email"])
    refresh_token = create_refresh_token(user_id)
    
    response.set_cookie(key="access_token", value=access_token, httponly=True, secure=False, samesite="lax", max_age=900, path="/")
    response.set_cookie(key="refresh_token", value=refresh_token, httponly=True, secure=False, samesite="lax", max_age=604800, path="/")
    
    return {
        "id": user_id,
        "email": user["email"],
        "name": user["name"],
        "role": user["role"]
    }

@api_router.post("/auth/logout")
async def logout(response: Response):
    response.delete_cookie("access_token")
    response.delete_cookie("refresh_token")
    return {"message": "Logged out"}

@api_router.get("/auth/me")
async def get_me(request: Request):
    user = await get_current_user(request)
    return user

@api_router.get("/fixtures", response_model=List[FixtureResponse])
async def get_fixtures():
    fixtures = await db.fixtures.find({}, {"_id": 0}).to_list(1000)
    return fixtures

@api_router.post("/fixtures", response_model=FixtureResponse)
async def create_fixture(fixture: FixtureCreate, request: Request):
    user = await get_current_user(request)
    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Not authorized")
    
    # Validate date format (YYYY-MM-DD)
    try:
        from datetime import datetime as dt
        dt.strptime(fixture.date, "%Y-%m-%d")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD")
    
    # Validate time format (HH:MM)
    try:
        dt.strptime(fixture.time, "%H:%M")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid time format. Use HH:MM")
    
    fixture_dict = fixture.model_dump()
    fixture_dict["id"] = str(ObjectId())
    fixture_dict["home_score"] = None
    fixture_dict["away_score"] = None
    await db.fixtures.insert_one(fixture_dict)
    return fixture_dict

@api_router.put("/fixtures/{fixture_id}", response_model=FixtureResponse)
async def update_fixture(fixture_id: str, fixture: FixtureCreate, request: Request):
    user = await get_current_user(request)
    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Not authorized")
    
    # Validate date format (YYYY-MM-DD)
    try:
        from datetime import datetime as dt
        dt.strptime(fixture.date, "%Y-%m-%d")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD")
    
    # Validate time format (HH:MM)
    try:
        dt.strptime(fixture.time, "%H:%M")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid time format. Use HH:MM")
    
    fixture_dict = fixture.model_dump()
    result = await db.fixtures.update_one({"id": fixture_id}, {"$set": fixture_dict})
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Fixture not found")
    
    updated = await db.fixtures.find_one({"id": fixture_id}, {"_id": 0})
    return updated

@api_router.delete("/fixtures/{fixture_id}")
async def delete_fixture(fixture_id: str, request: Request):
    user = await get_current_user(request)
    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Not authorized")
    
    result = await db.fixtures.delete_one({"id": fixture_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Fixture not found")
    return {"message": "Fixture deleted"}

@api_router.post("/results")
async def create_result(result: ResultCreate, request: Request):
    user = await get_current_user(request)
    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Not authorized")
    
    if result.home_score < 0 or result.away_score < 0:
        raise HTTPException(status_code=400, detail="Scores cannot be negative")
    
    fixture = await db.fixtures.find_one({"id": result.fixture_id})
    if not fixture:
        raise HTTPException(status_code=404, detail="Fixture not found")
    
    await db.fixtures.update_one(
        {"id": result.fixture_id},
        {"$set": {"home_score": result.home_score, "away_score": result.away_score, "status": "finished"}}
    )
    
    return {"message": "Result saved"}

@api_router.get("/results", response_model=List[FixtureResponse])
async def get_results():
    results = await db.fixtures.find({"status": "finished"}, {"_id": 0}).to_list(1000)
    return results

@api_router.get("/standings", response_model=List[StandingResponse])
async def get_standings():
    standings = await db.standings.find({}, {"_id": 0}).to_list(1000)
    return standings

@api_router.post("/standings", response_model=StandingResponse)
async def create_standing(standing: StandingCreate, request: Request):
    user = await get_current_user(request)
    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Not authorized")
    
    standing_dict = standing.model_dump()
    standing_dict["id"] = str(ObjectId())
    await db.standings.insert_one(standing_dict)
    return standing_dict

@api_router.put("/standings/{standing_id}", response_model=StandingResponse)
async def update_standing(standing_id: str, standing: StandingCreate, request: Request):
    user = await get_current_user(request)
    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Not authorized")
    
    standing_dict = standing.model_dump()
    result = await db.standings.update_one({"id": standing_id}, {"$set": standing_dict})
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Standing not found")
    
    updated = await db.standings.find_one({"id": standing_id}, {"_id": 0})
    return updated

@api_router.delete("/standings/{standing_id}")
async def delete_standing(standing_id: str, request: Request):
    user = await get_current_user(request)
    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Not authorized")
    
    result = await db.standings.delete_one({"id": standing_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Standing not found")
    return {"message": "Standing deleted"}

@api_router.get("/knockout", response_model=List[KnockoutResponse])
async def get_knockout():
    knockout = await db.knockout.find({}, {"_id": 0}).sort("match_number", 1).to_list(1000)
    return knockout

@api_router.post("/knockout", response_model=KnockoutResponse)
async def create_knockout(knockout: KnockoutCreate, request: Request):
    user = await get_current_user(request)
    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Not authorized")
    
    knockout_dict = knockout.model_dump()
    knockout_dict["id"] = str(ObjectId())
    await db.knockout.insert_one(knockout_dict)
    return knockout_dict

@api_router.put("/knockout/{knockout_id}", response_model=KnockoutResponse)
async def update_knockout(knockout_id: str, knockout: KnockoutCreate, request: Request):
    user = await get_current_user(request)
    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Not authorized")
    
    knockout_dict = knockout.model_dump()
    result = await db.knockout.update_one({"id": knockout_id}, {"$set": knockout_dict})
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Knockout not found")
    
    updated = await db.knockout.find_one({"id": knockout_id}, {"_id": 0})
    return updated

@api_router.delete("/knockout/{knockout_id}")
async def delete_knockout(knockout_id: str, request: Request):
    user = await get_current_user(request)
    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Not authorized")
    
    result = await db.knockout.delete_one({"id": knockout_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Knockout not found")
    return {"message": "Knockout deleted"}

app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=[os.environ.get('FRONTEND_URL', 'http://localhost:3000')],
    allow_methods=["*"],
    allow_headers=["*"],
)

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

@app.on_event("startup")
async def startup_event():
    await db.users.create_index("email", unique=True)
    
    admin_email = os.environ.get("ADMIN_EMAIL", "admin@worldcup.com")
    admin_password = os.environ.get("ADMIN_PASSWORD", "worldcup2026admin")
    existing = await db.users.find_one({"email": admin_email})
    if existing is None:
        hashed = hash_password(admin_password)
        await db.users.insert_one({"email": admin_email, "password_hash": hashed, "name": "Admin", "role": "admin", "created_at": datetime.now(timezone.utc)})
        logger.info(f"Admin user created: {admin_email}")
    elif not verify_password(admin_password, existing["password_hash"]):
        await db.users.update_one({"email": admin_email}, {"$set": {"password_hash": hash_password(admin_password)}})
        logger.info(f"Admin password updated")
    
    Path("/app/memory").mkdir(exist_ok=True)
    with open("/app/memory/test_credentials.md", "w") as f:
        f.write("# Test Credentials\n\n")
        f.write("## Admin Account\n")
        f.write(f"- Email: {admin_email}\n")
        f.write(f"- Password: {admin_password}\n")
        f.write(f"- Role: admin\n\n")
        f.write("## Endpoints\n")
        f.write("- Login: POST /api/auth/login\n")
        f.write("- Logout: POST /api/auth/logout\n")
        f.write("- Get User: GET /api/auth/me\n")

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()