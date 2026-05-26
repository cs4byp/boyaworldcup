"""Backend API tests for World Cup 2026 app"""
import os
import pytest
import requests

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', 'https://cup-central-8.preview.emergentagent.com').rstrip('/')
ADMIN_EMAIL = "admin@worldcup.com"
ADMIN_PASSWORD = "worldcup2026admin"


@pytest.fixture(scope="session")
def admin_session():
    s = requests.Session()
    r = s.post(f"{BASE_URL}/api/auth/login", json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD}, timeout=15)
    assert r.status_code == 200, f"login failed {r.status_code} {r.text}"
    data = r.json()
    assert data["email"] == ADMIN_EMAIL
    assert data["role"] == "admin"
    assert "access_token" in s.cookies
    return s


# Auth tests
class TestAuth:
    def test_login_invalid(self):
        r = requests.post(f"{BASE_URL}/api/auth/login", json={"email": ADMIN_EMAIL, "password": "wrong"}, timeout=15)
        assert r.status_code == 401

    def test_me_unauthenticated(self):
        r = requests.get(f"{BASE_URL}/api/auth/me", timeout=15)
        assert r.status_code == 401

    def test_me_authenticated(self, admin_session):
        r = admin_session.get(f"{BASE_URL}/api/auth/me", timeout=15)
        assert r.status_code == 200
        assert r.json()["email"] == ADMIN_EMAIL

    def test_logout(self):
        s = requests.Session()
        s.post(f"{BASE_URL}/api/auth/login", json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD}, timeout=15)
        r = s.post(f"{BASE_URL}/api/auth/logout", timeout=15)
        assert r.status_code == 200


# Public read endpoints
class TestPublicReads:
    def test_get_fixtures(self):
        r = requests.get(f"{BASE_URL}/api/fixtures", timeout=15)
        assert r.status_code == 200
        assert isinstance(r.json(), list)

    def test_get_results(self):
        r = requests.get(f"{BASE_URL}/api/results", timeout=15)
        assert r.status_code == 200
        assert isinstance(r.json(), list)

    def test_get_standings(self):
        r = requests.get(f"{BASE_URL}/api/standings", timeout=15)
        assert r.status_code == 200
        assert isinstance(r.json(), list)

    def test_get_knockout(self):
        r = requests.get(f"{BASE_URL}/api/knockout", timeout=15)
        assert r.status_code == 200
        assert isinstance(r.json(), list)


# Fixtures CRUD + results
class TestFixturesAndResults:
    def test_fixture_crud_and_result(self, admin_session):
        payload = {"stage": "group", "date": "2026-06-12", "time": "20:00", "home_team": "TEST_A", "away_team": "TEST_B", "group": "A", "stadium": "TestStadium", "status": "scheduled"}
        r = admin_session.post(f"{BASE_URL}/api/fixtures", json=payload, timeout=15)
        assert r.status_code == 200, r.text
        fx = r.json()
        fid = fx["id"]
        assert fx["home_team"] == "TEST_A"

        # GET verify
        items = requests.get(f"{BASE_URL}/api/fixtures", timeout=15).json()
        assert any(i["id"] == fid for i in items)

        # Update
        payload["stadium"] = "Updated"
        r = admin_session.put(f"{BASE_URL}/api/fixtures/{fid}", json=payload, timeout=15)
        assert r.status_code == 200
        assert r.json()["stadium"] == "Updated"

        # Add result
        r = admin_session.post(f"{BASE_URL}/api/results", json={"fixture_id": fid, "home_score": 2, "away_score": 1}, timeout=15)
        assert r.status_code == 200
        results = requests.get(f"{BASE_URL}/api/results", timeout=15).json()
        assert any(i["id"] == fid and i["home_score"] == 2 for i in results)

        # Delete
        r = admin_session.delete(f"{BASE_URL}/api/fixtures/{fid}", timeout=15)
        assert r.status_code == 200

    def test_unauthorized_create_fixture(self):
        r = requests.post(f"{BASE_URL}/api/fixtures", json={"stage": "group", "date": "x", "time": "x", "home_team": "x", "away_team": "y"}, timeout=15)
        assert r.status_code == 401


# Standings CRUD
class TestStandings:
    def test_standing_crud(self, admin_session):
        payload = {"group": "Z", "team": "TEST_TEAM", "played": 1, "won": 1, "draw": 0, "lost": 0, "goals_for": 3, "goals_against": 1, "goal_diff": 2, "points": 3}
        r = admin_session.post(f"{BASE_URL}/api/standings", json=payload, timeout=15)
        assert r.status_code == 200
        sid = r.json()["id"]
        payload["points"] = 6
        r = admin_session.put(f"{BASE_URL}/api/standings/{sid}", json=payload, timeout=15)
        assert r.status_code == 200
        assert r.json()["points"] == 6
        r = admin_session.delete(f"{BASE_URL}/api/standings/{sid}", timeout=15)
        assert r.status_code == 200


# Knockout CRUD
class TestKnockout:
    def test_knockout_crud(self, admin_session):
        payload = {"round": "R16", "home_team": "TEST_X", "away_team": "TEST_Y", "status": "scheduled", "match_number": 999}
        r = admin_session.post(f"{BASE_URL}/api/knockout", json=payload, timeout=15)
        assert r.status_code == 200
        kid = r.json()["id"]
        payload["status"] = "finished"
        payload["home_score"] = 1
        payload["away_score"] = 0
        r = admin_session.put(f"{BASE_URL}/api/knockout/{kid}", json=payload, timeout=15)
        assert r.status_code == 200
        assert r.json()["status"] == "finished"
        r = admin_session.delete(f"{BASE_URL}/api/knockout/{kid}", timeout=15)
        assert r.status_code == 200
