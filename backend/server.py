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

ROOT_DIR = Path(__file__).parent

mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

app = FastAPI()
api_router = APIRouter(prefix="/api")

JWT_ALGORITHM = "HS256"

GROUP_TYPES = ["Grup A", "Grup B", "Grup C", "Grup D", "Grup E", "Grup F", "Grup G", "Grup H", "Grup I", "Grup J", "Grup K", "Grup L"]
KNOCKOUT_TYPES = ["32 Besar", "16 Besar", "Perempat Final", "Semi Final", "Perebutan Juara 3", "Final"]
KNOCKOUT_ORDER = {t: i for i, t in enumerate(KNOCKOUT_TYPES)}

def get_jwt_secret() -> str:
    return os.environ["JWT_SECRET"]

def hash_password(password: str) -> str:
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode("utf-8"), salt)
    return hashed.decode("utf-8")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))

def create_access_token(user_id: str, email: str) -> str:
    payload = {"sub": user_id, "email": email, "exp": datetime.now(timezone.utc) + timedelta(minutes=60), "type": "access"}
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

class FixtureCreate(BaseModel):
    match_type: str
    date: str
    time: str
    home_team: str
    away_team: str
    stadium: Optional[str] = None
    status: str = "scheduled"

class FixtureResponse(BaseModel):
    id: str
    match_type: str
    date: str
    time: str
    home_team: str
    away_team: str
    stadium: Optional[str] = None
    status: str
    home_score: Optional[int] = None
    away_score: Optional[int] = None

class ResultCreate(BaseModel):
    fixture_id: str
    home_score: int
    away_score: int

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

class KnockoutResponse(BaseModel):
    id: str
    round: str
    home_team: str
    away_team: str
    home_score: Optional[int] = None
    away_score: Optional[int] = None
    status: str
    match_number: int


async def recalculate_group_standings(group_letter: str):
    """Recalculate standings for a specific group based on all finished matches.
    Preserves all teams in the group (including ones that haven't played yet) — they appear with 0 stats.
    """
    match_type = f"Grup {group_letter}"
    
    # Collect ALL teams in the group from BOTH existing standings and any group fixture
    teams = set()
    existing_standings = await db.standings.find({"group": group_letter}).to_list(1000)
    for s in existing_standings:
        teams.add(s["team"])
    all_group_fixtures = await db.fixtures.find({"match_type": match_type}).to_list(1000)
    for f in all_group_fixtures:
        teams.add(f["home_team"])
        teams.add(f["away_team"])
    
    standings_data = {team: {
        "played": 0, "won": 0, "draw": 0, "lost": 0,
        "goals_for": 0, "goals_against": 0, "goal_diff": 0, "points": 0
    } for team in teams}
    
    finished_matches = [f for f in all_group_fixtures if f.get("status") == "finished" and f.get("home_score") is not None]
    for m in finished_matches:
        ht, at = m["home_team"], m["away_team"]
        hs, ascore = m["home_score"], m["away_score"]
        
        standings_data[ht]["played"] += 1
        standings_data[at]["played"] += 1
        standings_data[ht]["goals_for"] += hs
        standings_data[ht]["goals_against"] += ascore
        standings_data[at]["goals_for"] += ascore
        standings_data[at]["goals_against"] += hs
        
        if hs > ascore:
            standings_data[ht]["won"] += 1
            standings_data[ht]["points"] += 3
            standings_data[at]["lost"] += 1
        elif hs < ascore:
            standings_data[at]["won"] += 1
            standings_data[at]["points"] += 3
            standings_data[ht]["lost"] += 1
        else:
            standings_data[ht]["draw"] += 1
            standings_data[ht]["points"] += 1
            standings_data[at]["draw"] += 1
            standings_data[at]["points"] += 1
    
    for d in standings_data.values():
        d["goal_diff"] = d["goals_for"] - d["goals_against"]
    
    await db.standings.delete_many({"group": group_letter})
    
    for team, data in standings_data.items():
        doc = {"id": str(ObjectId()), "group": group_letter, "team": team, **data}
        await db.standings.insert_one(doc)


@api_router.post("/auth/login")
async def login(request: LoginRequest, response: Response):
    email = request.email.lower()
    user = await db.users.find_one({"email": email})
    if not user or not verify_password(request.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Email atau password salah")
    
    user_id = str(user["_id"])
    access_token = create_access_token(user_id, user["email"])
    refresh_token = create_refresh_token(user_id)
    
    response.set_cookie(key="access_token", value=access_token, httponly=True, secure=True, samesite="lax", max_age=3600, path="/")
    response.set_cookie(key="refresh_token", value=refresh_token, httponly=True, secure=True, samesite="lax", max_age=604800, path="/")
    
    return {"id": user_id, "email": user["email"], "name": user["name"], "role": user["role"]}

@api_router.post("/auth/logout")
async def logout(response: Response):
    response.delete_cookie("access_token")
    response.delete_cookie("refresh_token")
    return {"message": "Logged out"}

@api_router.get("/auth/me")
async def get_me(request: Request):
    return await get_current_user(request)


@api_router.get("/fixtures", response_model=List[FixtureResponse])
async def get_fixtures():
    fixtures = await db.fixtures.find({}, {"_id": 0}).to_list(1000)
    return fixtures

@api_router.post("/fixtures", response_model=FixtureResponse)
async def create_fixture(fixture: FixtureCreate, request: Request):
    user = await get_current_user(request)
    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Not authorized")
    
    if fixture.match_type not in GROUP_TYPES + KNOCKOUT_TYPES:
        raise HTTPException(status_code=400, detail="Invalid match type")
    
    try:
        datetime.strptime(fixture.date, "%Y-%m-%d")
        datetime.strptime(fixture.time, "%H:%M")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date/time format")
    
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
    
    if fixture.match_type not in GROUP_TYPES + KNOCKOUT_TYPES:
        raise HTTPException(status_code=400, detail="Invalid match type")
    
    try:
        datetime.strptime(fixture.date, "%Y-%m-%d")
        datetime.strptime(fixture.time, "%H:%M")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date/time format")
    
    existing = await db.fixtures.find_one({"id": fixture_id})
    if not existing:
        raise HTTPException(status_code=404, detail="Fixture not found")
    
    fixture_dict = fixture.model_dump()
    # preserve score on edit
    fixture_dict["home_score"] = existing.get("home_score")
    fixture_dict["away_score"] = existing.get("away_score")
    
    await db.fixtures.update_one({"id": fixture_id}, {"$set": fixture_dict})
    
    # If group stage and was finished, recalculate group (group might have changed)
    if existing.get("status") == "finished":
        if existing.get("match_type", "").startswith("Grup "):
            old_group = existing["match_type"].split(" ")[1]
            await recalculate_group_standings(old_group)
        if fixture.match_type.startswith("Grup "):
            new_group = fixture.match_type.split(" ")[1]
            await recalculate_group_standings(new_group)
    
    updated = await db.fixtures.find_one({"id": fixture_id}, {"_id": 0})
    return updated

@api_router.delete("/fixtures/{fixture_id}")
async def delete_fixture(fixture_id: str, request: Request):
    user = await get_current_user(request)
    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Not authorized")
    
    existing = await db.fixtures.find_one({"id": fixture_id})
    if not existing:
        raise HTTPException(status_code=404, detail="Fixture not found")
    
    await db.fixtures.delete_one({"id": fixture_id})
    
    # If was a finished group match, recalculate standings
    if existing.get("status") == "finished" and existing.get("match_type", "").startswith("Grup "):
        group_letter = existing["match_type"].split(" ")[1]
        await recalculate_group_standings(group_letter)
    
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
    
    # Auto-update standings if group stage
    match_type = fixture.get("match_type", "")
    if match_type.startswith("Grup "):
        group_letter = match_type.split(" ")[1]
        await recalculate_group_standings(group_letter)
    
    return {"message": "Result saved"}


@api_router.post("/results/{fixture_id}/reset")
async def reset_result(fixture_id: str, request: Request):
    """Cancel a result update — revert fixture to 'scheduled' status with no score.
    Also recalculates group standings to remove the cancelled match's effect.
    """
    user = await get_current_user(request)
    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Not authorized")
    
    fixture = await db.fixtures.find_one({"id": fixture_id})
    if not fixture:
        raise HTTPException(status_code=404, detail="Fixture not found")
    
    await db.fixtures.update_one(
        {"id": fixture_id},
        {"$set": {"home_score": None, "away_score": None, "status": "scheduled"}}
    )
    
    match_type = fixture.get("match_type", "")
    if match_type.startswith("Grup "):
        group_letter = match_type.split(" ")[1]
        await recalculate_group_standings(group_letter)
    
    return {"message": "Result reset to scheduled"}

@api_router.get("/results", response_model=List[FixtureResponse])
async def get_results():
    results = await db.fixtures.find({"status": "finished"}, {"_id": 0}).to_list(1000)
    return results


@api_router.get("/standings", response_model=List[StandingResponse])
async def get_standings():
    standings = await db.standings.find({}, {"_id": 0}).to_list(1000)
    return standings


@api_router.get("/knockout", response_model=List[KnockoutResponse])
async def get_knockout():
    fixtures = await db.fixtures.find({"match_type": {"$in": KNOCKOUT_TYPES}}, {"_id": 0}).to_list(1000)
    
    result = []
    for f in fixtures:
        result.append({
            "id": f["id"],
            "round": f["match_type"],
            "home_team": f["home_team"],
            "away_team": f["away_team"],
            "home_score": f.get("home_score"),
            "away_score": f.get("away_score"),
            "status": f["status"],
            "match_number": 0
        })
    
    result.sort(key=lambda x: (KNOCKOUT_ORDER.get(x["round"], 99), x["home_team"]))
    for i, r in enumerate(result):
        r["match_number"] = i + 1
    
    return result


@api_router.post("/admin/seed-worldcup")
async def seed_worldcup(request: Request):
    user = await get_current_user(request)
    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Not authorized")
    
    # Clear existing data
    await db.fixtures.delete_many({})
    await db.standings.delete_many({})
    
    # FIFA World Cup 2026 official draw (12 groups, 48 teams)
    groups = {
        "A": ["Meksiko", "Afrika Selatan", "Korea Selatan", "Ceko"],
        "B": ["Kanada", "Bosnia", "Qatar", "Swiss"],
        "C": ["Brazil", "Maroko", "Haiti", "Skotlandia"],
        "D": ["Amerika Serikat", "Paraguay", "Australia", "Türkiye"],
        "E": ["Jerman", "Curaçao", "Pantai Gading", "Ekuador"],
        "F": ["Belanda", "Jepang", "Swedia", "Tunisia"],
        "G": ["Belgia", "Mesir", "Iran", "Selandia Baru"],
        "H": ["Spanyol", "Tanjung Verde", "Arab Saudi", "Uruguay"],
        "I": ["Prancis", "Senegal", "Irak", "Norwegia"],
        "J": ["Argentina", "Aljazair", "Austria", "Yordania"],
        "K": ["Portugal", "DR Kongo", "Uzbekistan", "Kolombia"],
        "L": ["Inggris", "Kroasia", "Ghana", "Panama"],
    }
    
    # Real FIFA WC 2026 group stage fixtures (all 72 matches)
    # Source: roadtrips.com official schedule + FIFA/host city pages
    # Conversion: EST/EDT time + 11 hours = WIB time (next day)
    REAL_FIXTURES = [
        # ===== Matchday 1 =====
        # Match 1: 11-Jun 15:00 EST → 12-Jun 02:00 WIB
        {"match_type": "Grup A", "date": "2026-06-12", "time": "02:00", "home_team": "Meksiko", "away_team": "Afrika Selatan", "stadium": "Estadio Azteca, Mexico City"},
        # Match 2: 11-Jun 22:00 EST → 12-Jun 09:00 WIB
        {"match_type": "Grup A", "date": "2026-06-12", "time": "09:00", "home_team": "Korea Selatan", "away_team": "Ceko", "stadium": "Estadio Akron, Guadalajara"},
        # Match 3: 12-Jun 15:00 EST → 13-Jun 02:00 WIB
        {"match_type": "Grup B", "date": "2026-06-13", "time": "02:00", "home_team": "Kanada", "away_team": "Bosnia", "stadium": "BMO Field, Toronto"},
        # Match 4: 12-Jun 21:00 EST → 13-Jun 08:00 WIB
        {"match_type": "Grup D", "date": "2026-06-13", "time": "08:00", "home_team": "Amerika Serikat", "away_team": "Paraguay", "stadium": "SoFi Stadium, Los Angeles"},
        # Match 5: 13-Jun 21:00 EST → 14-Jun 08:00 WIB
        {"match_type": "Grup C", "date": "2026-06-14", "time": "08:00", "home_team": "Haiti", "away_team": "Skotlandia", "stadium": "Gillette Stadium, Boston"},
        # Match 6: 14-Jun 00:00 EST → 14-Jun 11:00 WIB
        {"match_type": "Grup D", "date": "2026-06-14", "time": "11:00", "home_team": "Australia", "away_team": "Türkiye", "stadium": "BC Place, Vancouver"},
        # Match 7: 13-Jun 18:00 EST → 14-Jun 05:00 WIB
        {"match_type": "Grup C", "date": "2026-06-14", "time": "05:00", "home_team": "Brazil", "away_team": "Maroko", "stadium": "MetLife Stadium, New York/NJ"},
        # Match 8: 13-Jun 15:00 EST → 14-Jun 02:00 WIB
        {"match_type": "Grup B", "date": "2026-06-14", "time": "02:00", "home_team": "Qatar", "away_team": "Swiss", "stadium": "Levi's Stadium, San Francisco"},
        # Match 9: 14-Jun 19:00 EST → 15-Jun 06:00 WIB
        {"match_type": "Grup E", "date": "2026-06-15", "time": "06:00", "home_team": "Pantai Gading", "away_team": "Ekuador", "stadium": "Lincoln Financial Field, Philadelphia"},
        # Match 10: 14-Jun 13:00 EST → 15-Jun 00:00 WIB
        {"match_type": "Grup E", "date": "2026-06-15", "time": "00:00", "home_team": "Jerman", "away_team": "Curaçao", "stadium": "NRG Stadium, Houston"},
        # Match 11: 14-Jun 16:00 EST → 15-Jun 03:00 WIB
        {"match_type": "Grup F", "date": "2026-06-15", "time": "03:00", "home_team": "Belanda", "away_team": "Jepang", "stadium": "AT&T Stadium, Dallas"},
        # Match 12: 14-Jun 22:00 EST → 15-Jun 09:00 WIB
        {"match_type": "Grup F", "date": "2026-06-15", "time": "09:00", "home_team": "Swedia", "away_team": "Tunisia", "stadium": "Estadio BBVA, Monterrey"},
        # Match 13: 15-Jun 18:00 EST → 16-Jun 05:00 WIB
        {"match_type": "Grup H", "date": "2026-06-16", "time": "05:00", "home_team": "Arab Saudi", "away_team": "Uruguay", "stadium": "Hard Rock Stadium, Miami"},
        # Match 14: 15-Jun 12:00 EST → 15-Jun 23:00 WIB
        {"match_type": "Grup H", "date": "2026-06-15", "time": "23:00", "home_team": "Spanyol", "away_team": "Tanjung Verde", "stadium": "Mercedes-Benz Stadium, Atlanta"},
        # Match 15: 15-Jun 21:00 EST → 16-Jun 08:00 WIB
        {"match_type": "Grup G", "date": "2026-06-16", "time": "08:00", "home_team": "Iran", "away_team": "Selandia Baru", "stadium": "SoFi Stadium, Los Angeles"},
        # Match 16: 15-Jun 15:00 EST → 16-Jun 02:00 WIB
        {"match_type": "Grup G", "date": "2026-06-16", "time": "02:00", "home_team": "Belgia", "away_team": "Mesir", "stadium": "Lumen Field, Seattle"},
        # Match 17: 16-Jun 15:00 EST → 17-Jun 02:00 WIB
        {"match_type": "Grup I", "date": "2026-06-17", "time": "02:00", "home_team": "Prancis", "away_team": "Senegal", "stadium": "MetLife Stadium, New York/NJ"},
        # Match 18: 16-Jun 18:00 EST → 17-Jun 05:00 WIB
        {"match_type": "Grup I", "date": "2026-06-17", "time": "05:00", "home_team": "Irak", "away_team": "Norwegia", "stadium": "Gillette Stadium, Boston"},
        # Match 19: 16-Jun 21:00 EST → 17-Jun 08:00 WIB
        {"match_type": "Grup J", "date": "2026-06-17", "time": "08:00", "home_team": "Argentina", "away_team": "Aljazair", "stadium": "Arrowhead Stadium, Kansas City"},
        # Match 20: 17-Jun 00:00 EST → 17-Jun 11:00 WIB
        {"match_type": "Grup J", "date": "2026-06-17", "time": "11:00", "home_team": "Austria", "away_team": "Yordania", "stadium": "Levi's Stadium, San Francisco"},
        # Match 21: 17-Jun 19:00 EST → 18-Jun 06:00 WIB
        {"match_type": "Grup L", "date": "2026-06-18", "time": "06:00", "home_team": "Ghana", "away_team": "Panama", "stadium": "BMO Field, Toronto"},
        # Match 22: 17-Jun 16:00 EST → 18-Jun 03:00 WIB
        {"match_type": "Grup L", "date": "2026-06-18", "time": "03:00", "home_team": "Inggris", "away_team": "Kroasia", "stadium": "AT&T Stadium, Dallas"},
        # Match 23: 17-Jun 13:00 EST → 18-Jun 00:00 WIB
        {"match_type": "Grup K", "date": "2026-06-18", "time": "00:00", "home_team": "Portugal", "away_team": "DR Kongo", "stadium": "NRG Stadium, Houston"},
        # Match 24: 17-Jun 22:00 EST → 18-Jun 09:00 WIB
        {"match_type": "Grup K", "date": "2026-06-18", "time": "09:00", "home_team": "Uzbekistan", "away_team": "Kolombia", "stadium": "Estadio Azteca, Mexico City"},

        # ===== Matchday 2 =====
        # Match 25: 18-Jun 12:00 EST → 18-Jun 23:00 WIB
        {"match_type": "Grup A", "date": "2026-06-18", "time": "23:00", "home_team": "Ceko", "away_team": "Afrika Selatan", "stadium": "Mercedes-Benz Stadium, Atlanta"},
        # Match 26: 18-Jun 15:00 EST → 19-Jun 02:00 WIB
        {"match_type": "Grup B", "date": "2026-06-19", "time": "02:00", "home_team": "Swiss", "away_team": "Bosnia", "stadium": "SoFi Stadium, Los Angeles"},
        # Match 27: 18-Jun 18:00 EST → 19-Jun 05:00 WIB
        {"match_type": "Grup B", "date": "2026-06-19", "time": "05:00", "home_team": "Kanada", "away_team": "Qatar", "stadium": "BC Place, Vancouver"},
        # Match 28: 18-Jun 21:00 EST → 19-Jun 08:00 WIB
        {"match_type": "Grup A", "date": "2026-06-19", "time": "08:00", "home_team": "Meksiko", "away_team": "Korea Selatan", "stadium": "Estadio Akron, Guadalajara"},
        # Match 29: 19-Jun 21:00 EST → 20-Jun 08:00 WIB
        {"match_type": "Grup C", "date": "2026-06-20", "time": "08:00", "home_team": "Brazil", "away_team": "Haiti", "stadium": "Lincoln Financial Field, Philadelphia"},
        # Match 30: 19-Jun 18:00 EST → 20-Jun 05:00 WIB
        {"match_type": "Grup C", "date": "2026-06-20", "time": "05:00", "home_team": "Skotlandia", "away_team": "Maroko", "stadium": "Gillette Stadium, Boston"},
        # Match 31: 19-Jun 23:00 EST → 20-Jun 10:00 WIB
        {"match_type": "Grup D", "date": "2026-06-20", "time": "10:00", "home_team": "Türkiye", "away_team": "Paraguay", "stadium": "Levi's Stadium, San Francisco"},
        # Match 32: 19-Jun 15:00 EST → 20-Jun 02:00 WIB
        {"match_type": "Grup D", "date": "2026-06-20", "time": "02:00", "home_team": "Amerika Serikat", "away_team": "Australia", "stadium": "Lumen Field, Seattle"},
        # Match 33: 20-Jun 16:00 EST → 21-Jun 03:00 WIB
        {"match_type": "Grup E", "date": "2026-06-21", "time": "03:00", "home_team": "Jerman", "away_team": "Pantai Gading", "stadium": "BMO Field, Toronto"},
        # Match 34: 20-Jun 20:00 EST → 21-Jun 07:00 WIB
        {"match_type": "Grup E", "date": "2026-06-21", "time": "07:00", "home_team": "Ekuador", "away_team": "Curaçao", "stadium": "Arrowhead Stadium, Kansas City"},
        # Match 35: 20-Jun 13:00 EST → 21-Jun 00:00 WIB
        {"match_type": "Grup F", "date": "2026-06-21", "time": "00:00", "home_team": "Belanda", "away_team": "Swedia", "stadium": "NRG Stadium, Houston"},
        # Match 36: 21-Jun 00:00 EST → 21-Jun 11:00 WIB
        {"match_type": "Grup F", "date": "2026-06-21", "time": "11:00", "home_team": "Tunisia", "away_team": "Jepang", "stadium": "Estadio BBVA, Monterrey"},
        # Match 37: 21-Jun 18:00 EST → 22-Jun 05:00 WIB
        {"match_type": "Grup H", "date": "2026-06-22", "time": "05:00", "home_team": "Uruguay", "away_team": "Tanjung Verde", "stadium": "Hard Rock Stadium, Miami"},
        # Match 38: 21-Jun 12:00 EST → 21-Jun 23:00 WIB
        {"match_type": "Grup H", "date": "2026-06-21", "time": "23:00", "home_team": "Spanyol", "away_team": "Arab Saudi", "stadium": "Mercedes-Benz Stadium, Atlanta"},
        # Match 39: 21-Jun 15:00 EST → 22-Jun 02:00 WIB
        {"match_type": "Grup G", "date": "2026-06-22", "time": "02:00", "home_team": "Belgia", "away_team": "Iran", "stadium": "SoFi Stadium, Los Angeles"},
        # Match 40: 21-Jun 21:00 EST → 22-Jun 08:00 WIB
        {"match_type": "Grup G", "date": "2026-06-22", "time": "08:00", "home_team": "Selandia Baru", "away_team": "Mesir", "stadium": "BC Place, Vancouver"},
        # Match 41: 22-Jun 20:00 EST → 23-Jun 07:00 WIB
        {"match_type": "Grup I", "date": "2026-06-23", "time": "07:00", "home_team": "Norwegia", "away_team": "Senegal", "stadium": "MetLife Stadium, New York/NJ"},
        # Match 42: 22-Jun 17:00 EST → 23-Jun 04:00 WIB
        {"match_type": "Grup I", "date": "2026-06-23", "time": "04:00", "home_team": "Prancis", "away_team": "Irak", "stadium": "Lincoln Financial Field, Philadelphia"},
        # Match 43: 22-Jun 13:00 EST → 23-Jun 00:00 WIB
        {"match_type": "Grup J", "date": "2026-06-23", "time": "00:00", "home_team": "Argentina", "away_team": "Austria", "stadium": "AT&T Stadium, Dallas"},
        # Match 44: 22-Jun 23:00 EST → 23-Jun 10:00 WIB
        {"match_type": "Grup J", "date": "2026-06-23", "time": "10:00", "home_team": "Yordania", "away_team": "Aljazair", "stadium": "Levi's Stadium, San Francisco"},
        # Match 45: 23-Jun 16:00 EST → 24-Jun 03:00 WIB
        {"match_type": "Grup L", "date": "2026-06-24", "time": "03:00", "home_team": "Inggris", "away_team": "Ghana", "stadium": "Gillette Stadium, Boston"},
        # Match 46: 23-Jun 19:00 EST → 24-Jun 06:00 WIB
        {"match_type": "Grup L", "date": "2026-06-24", "time": "06:00", "home_team": "Panama", "away_team": "Kroasia", "stadium": "BMO Field, Toronto"},
        # Match 47: 23-Jun 13:00 EST → 24-Jun 00:00 WIB
        {"match_type": "Grup K", "date": "2026-06-24", "time": "00:00", "home_team": "Portugal", "away_team": "Uzbekistan", "stadium": "NRG Stadium, Houston"},
        # Match 48: 23-Jun 22:00 EST → 24-Jun 09:00 WIB
        {"match_type": "Grup K", "date": "2026-06-24", "time": "09:00", "home_team": "Kolombia", "away_team": "DR Kongo", "stadium": "Estadio Akron, Guadalajara"},

        # ===== Matchday 3 =====
        # Match 49: 24-Jun 18:00 EST → 25-Jun 05:00 WIB
        {"match_type": "Grup C", "date": "2026-06-25", "time": "05:00", "home_team": "Skotlandia", "away_team": "Brazil", "stadium": "Hard Rock Stadium, Miami"},
        # Match 50: 24-Jun 18:00 EST → 25-Jun 05:00 WIB
        {"match_type": "Grup C", "date": "2026-06-25", "time": "05:00", "home_team": "Maroko", "away_team": "Haiti", "stadium": "Mercedes-Benz Stadium, Atlanta"},
        # Match 51: 24-Jun 15:00 EST → 25-Jun 02:00 WIB
        {"match_type": "Grup B", "date": "2026-06-25", "time": "02:00", "home_team": "Swiss", "away_team": "Kanada", "stadium": "BC Place, Vancouver"},
        # Match 52: 24-Jun 15:00 EST → 25-Jun 02:00 WIB
        {"match_type": "Grup B", "date": "2026-06-25", "time": "02:00", "home_team": "Bosnia", "away_team": "Qatar", "stadium": "Lumen Field, Seattle"},
        # Match 53: 24-Jun 21:00 EST → 25-Jun 08:00 WIB
        {"match_type": "Grup A", "date": "2026-06-25", "time": "08:00", "home_team": "Ceko", "away_team": "Meksiko", "stadium": "Estadio Azteca, Mexico City"},
        # Match 54: 24-Jun 21:00 EST → 25-Jun 08:00 WIB
        {"match_type": "Grup A", "date": "2026-06-25", "time": "08:00", "home_team": "Afrika Selatan", "away_team": "Korea Selatan", "stadium": "Estadio BBVA, Monterrey"},
        # Match 55: 25-Jun 16:00 EST → 26-Jun 03:00 WIB
        {"match_type": "Grup E", "date": "2026-06-26", "time": "03:00", "home_team": "Curaçao", "away_team": "Pantai Gading", "stadium": "Lincoln Financial Field, Philadelphia"},
        # Match 56: 25-Jun 16:00 EST → 26-Jun 03:00 WIB
        {"match_type": "Grup E", "date": "2026-06-26", "time": "03:00", "home_team": "Ekuador", "away_team": "Jerman", "stadium": "MetLife Stadium, New York/NJ"},
        # Match 57: 25-Jun 19:00 EST → 26-Jun 06:00 WIB
        {"match_type": "Grup F", "date": "2026-06-26", "time": "06:00", "home_team": "Jepang", "away_team": "Swedia", "stadium": "AT&T Stadium, Dallas"},
        # Match 58: 25-Jun 19:00 EST → 26-Jun 06:00 WIB
        {"match_type": "Grup F", "date": "2026-06-26", "time": "06:00", "home_team": "Tunisia", "away_team": "Belanda", "stadium": "Arrowhead Stadium, Kansas City"},
        # Match 59: 25-Jun 22:00 EST → 26-Jun 09:00 WIB
        {"match_type": "Grup D", "date": "2026-06-26", "time": "09:00", "home_team": "Türkiye", "away_team": "Amerika Serikat", "stadium": "SoFi Stadium, Los Angeles"},
        # Match 60: 25-Jun 22:00 EST → 26-Jun 09:00 WIB
        {"match_type": "Grup D", "date": "2026-06-26", "time": "09:00", "home_team": "Paraguay", "away_team": "Australia", "stadium": "Levi's Stadium, San Francisco"},
        # Match 61: 26-Jun 15:00 EST → 27-Jun 02:00 WIB
        {"match_type": "Grup I", "date": "2026-06-27", "time": "02:00", "home_team": "Norwegia", "away_team": "Prancis", "stadium": "Gillette Stadium, Boston"},
        # Match 62: 26-Jun 15:00 EST → 27-Jun 02:00 WIB
        {"match_type": "Grup I", "date": "2026-06-27", "time": "02:00", "home_team": "Senegal", "away_team": "Irak", "stadium": "BMO Field, Toronto"},
        # Match 63: 26-Jun 23:00 EST → 27-Jun 10:00 WIB
        {"match_type": "Grup G", "date": "2026-06-27", "time": "10:00", "home_team": "Mesir", "away_team": "Iran", "stadium": "Lumen Field, Seattle"},
        # Match 64: 26-Jun 23:00 EST → 27-Jun 10:00 WIB
        {"match_type": "Grup G", "date": "2026-06-27", "time": "10:00", "home_team": "Selandia Baru", "away_team": "Belgia", "stadium": "BC Place, Vancouver"},
        # Match 65: 26-Jun 20:00 EST → 27-Jun 07:00 WIB
        {"match_type": "Grup H", "date": "2026-06-27", "time": "07:00", "home_team": "Tanjung Verde", "away_team": "Arab Saudi", "stadium": "NRG Stadium, Houston"},
        # Match 66: 26-Jun 20:00 EST → 27-Jun 07:00 WIB
        {"match_type": "Grup H", "date": "2026-06-27", "time": "07:00", "home_team": "Uruguay", "away_team": "Spanyol", "stadium": "Estadio Akron, Guadalajara"},
        # Match 67: 27-Jun 17:00 EST → 28-Jun 04:00 WIB
        {"match_type": "Grup L", "date": "2026-06-28", "time": "04:00", "home_team": "Panama", "away_team": "Inggris", "stadium": "MetLife Stadium, New York/NJ"},
        # Match 68: 27-Jun 17:00 EST → 28-Jun 04:00 WIB
        {"match_type": "Grup L", "date": "2026-06-28", "time": "04:00", "home_team": "Kroasia", "away_team": "Ghana", "stadium": "Lincoln Financial Field, Philadelphia"},
        # Match 69: 27-Jun 22:00 EST → 28-Jun 09:00 WIB
        {"match_type": "Grup J", "date": "2026-06-28", "time": "09:00", "home_team": "Aljazair", "away_team": "Austria", "stadium": "Arrowhead Stadium, Kansas City"},
        # Match 70: 27-Jun 22:00 EST → 28-Jun 09:00 WIB
        {"match_type": "Grup J", "date": "2026-06-28", "time": "09:00", "home_team": "Yordania", "away_team": "Argentina", "stadium": "AT&T Stadium, Dallas"},
        # Match 71: 27-Jun 19:30 EST → 28-Jun 06:30 WIB
        {"match_type": "Grup K", "date": "2026-06-28", "time": "06:30", "home_team": "Kolombia", "away_team": "Portugal", "stadium": "Hard Rock Stadium, Miami"},
        # Match 72: 27-Jun 19:30 EST → 28-Jun 06:30 WIB
        {"match_type": "Grup K", "date": "2026-06-28", "time": "06:30", "home_team": "DR Kongo", "away_team": "Uzbekistan", "stadium": "Mercedes-Benz Stadium, Atlanta"},
    ]
    
    fixtures_to_create = []
    standings_to_create = []
    
    for group_letter, teams in groups.items():
        for team in teams:
            standings_to_create.append({
                "id": str(ObjectId()),
                "group": group_letter,
                "team": team,
                "played": 0, "won": 0, "draw": 0, "lost": 0,
                "goals_for": 0, "goals_against": 0, "goal_diff": 0, "points": 0
            })
    
    for fx in REAL_FIXTURES:
        fixtures_to_create.append({
            "id": str(ObjectId()),
            **fx,
            "status": "scheduled",
            "home_score": None,
            "away_score": None
        })
    
    if fixtures_to_create:
        await db.fixtures.insert_many(fixtures_to_create)
    if standings_to_create:
        await db.standings.insert_many(standings_to_create)
    
    return {
        "message": "Data resmi FIFA World Cup 2026 dengan jadwal WIB berhasil di-seed",
        "fixtures_created": len(fixtures_to_create),
        "groups": len(groups),
        "teams": sum(len(t) for t in groups.values())
    }


@api_router.post("/admin/generate-knockout")
async def generate_knockout(request: Request):
    user = await get_current_user(request)
    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Not authorized")
    
    # Check that all group stage matches are finished
    group_fixtures = await db.fixtures.find({"match_type": {"$in": GROUP_TYPES}}).to_list(1000)
    if not group_fixtures:
        raise HTTPException(status_code=400, detail="Belum ada pertandingan fase grup")
    
    unfinished = [f for f in group_fixtures if f["status"] != "finished"]
    if unfinished:
        raise HTTPException(
            status_code=400,
            detail=f"Masih ada {len(unfinished)} pertandingan grup yang belum selesai"
        )
    
    # Clear existing Round of 32 fixtures
    await db.fixtures.delete_many({"match_type": "32 Besar"})
    
    # Get standings grouped
    standings = await db.standings.find({}, {"_id": 0}).to_list(1000)
    by_group = {}
    for s in standings:
        by_group.setdefault(s["group"], []).append(s)
    
    for g in by_group:
        by_group[g].sort(key=lambda x: (-x["points"], -x["goal_diff"], -x["goals_for"], x["team"]))
    
    # Top 2 from each group (24 teams) + best 8 third places
    winners = []      # 1st place teams
    runners_up = []   # 2nd place teams
    third_places = []
    
    for group_letter in sorted(by_group.keys()):
        teams = by_group[group_letter]
        if len(teams) >= 1:
            winners.append({"team": teams[0]["team"], "group": group_letter, "rank": 1, "pts": teams[0]["points"], "gd": teams[0]["goal_diff"]})
        if len(teams) >= 2:
            runners_up.append({"team": teams[1]["team"], "group": group_letter, "rank": 2, "pts": teams[1]["points"], "gd": teams[1]["goal_diff"]})
        if len(teams) >= 3:
            third_places.append({"team": teams[2]["team"], "group": group_letter, "rank": 3, "pts": teams[2]["points"], "gd": teams[2]["goal_diff"]})
    
    # Best 8 third places
    third_places.sort(key=lambda x: (-x["pts"], -x["gd"]))
    best_thirds = third_places[:8]
    
    # All 32 qualified teams
    all_qualified = winners + runners_up + best_thirds
    
    if len(all_qualified) < 32:
        raise HTTPException(
            status_code=400,
            detail=f"Hanya {len(all_qualified)} tim lolos, butuh 32 tim untuk Round of 32"
        )
    
    # Length guards: ensure we have enough teams in each pool
    if len(winners) < 12 or len(runners_up) < 12 or len(best_thirds) < 8:
        raise HTTPException(
            status_code=400,
            detail=f"Data tidak lengkap: winners={len(winners)}, runners_up={len(runners_up)}, best_thirds={len(best_thirds)}. Butuh 12+12+8."
        )
    
    # Pairing: winners face third-place / runner-up
    # Simple pairing for 16 matches
    pairings = [
        (winners[0], best_thirds[0]),
        (runners_up[0], runners_up[1]),
        (winners[2], best_thirds[2]),
        (runners_up[2], runners_up[3]),
        (winners[4], best_thirds[4]),
        (runners_up[4], runners_up[5]),
        (winners[6], best_thirds[6]),
        (runners_up[6], runners_up[7]),
        (winners[1], best_thirds[1]),
        (runners_up[8], runners_up[9]),
        (winners[3], best_thirds[3]),
        (runners_up[10], runners_up[11]),
        (winners[5], best_thirds[5]),
        (winners[8], winners[9]),
        (winners[7], best_thirds[7]),
        (winners[10], winners[11]),
    ]
    
    # Round of 32 dates: June 28 - July 3, 2026, times in WIB
    r32_dates = ["2026-06-28", "2026-06-29", "2026-06-30", "2026-07-01", "2026-07-02", "2026-07-03"]
    times = ["23:00", "02:00", "05:00", "08:00"]
    stadiums = [
        "MetLife Stadium, New York", "SoFi Stadium, Los Angeles", "AT&T Stadium, Dallas",
        "Mercedes-Benz Stadium, Atlanta", "Lumen Field, Seattle", "Estadio Azteca, Meksiko",
        "BC Place, Vancouver", "BMO Field, Toronto", "Hard Rock Stadium, Miami",
        "Lincoln Financial Field, Philadelphia", "Levi's Stadium, San Francisco",
        "Arrowhead Stadium, Kansas City", "Gillette Stadium, Boston", "NRG Stadium, Houston",
        "Estadio BBVA, Monterrey", "Estadio Akron, Guadalajara",
    ]
    
    fixtures_to_create = []
    for i, (t1, t2) in enumerate(pairings):
        fixtures_to_create.append({
            "id": str(ObjectId()),
            "match_type": "32 Besar",
            "date": r32_dates[i % len(r32_dates)],
            "time": times[i % len(times)],
            "home_team": t1["team"],
            "away_team": t2["team"],
            "stadium": stadiums[i % len(stadiums)],
            "status": "scheduled",
            "home_score": None,
            "away_score": None
        })
    
    if fixtures_to_create:
        await db.fixtures.insert_many(fixtures_to_create)
    
    return {
        "message": "Round of 32 berhasil di-generate dari top 2 setiap grup + 8 peringkat 3 terbaik",
        "matches_created": len(fixtures_to_create),
        "qualified_teams": len(all_qualified)
    }


@api_router.post("/admin/generate-next-round")
async def generate_next_round(request: Request):
    user = await get_current_user(request)
    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Not authorized")
    
    # Progression: prev_round -> next_round, expected_match_count
    progression = [
        ("32 Besar", "16 Besar", 8, ["2026-07-04", "2026-07-05", "2026-07-06", "2026-07-07"]),
        ("16 Besar", "Perempat Final", 4, ["2026-07-09", "2026-07-10", "2026-07-11"]),
        ("Perempat Final", "Semi Final", 2, ["2026-07-14", "2026-07-15"]),
        ("Semi Final", "Final", 1, ["2026-07-19"]),
    ]
    
    times = ["23:00", "02:00", "05:00", "08:00"]
    stadiums = [
        "MetLife Stadium, New York", "SoFi Stadium, Los Angeles",
        "AT&T Stadium, Dallas", "Mercedes-Benz Stadium, Atlanta",
        "Lumen Field, Seattle", "BC Place, Vancouver",
        "Hard Rock Stadium, Miami", "Lincoln Financial Field, Philadelphia",
    ]
    
    for prev_round, next_round, expected_count, dates in progression:
        # Check if next_round already exists
        next_existing = await db.fixtures.count_documents({"match_type": next_round})
        if next_existing > 0:
            continue
        
        prev_matches = await db.fixtures.find({"match_type": prev_round}, {"_id": 0}).to_list(100)
        if not prev_matches:
            continue
        
        unfinished = [m for m in prev_matches if m["status"] != "finished"]
        if unfinished:
            raise HTTPException(
                status_code=400,
                detail=f"Masih ada {len(unfinished)} match {prev_round} yang belum selesai"
            )
        
        if len(prev_matches) != expected_count * 2:
            raise HTTPException(
                status_code=400,
                detail=f"Butuh {expected_count * 2} match {prev_round}, hanya ada {len(prev_matches)}"
            )
        
        # Determine winners and losers
        winners = []
        losers = []
        for m in prev_matches:
            hs = m.get("home_score") or 0
            asc = m.get("away_score") or 0
            if hs > asc:
                winners.append(m["home_team"])
                losers.append(m["away_team"])
            elif asc > hs:
                winners.append(m["away_team"])
                losers.append(m["home_team"])
            else:
                # Draw should not happen in knockout; default home wins
                winners.append(m["home_team"])
                losers.append(m["away_team"])
        
        if len(winners) < expected_count * 2:
            raise HTTPException(
                status_code=400,
                detail=f"Tidak cukup pemenang untuk {next_round}"
            )
        
        # Pair winners
        fixtures_to_create = []
        for i in range(0, expected_count * 2, 2):
            fixtures_to_create.append({
                "id": str(ObjectId()),
                "match_type": next_round,
                "date": dates[(i // 2) % len(dates)],
                "time": times[(i // 2) % len(times)],
                "home_team": winners[i],
                "away_team": winners[i + 1],
                "stadium": stadiums[(i // 2) % len(stadiums)],
                "status": "scheduled",
                "home_score": None,
                "away_score": None
            })
        
        # If generating Final, also generate Perebutan Juara 3 from Semi Final losers
        if next_round == "Final" and len(losers) >= 2:
            existing_third = await db.fixtures.count_documents({"match_type": "Perebutan Juara 3"})
            if existing_third == 0:
                fixtures_to_create.append({
                    "id": str(ObjectId()),
                    "match_type": "Perebutan Juara 3",
                    "date": "2026-07-18",
                    "time": "05:00",
                    "home_team": losers[0],
                    "away_team": losers[1],
                    "stadium": "MetLife Stadium, New York",
                    "status": "scheduled",
                    "home_score": None,
                    "away_score": None
                })
        
        if fixtures_to_create:
            await db.fixtures.insert_many(fixtures_to_create)
        
        return {
            "message": f"Berhasil generate {next_round}",
            "next_round": next_round,
            "matches_created": len(fixtures_to_create)
        }
    
    raise HTTPException(
        status_code=400,
        detail="Tidak ada round berikutnya yang bisa di-generate. Pastikan round sebelumnya sudah selesai dan round berikutnya belum dibuat."
    )


app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=[o.strip() for o in os.environ.get('FRONTEND_URL', 'http://localhost:3000').split(',') if o.strip()],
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
