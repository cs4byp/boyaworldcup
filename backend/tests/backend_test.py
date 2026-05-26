"""Backend API tests for World Cup 2026 PokerBOYA app

Schema:
- Fixture uses `match_type` (e.g. "Grup A", "16 Besar", "Final") - no separate stage/group
- Standings is read-only (auto-recalculated when group result is posted)
- Knockout is read-only (derived from fixtures with knockout match_type)
- Seed endpoint: POST /api/admin/seed-worldcup creates 48 fixtures across 8 groups
"""
import os
import pytest
import requests

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL').rstrip('/')
ADMIN_EMAIL = "admin@worldcup.com"
ADMIN_PASSWORD = "worldcup2026admin"

GROUP_TYPES = [f"Grup {c}" for c in "ABCDEFGH"]
KNOCKOUT_TYPES = ["16 Besar", "Perempat Final", "Semi Final", "Perebutan Juara 3", "Final"]


@pytest.fixture(scope="session")
def admin_session():
    s = requests.Session()
    r = s.post(f"{BASE_URL}/api/auth/login",
               json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD}, timeout=15)
    assert r.status_code == 200, f"login failed {r.status_code} {r.text}"
    data = r.json()
    assert data["email"] == ADMIN_EMAIL
    assert data["role"] == "admin"
    assert "access_token" in s.cookies
    return s


# ---------- Auth ----------
class TestAuth:
    def test_login_success(self, admin_session):
        r = admin_session.get(f"{BASE_URL}/api/auth/me", timeout=15)
        assert r.status_code == 200
        assert r.json()["email"] == ADMIN_EMAIL

    def test_login_invalid(self):
        r = requests.post(f"{BASE_URL}/api/auth/login",
                          json={"email": ADMIN_EMAIL, "password": "wrong"}, timeout=15)
        assert r.status_code == 401

    def test_me_unauthenticated(self):
        r = requests.get(f"{BASE_URL}/api/auth/me", timeout=15)
        assert r.status_code == 401

    def test_logout(self):
        s = requests.Session()
        s.post(f"{BASE_URL}/api/auth/login",
               json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD}, timeout=15)
        r = s.post(f"{BASE_URL}/api/auth/logout", timeout=15)
        assert r.status_code == 200


# ---------- Public reads ----------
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


# ---------- Seed worldcup ----------
class TestSeedWorldcup:
    def test_seed_unauthenticated(self):
        r = requests.post(f"{BASE_URL}/api/admin/seed-worldcup", timeout=15)
        assert r.status_code == 401

    def test_seed_creates_48_fixtures(self, admin_session):
        r = admin_session.post(f"{BASE_URL}/api/admin/seed-worldcup", timeout=30)
        assert r.status_code == 200, r.text
        data = r.json()
        assert data["fixtures_created"] == 48
        assert data["groups"] == 8
        assert data["teams"] == 32

        # GET fixtures - should be 48, all with Grup A..H
        fxs = requests.get(f"{BASE_URL}/api/fixtures", timeout=15).json()
        assert len(fxs) == 48
        types = {f["match_type"] for f in fxs}
        assert types == set(GROUP_TYPES), f"Got types: {types}"

        # 6 matches per group (round-robin of 4 teams)
        for g in GROUP_TYPES:
            count = sum(1 for f in fxs if f["match_type"] == g)
            assert count == 6, f"{g} has {count} matches, expected 6"


# ---------- Fixture validation ----------
class TestFixtureValidation:
    def test_invalid_match_type_rejected(self, admin_session):
        payload = {"match_type": "InvalidStage", "date": "2026-06-12", "time": "20:00",
                   "home_team": "TEST_A", "away_team": "TEST_B", "stadium": "X", "status": "scheduled"}
        r = admin_session.post(f"{BASE_URL}/api/fixtures", json=payload, timeout=15)
        assert r.status_code == 400

    def test_invalid_date_rejected(self, admin_session):
        payload = {"match_type": "Grup A", "date": "not-a-date", "time": "20:00",
                   "home_team": "TEST_A", "away_team": "TEST_B", "status": "scheduled"}
        r = admin_session.post(f"{BASE_URL}/api/fixtures", json=payload, timeout=15)
        assert r.status_code == 400

    def test_unauthorized_create_fixture(self):
        r = requests.post(f"{BASE_URL}/api/fixtures",
                          json={"match_type": "Grup A", "date": "2026-06-12", "time": "20:00",
                                "home_team": "x", "away_team": "y"}, timeout=15)
        assert r.status_code == 401


# ---------- Result + standings auto-update ----------
class TestResultsAndStandings:
    def test_negative_score_rejected(self, admin_session):
        # Use a real fixture id - create one
        payload = {"match_type": "Grup A", "date": "2026-06-12", "time": "20:00",
                   "home_team": "TEST_NEG_A", "away_team": "TEST_NEG_B",
                   "stadium": "T", "status": "scheduled"}
        r = admin_session.post(f"{BASE_URL}/api/fixtures", json=payload, timeout=15)
        assert r.status_code == 200
        fid = r.json()["id"]
        try:
            r = admin_session.post(f"{BASE_URL}/api/results",
                                   json={"fixture_id": fid, "home_score": -1, "away_score": 0}, timeout=15)
            assert r.status_code == 400
        finally:
            admin_session.delete(f"{BASE_URL}/api/fixtures/{fid}", timeout=15)

    def test_grup_result_updates_standings(self, admin_session):
        # Find a Grup A fixture from seed
        fxs = requests.get(f"{BASE_URL}/api/fixtures", timeout=15).json()
        grup_a = [f for f in fxs if f["match_type"] == "Grup A" and f["status"] == "scheduled"]
        assert len(grup_a) >= 1, "No Grup A fixtures - seed first"
        fx = grup_a[0]
        home, away = fx["home_team"], fx["away_team"]

        r = admin_session.post(f"{BASE_URL}/api/results",
                               json={"fixture_id": fx["id"], "home_score": 3, "away_score": 1}, timeout=15)
        assert r.status_code == 200

        # standings for group A should include home and away with correct points
        st = requests.get(f"{BASE_URL}/api/standings", timeout=15).json()
        grp_a = [s for s in st if s["group"] == "A"]
        home_row = next((s for s in grp_a if s["team"] == home), None)
        away_row = next((s for s in grp_a if s["team"] == away), None)
        assert home_row is not None, f"home team {home} missing in standings"
        assert away_row is not None
        assert home_row["points"] >= 3, home_row
        assert home_row["goals_for"] >= 3
        assert home_row["goals_against"] >= 1
        assert home_row["goal_diff"] == home_row["goals_for"] - home_row["goals_against"]

    def test_result_appears_in_results_endpoint(self, admin_session):
        results = requests.get(f"{BASE_URL}/api/results", timeout=15).json()
        # at least one finished match exists from previous test
        assert len(results) >= 1
        assert all(r["status"] == "finished" for r in results)


# ---------- Knockout auto-derived ----------
class TestKnockout:
    def test_knockout_returns_only_knockout_match_types(self, admin_session):
        # Create a knockout fixture (16 Besar)
        payload = {"match_type": "16 Besar", "date": "2026-07-01", "time": "20:00",
                   "home_team": "TEST_KO_A", "away_team": "TEST_KO_B",
                   "stadium": "T", "status": "scheduled"}
        r = admin_session.post(f"{BASE_URL}/api/fixtures", json=payload, timeout=15)
        assert r.status_code == 200
        fid = r.json()["id"]

        try:
            # GET knockout - should include this fixture
            ko = requests.get(f"{BASE_URL}/api/knockout", timeout=15).json()
            ids = [k["id"] for k in ko]
            assert fid in ids
            row = next(k for k in ko if k["id"] == fid)
            assert row["round"] == "16 Besar"
            assert row["status"] == "scheduled"
            # round must be in knockout types
            for k in ko:
                assert k["round"] in KNOCKOUT_TYPES

            # Score it -> finished, moves to results and remains in knockout (updated)
            r = admin_session.post(f"{BASE_URL}/api/results",
                                   json={"fixture_id": fid, "home_score": 2, "away_score": 0}, timeout=15)
            assert r.status_code == 200

            ko = requests.get(f"{BASE_URL}/api/knockout", timeout=15).json()
            row = next(k for k in ko if k["id"] == fid)
            assert row["status"] == "finished"
            assert row["home_score"] == 2
            assert row["away_score"] == 0

            # Also in /api/results
            results = requests.get(f"{BASE_URL}/api/results", timeout=15).json()
            assert any(r["id"] == fid for r in results)
        finally:
            admin_session.delete(f"{BASE_URL}/api/fixtures/{fid}", timeout=15)
