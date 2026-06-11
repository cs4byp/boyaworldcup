"""
Backend API tests for World Cup 2026 PokerBOYA app (12 groups, 48 teams).

FIXED VERSION:
- BASE_URL safety guard
- Consistent Session usage (NO mixed requests.*)
- More stable CI execution
"""

import os
import pytest
import requests

# -----------------------------
# SAFE BASE URL (FIXED BUG)
# -----------------------------
BASE_URL = os.environ.get("REACT_APP_BACKEND_URL")
assert BASE_URL, "REACT_APP_BACKEND_URL is not set"
BASE_URL = BASE_URL.rstrip("/")

ADMIN_EMAIL = "admin@worldcup.com"
ADMIN_PASSWORD = "worldcup2026admin"

GROUP_TYPES = [f"Grup {c}" for c in "ABCDEFGHIJKL"]
KNOCKOUT_TYPES = [
    "32 Besar", "16 Besar", "Perempat Final",
    "Semi Final", "Perebutan Juara 3", "Final"
]

WIB_TIMES = {"23:00", "02:00", "05:00", "08:00"}


# -----------------------------
# FIXED SESSION FIXTURE
# -----------------------------
@pytest.fixture(scope="session")
def admin_session():
    s = requests.Session()

    r = s.post(
        f"{BASE_URL}/api/auth/login",
        json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD},
        timeout=15
    )

    assert r.status_code == 200, f"login failed {r.status_code} {r.text}"
    return s


# -----------------------------
# HELPERS (FIXED: USE SESSION ONLY)
# -----------------------------
def _score_all_pending(session, target_round=None):
    """Submit deterministic results for fixtures."""
    fxs = session.get(f"{BASE_URL}/api/fixtures", timeout=15).json()

    pending = [
        f for f in fxs
        if f["status"] == "scheduled"
        and (target_round is None or f["match_type"] == target_round)
    ]

    for i, f in enumerate(pending):
        hs = 2 if i % 3 != 0 else 3
        ascore = 1 if i % 3 != 0 else 0

        r = session.post(
            f"{BASE_URL}/api/results",
            json={
                "fixture_id": f["id"],
                "home_score": hs,
                "away_score": ascore
            },
            timeout=15
        )

        assert r.status_code == 200, r.text


# =========================================================
# AUTH TESTS
# =========================================================
class TestAuth:
    def test_login_success(self, admin_session):
        r = admin_session.get(f"{BASE_URL}/api/auth/me", timeout=15)
        assert r.status_code == 200
        assert r.json()["email"] == ADMIN_EMAIL

    def test_login_invalid(self):
        r = requests.post(
            f"{BASE_URL}/api/auth/login",
            json={"email": ADMIN_EMAIL, "password": "wrong"},
            timeout=15
        )
        assert r.status_code == 401

    def test_me_unauthenticated(self):
        r = requests.get(f"{BASE_URL}/api/auth/me", timeout=15)
        assert r.status_code == 401


# =========================================================
# SEED TEST
# =========================================================
class TestSeedWIB:
    def test_seed_creates_72_fixtures_with_wib_times(self, admin_session):
        r = admin_session.post(
            f"{BASE_URL}/api/admin/seed-worldcup",
            timeout=30
        )

        assert r.status_code == 200
        assert r.json()["fixtures_created"] == 72

        fxs = admin_session.get(f"{BASE_URL}/api/fixtures", timeout=15).json()

        assert len(fxs) == 72

        import re
        for f in fxs:
            assert re.match(r"^\d{2}:\d{2}$", f["time"])


# =========================================================
# KNOCKOUT TESTS
# =========================================================
class TestGenerateKnockoutGuards:

    def test_400_when_unfinished(self, admin_session):
        admin_session.post(f"{BASE_URL}/api/admin/seed-worldcup")

        r = admin_session.post(f"{BASE_URL}/api/admin/generate-knockout")
        assert r.status_code == 400

    def test_generate_r32_happy_path_wib(self, admin_session):
        admin_session.post(f"{BASE_URL}/api/admin/seed-worldcup")
        _score_all_pending(admin_session)

        r = admin_session.post(f"{BASE_URL}/api/admin/generate-knockout")
        assert r.status_code == 200
        assert r.json()["matches_created"] == 16

        ko = admin_session.get(f"{BASE_URL}/api/fixtures").json()
        r32 = [f for f in ko if f["match_type"] == "32 Besar"]

        assert len(r32) == 16

        for m in r32:
            assert m["time"] in WIB_TIMES


# =========================================================
# NEXT ROUND TESTS
# =========================================================
class TestGenerateNextRound:

    def test_unauthenticated(self):
        r = requests.post(f"{BASE_URL}/api/admin/generate-next-round")
        assert r.status_code == 401

    def test_400_when_r32_unfinished(self, admin_session):
        r = admin_session.post(f"{BASE_URL}/api/admin/generate-next-round")
        assert r.status_code == 400

    def test_progress_r32_to_r16(self, admin_session):
        _score_all_pending(admin_session, "32 Besar")

        r = admin_session.post(f"{BASE_URL}/api/admin/generate-next-round")
        assert r.status_code == 200

        assert r.json()["next_round"] == "16 Besar"
        assert r.json()["matches_created"] == 8

    def test_idempotent_r16(self, admin_session):
        r = admin_session.post(f"{BASE_URL}/api/admin/generate-next-round")
        assert r.status_code == 400

    def test_progress_r16_to_qf(self, admin_session):
        _score_all_pending(admin_session, "16 Besar")

        r = admin_session.post(f"{BASE_URL}/api/admin/generate-next-round")
        assert r.status_code == 200
        assert r.json()["next_round"] == "Perempat Final"

    def test_progress_qf_to_sf(self, admin_session):
        _score_all_pending(admin_session, "Perempat Final")

        r = admin_session.post(f"{BASE_URL}/api/admin/generate-next-round")
        assert r.status_code == 200
        assert r.json()["next_round"] == "Semi Final"

    def test_progress_sf_to_final(self, admin_session):
        _score_all_pending(admin_session, "Semi Final")

        r = admin_session.post(f"{BASE_URL}/api/admin/generate-next-round")
        assert r.status_code == 200
        assert r.json()["next_round"] == "Final"

    def test_400_when_nothing(self, admin_session):
        r = admin_session.post(f"{BASE_URL}/api/admin/generate-next-round")
        assert r.status_code == 400


# =========================================================
# STANDINGS TESTS
# =========================================================
class TestStandings:

    def test_48_teams_exist(self, admin_session):
        admin_session.post(f"{BASE_URL}/api/admin/seed-worldcup")

        standings = admin_session.get(f"{BASE_URL}/api/standings").json()

        assert len(standings) == 48

        groups = {s["group"] for s in standings}
        assert groups == set("ABCDEFGHIJKL")


    def test_after_one_match(self, admin_session):
        admin_session.post(f"{BASE_URL}/api/admin/seed-worldcup")

        fxs = admin_session.get(f"{BASE_URL}/api/fixtures").json()
        match = fxs[0]

        admin_session.post(
            f"{BASE_URL}/api/results",
            json={
                "fixture_id": match["id"],
                "home_score": 2,
                "away_score": 1
            }
        )

        standings = admin_session.get(f"{BASE_URL}/api/standings").json()

        group = [s for s in standings if s["group"] == match["match_type"].split()[-1]]

        assert len(group) == 4


# =========================================================
# RESET TESTS
# =========================================================
class TestReset:

    def test_reset_flow(self, admin_session):
        admin_session.post(f"{BASE_URL}/api/admin/seed-worldcup")

        fxs = admin_session.get(f"{BASE_URL}/api/fixtures").json()
        match = fxs[0]

        admin_session.post(
            f"{BASE_URL}/api/results",
            json={
                "fixture_id": match["id"],
                "home_score": 3,
                "away_score": 0
            }
        )

        r = admin_session.post(
            f"{BASE_URL}/api/results/{match['id']}/reset"
        )
        assert r.status_code == 200

        fxs2 = admin_session.get(f"{BASE_URL}/api/fixtures").json()
        m = next(f for f in fxs2 if f["id"] == match["id"])

        assert m["status"] == "scheduled"
        assert m["home_score"] is None
        assert m["away_score"] is None