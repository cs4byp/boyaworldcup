"""Backend API tests for World Cup 2026 PokerBOYA app (12 groups, 48 teams).

Iteration 4 additions:
- POST /api/admin/generate-next-round (auto progression R32->R16->QF->SF->Final + 3rd Place)
- generate-knockout length guards
- WIB times in seed (23:00, 02:00, 05:00, 08:00)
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
WIB_TIMES = {"23:00", "02:00", "05:00", "08:00"}


@pytest.fixture(scope="session")
def admin_session():
    s = requests.Session()
    r = s.post(f"{BASE_URL}/api/auth/login",
               json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD}, timeout=15)
    assert r.status_code == 200, f"login failed {r.status_code} {r.text}"
    return s


def _score_all_pending(session, target_round=None):
    """Submit deterministic results for all scheduled fixtures of target_round (or all if None)."""
    fxs = requests.get(f"{BASE_URL}/api/fixtures", timeout=15).json()
    pending = [f for f in fxs if f["status"] == "scheduled"
               and (target_round is None or f["match_type"] == target_round)]
    for i, f in enumerate(pending):
        hs = 2 if i % 3 != 0 else 3
        ascore = 1 if i % 3 != 0 else 0
        r = session.post(f"{BASE_URL}/api/results",
                         json={"fixture_id": f["id"], "home_score": hs,
                               "away_score": ascore}, timeout=15)
        assert r.status_code == 200, r.text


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


# ---------- Seed + WIB times ----------
class TestSeedWIB:
    def test_seed_creates_72_fixtures_with_wib_times(self, admin_session):
        r = admin_session.post(f"{BASE_URL}/api/admin/seed-worldcup", timeout=30)
        assert r.status_code == 200
        assert r.json()["fixtures_created"] == 72

        fxs = requests.get(f"{BASE_URL}/api/fixtures", timeout=15).json()
        assert len(fxs) == 72
        for f in fxs:
            assert f["time"] in WIB_TIMES, f"non-WIB time {f['time']}"


# ---------- Generate-knockout length guard ----------
class TestGenerateKnockoutGuards:
    def test_400_when_unfinished(self, admin_session):
        admin_session.post(f"{BASE_URL}/api/admin/seed-worldcup", timeout=30)
        r = admin_session.post(f"{BASE_URL}/api/admin/generate-knockout", timeout=15)
        assert r.status_code == 400
        assert "belum" in r.json().get("detail", "").lower()

    def test_generate_r32_happy_path_wib(self, admin_session):
        admin_session.post(f"{BASE_URL}/api/admin/seed-worldcup", timeout=30)
        _score_all_pending(admin_session)

        r = admin_session.post(f"{BASE_URL}/api/admin/generate-knockout", timeout=30)
        assert r.status_code == 200, r.text
        assert r.json()["matches_created"] == 16

        # WIB check on R32
        ko = requests.get(f"{BASE_URL}/api/fixtures", timeout=15).json()
        r32 = [f for f in ko if f["match_type"] == "32 Besar"]
        assert len(r32) == 16
        for m in r32:
            assert m["time"] in WIB_TIMES


# ---------- Generate Next Round progression ----------
class TestGenerateNextRound:
    def test_unauthenticated(self):
        r = requests.post(f"{BASE_URL}/api/admin/generate-next-round", timeout=15)
        assert r.status_code == 401

    def test_400_when_r32_unfinished(self, admin_session):
        # State should have R32 from prior test, mostly scheduled
        r = admin_session.post(f"{BASE_URL}/api/admin/generate-next-round", timeout=15)
        assert r.status_code == 400
        assert "belum selesai" in r.json().get("detail", "").lower()

    def test_progress_r32_to_r16(self, admin_session):
        _score_all_pending(admin_session, "32 Besar")
        r = admin_session.post(f"{BASE_URL}/api/admin/generate-next-round", timeout=15)
        assert r.status_code == 200, r.text
        data = r.json()
        assert data["next_round"] == "16 Besar"
        assert data["matches_created"] == 8

        fxs = requests.get(f"{BASE_URL}/api/fixtures", timeout=15).json()
        r16 = [f for f in fxs if f["match_type"] == "16 Besar"]
        assert len(r16) == 8
        for m in r16:
            assert m["time"] in WIB_TIMES
            assert m["status"] == "scheduled"

    def test_idempotent_r16(self, admin_session):
        # Call again without scoring R16 -- should NOT duplicate, should return 400 (no eligible round)
        r = admin_session.post(f"{BASE_URL}/api/admin/generate-next-round", timeout=15)
        # Either 400 (no eligible round) since R16 exists but not finished
        assert r.status_code == 400
        fxs = requests.get(f"{BASE_URL}/api/fixtures", timeout=15).json()
        r16 = [f for f in fxs if f["match_type"] == "16 Besar"]
        assert len(r16) == 8, "R16 must not be duplicated"

    def test_progress_r16_to_qf(self, admin_session):
        _score_all_pending(admin_session, "16 Besar")
        r = admin_session.post(f"{BASE_URL}/api/admin/generate-next-round", timeout=15)
        assert r.status_code == 200
        assert r.json()["next_round"] == "Perempat Final"
        assert r.json()["matches_created"] == 4

    def test_progress_qf_to_sf(self, admin_session):
        _score_all_pending(admin_session, "Perempat Final")
        r = admin_session.post(f"{BASE_URL}/api/admin/generate-next-round", timeout=15)
        assert r.status_code == 200
        assert r.json()["next_round"] == "Semi Final"
        assert r.json()["matches_created"] == 2

    def test_progress_sf_to_final_with_third_place(self, admin_session):
        _score_all_pending(admin_session, "Semi Final")
        # Capture SF losers
        fxs = requests.get(f"{BASE_URL}/api/fixtures", timeout=15).json()
        sf = [f for f in fxs if f["match_type"] == "Semi Final"]
        sf_losers = []
        for m in sf:
            if m["home_score"] > m["away_score"]:
                sf_losers.append(m["away_team"])
            else:
                sf_losers.append(m["home_team"])

        r = admin_session.post(f"{BASE_URL}/api/admin/generate-next-round", timeout=15)
        assert r.status_code == 200, r.text
        data = r.json()
        assert data["next_round"] == "Final"
        # 1 Final + 1 Perebutan Juara 3 = 2 matches created
        assert data["matches_created"] == 2

        fxs2 = requests.get(f"{BASE_URL}/api/fixtures", timeout=15).json()
        final = [f for f in fxs2 if f["match_type"] == "Final"]
        third = [f for f in fxs2 if f["match_type"] == "Perebutan Juara 3"]
        assert len(final) == 1
        assert len(third) == 1
        # Third-place teams are SF losers
        third_teams = {third[0]["home_team"], third[0]["away_team"]}
        assert third_teams == set(sf_losers), f"expected {sf_losers}, got {third_teams}"

    def test_400_when_nothing_to_generate(self, admin_session):
        r = admin_session.post(f"{BASE_URL}/api/admin/generate-next-round", timeout=15)
        assert r.status_code == 400
        assert "tidak ada" in r.json().get("detail", "").lower()
