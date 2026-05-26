"""Backend API tests for World Cup 2026 PokerBOYA app (12 groups, 48 teams).

Schema (Jan 2026 update):
- 12 groups (Grup A..L), 48 teams, 72 fixtures (6 per group)
- KNOCKOUT_TYPES = ["32 Besar", "16 Besar", "Perempat Final", "Semi Final",
                    "Perebutan Juara 3", "Final"]
- New endpoint: POST /api/admin/generate-knockout (top2 per group + best 8 third)
"""
import os
import pytest
import requests

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL').rstrip('/')
ADMIN_EMAIL = "admin@worldcup.com"
ADMIN_PASSWORD = "worldcup2026admin"

GROUP_TYPES = [f"Grup {c}" for c in "ABCDEFGHIJKL"]
KNOCKOUT_TYPES = ["32 Besar", "16 Besar", "Perempat Final", "Semi Final",
                  "Perebutan Juara 3", "Final"]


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


# ---------- Public reads ----------
class TestPublicReads:
    def test_get_fixtures(self):
        r = requests.get(f"{BASE_URL}/api/fixtures", timeout=15)
        assert r.status_code == 200
        assert isinstance(r.json(), list)

    def test_get_results(self):
        r = requests.get(f"{BASE_URL}/api/results", timeout=15)
        assert r.status_code == 200

    def test_get_standings(self):
        r = requests.get(f"{BASE_URL}/api/standings", timeout=15)
        assert r.status_code == 200

    def test_get_knockout(self):
        r = requests.get(f"{BASE_URL}/api/knockout", timeout=15)
        assert r.status_code == 200


# ---------- Seed WC 2026 (12 groups / 72 fixtures / 48 teams) ----------
class TestSeedWorldcup:
    def test_seed_unauthenticated(self):
        r = requests.post(f"{BASE_URL}/api/admin/seed-worldcup", timeout=15)
        assert r.status_code == 401

    def test_seed_creates_72_fixtures_12_groups(self, admin_session):
        r = admin_session.post(f"{BASE_URL}/api/admin/seed-worldcup", timeout=30)
        assert r.status_code == 200, r.text
        data = r.json()
        assert data["fixtures_created"] == 72, data
        assert data["groups"] == 12, data
        assert data["teams"] == 48, data

        fxs = requests.get(f"{BASE_URL}/api/fixtures", timeout=15).json()
        assert len(fxs) == 72
        types = {f["match_type"] for f in fxs}
        assert types == set(GROUP_TYPES), f"Got types: {types}"

        # 6 matches per group (round-robin of 4 teams)
        for g in GROUP_TYPES:
            count = sum(1 for f in fxs if f["match_type"] == g)
            assert count == 6, f"{g} has {count} matches, expected 6"

        # Standings: 48 entries, all zero
        st = requests.get(f"{BASE_URL}/api/standings", timeout=15).json()
        assert len(st) == 48, len(st)
        for s in st:
            assert s["played"] == 0
            assert s["points"] == 0

        # Verify some real WC2026 teams present
        all_teams = {f["home_team"] for f in fxs} | {f["away_team"] for f in fxs}
        for expected in ["Meksiko", "Brazil", "Argentina", "Inggris", "Jerman",
                         "Belanda", "Prancis", "Portugal", "Spanyol"]:
            assert expected in all_teams, f"missing team {expected}"

        # Dates within June 11-27, 2026 window
        for f in fxs:
            assert f["date"].startswith("2026-06-"), f["date"]
            day = int(f["date"].split("-")[2])
            assert 11 <= day <= 27, f["date"]


# ---------- Fixture validation (new types) ----------
class TestFixtureValidation:
    def test_grup_l_accepted(self, admin_session):
        payload = {"match_type": "Grup L", "date": "2026-06-12", "time": "20:00",
                   "home_team": "TEST_L1", "away_team": "TEST_L2",
                   "stadium": "X", "status": "scheduled"}
        r = admin_session.post(f"{BASE_URL}/api/fixtures", json=payload, timeout=15)
        assert r.status_code == 200, r.text
        admin_session.delete(f"{BASE_URL}/api/fixtures/{r.json()['id']}", timeout=15)

    def test_32_besar_accepted(self, admin_session):
        payload = {"match_type": "32 Besar", "date": "2026-06-28", "time": "20:00",
                   "home_team": "TEST_K1", "away_team": "TEST_K2",
                   "stadium": "X", "status": "scheduled"}
        r = admin_session.post(f"{BASE_URL}/api/fixtures", json=payload, timeout=15)
        assert r.status_code == 200, r.text
        admin_session.delete(f"{BASE_URL}/api/fixtures/{r.json()['id']}", timeout=15)

    def test_invalid_match_type_rejected(self, admin_session):
        payload = {"match_type": "Grup M", "date": "2026-06-12", "time": "20:00",
                   "home_team": "TEST_A", "away_team": "TEST_B",
                   "stadium": "X", "status": "scheduled"}
        r = admin_session.post(f"{BASE_URL}/api/fixtures", json=payload, timeout=15)
        assert r.status_code == 400

    def test_unauthorized_create_fixture(self):
        r = requests.post(f"{BASE_URL}/api/fixtures",
                          json={"match_type": "Grup A", "date": "2026-06-12",
                                "time": "20:00", "home_team": "x", "away_team": "y"},
                          timeout=15)
        assert r.status_code == 401


# ---------- Results + standings auto-update ----------
class TestResultsAndStandings:
    def test_negative_score_rejected(self, admin_session):
        # Create scratch fixture
        payload = {"match_type": "Grup A", "date": "2026-06-12", "time": "20:00",
                   "home_team": "TEST_NEG_A", "away_team": "TEST_NEG_B",
                   "stadium": "T", "status": "scheduled"}
        r = admin_session.post(f"{BASE_URL}/api/fixtures", json=payload, timeout=15)
        fid = r.json()["id"]
        try:
            r = admin_session.post(f"{BASE_URL}/api/results",
                                   json={"fixture_id": fid, "home_score": -1,
                                         "away_score": 0}, timeout=15)
            assert r.status_code == 400
        finally:
            admin_session.delete(f"{BASE_URL}/api/fixtures/{fid}", timeout=15)


# ---------- Generate Knockout ----------
class TestGenerateKnockout:
    def test_generate_unauthenticated(self):
        r = requests.post(f"{BASE_URL}/api/admin/generate-knockout", timeout=15)
        assert r.status_code == 401

    def test_generate_400_when_not_all_finished(self, admin_session):
        """Right after fresh seed at least some matches are scheduled -> 400."""
        # Re-seed to ensure unfinished state
        admin_session.post(f"{BASE_URL}/api/admin/seed-worldcup", timeout=30)
        r = admin_session.post(f"{BASE_URL}/api/admin/generate-knockout", timeout=15)
        assert r.status_code == 400
        assert "belum" in r.json().get("detail", "").lower()

    def test_generate_creates_16_r32_after_all_finished(self, admin_session):
        """Submit results for all 72 group matches, then generate-knockout."""
        # Re-seed clean
        admin_session.post(f"{BASE_URL}/api/admin/seed-worldcup", timeout=30)
        fxs = requests.get(f"{BASE_URL}/api/fixtures", timeout=15).json()
        assert len(fxs) == 72

        # Submit deterministic results: home wins 2-1 for all 72 matches.
        # This produces no draws; tie-breakers fall to alphabetical team name.
        for i, f in enumerate(fxs):
            # Vary slightly so 3rd-place ranking is deterministic via GD/GF
            hs = 2 if i % 3 != 0 else 3
            ascore = 1 if i % 3 != 0 else 0
            r = admin_session.post(f"{BASE_URL}/api/results",
                                   json={"fixture_id": f["id"],
                                         "home_score": hs,
                                         "away_score": ascore}, timeout=15)
            assert r.status_code == 200, f"result post failed: {r.text}"

        # All finished -> generate-knockout should succeed
        r = admin_session.post(f"{BASE_URL}/api/admin/generate-knockout", timeout=30)
        assert r.status_code == 200, r.text
        data = r.json()
        assert data["matches_created"] == 16
        assert data["qualified_teams"] == 32

        # GET knockout
        ko = requests.get(f"{BASE_URL}/api/knockout", timeout=15).json()
        r32 = [k for k in ko if k["round"] == "32 Besar"]
        assert len(r32) == 16, len(r32)

        # 32 unique teams in pairings
        teams_in_r32 = set()
        for m in r32:
            teams_in_r32.add(m["home_team"])
            teams_in_r32.add(m["away_team"])
        assert len(teams_in_r32) == 32, f"got {len(teams_in_r32)} unique teams"

        # All scheduled
        for m in r32:
            assert m["status"] == "scheduled"
            assert m["home_score"] is None

    def test_score_on_r32_match_moves_to_results(self, admin_session):
        ko = requests.get(f"{BASE_URL}/api/knockout", timeout=15).json()
        r32 = [k for k in ko if k["round"] == "32 Besar" and k["status"] == "scheduled"]
        assert len(r32) >= 1, "Need R32 fixtures from prior test"
        match = r32[0]

        r = admin_session.post(f"{BASE_URL}/api/results",
                               json={"fixture_id": match["id"],
                                     "home_score": 1, "away_score": 0}, timeout=15)
        assert r.status_code == 200

        results = requests.get(f"{BASE_URL}/api/results", timeout=15).json()
        assert any(x["id"] == match["id"] and x["status"] == "finished"
                   for x in results)

        ko2 = requests.get(f"{BASE_URL}/api/knockout", timeout=15).json()
        row = next(k for k in ko2 if k["id"] == match["id"])
        assert row["status"] == "finished"
        assert row["home_score"] == 1
        assert row["away_score"] == 0
