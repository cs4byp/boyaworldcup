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
        # Group fixtures use real WC2026 broadcast schedule (varied times); just verify HH:MM format
        import re
        for f in fxs:
            assert re.match(r"^\d{2}:\d{2}$", f["time"]), f"invalid time format {f['time']}"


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



# ---------- Iteration 5: Standings preservation + reset endpoint ----------
class TestStandingsPreservation:
    """All 4 teams in a group must remain in standings even after partial results
    (teams with 0 played show 0 stats)."""

    def test_seed_creates_48_teams_in_12_groups_all_zero(self, admin_session):
        r = admin_session.post(f"{BASE_URL}/api/admin/seed-worldcup", timeout=30)
        assert r.status_code == 200
        standings = requests.get(f"{BASE_URL}/api/standings", timeout=15).json()
        assert len(standings) == 48, f"expected 48 rows, got {len(standings)}"
        groups = {s["group"] for s in standings}
        assert groups == set("ABCDEFGHIJKL"), f"groups mismatch: {groups}"
        # Per-group count = 4
        for g in "ABCDEFGHIJKL":
            rows = [s for s in standings if s["group"] == g]
            assert len(rows) == 4, f"group {g} has {len(rows)} teams, expected 4"
            for row in rows:
                assert row["played"] == 0
                assert row["points"] == 0
                assert row["goals_for"] == 0
                assert row["goals_against"] == 0

    def test_standings_preserve_all_teams_after_one_match(self, admin_session):
        # Re-seed clean
        admin_session.post(f"{BASE_URL}/api/admin/seed-worldcup", timeout=30)
        fxs = requests.get(f"{BASE_URL}/api/fixtures", timeout=15).json()
        group_a = [f for f in fxs if f["match_type"] == "Grup A"]
        assert len(group_a) >= 1
        match = group_a[0]

        r = admin_session.post(f"{BASE_URL}/api/results",
                               json={"fixture_id": match["id"],
                                     "home_score": 2, "away_score": 1}, timeout=15)
        assert r.status_code == 200, r.text

        standings = requests.get(f"{BASE_URL}/api/standings", timeout=15).json()
        group_a_rows = [s for s in standings if s["group"] == "A"]
        assert len(group_a_rows) == 4, \
            f"Grup A must still have 4 teams after 1 match, got {len(group_a_rows)}"

        played = [s for s in group_a_rows if s["played"] == 1]
        zero = [s for s in group_a_rows if s["played"] == 0]
        assert len(played) == 2, f"expected 2 teams played, got {len(played)}"
        assert len(zero) == 2, f"expected 2 teams with 0 played, got {len(zero)}"

        # Winner / loser specifics
        winner = next(s for s in played if s["team"] == match["home_team"])
        loser = next(s for s in played if s["team"] == match["away_team"])
        assert winner["won"] == 1 and winner["points"] == 3
        assert loser["lost"] == 1 and loser["points"] == 0
        for s in zero:
            assert s["points"] == 0 and s["goal_diff"] == 0


class TestResetEndpoint:
    """POST /api/results/{fixture_id}/reset reverts a finished match to scheduled."""

    def test_reset_unauthenticated(self):
        # Use any fixture id
        r = requests.post(f"{BASE_URL}/api/results/nonexistent/reset", timeout=15)
        assert r.status_code == 401

    def test_reset_nonexistent_fixture(self, admin_session):
        r = admin_session.post(f"{BASE_URL}/api/results/nonexistent_id/reset", timeout=15)
        assert r.status_code == 404

    def test_reset_reverts_fixture_and_standings(self, admin_session):
        # Re-seed for clean state
        admin_session.post(f"{BASE_URL}/api/admin/seed-worldcup", timeout=30)
        fxs = requests.get(f"{BASE_URL}/api/fixtures", timeout=15).json()
        match = next(f for f in fxs if f["match_type"] == "Grup B")

        # Set a result
        r = admin_session.post(f"{BASE_URL}/api/results",
                               json={"fixture_id": match["id"],
                                     "home_score": 3, "away_score": 0}, timeout=15)
        assert r.status_code == 200

        # Verify it's finished
        fxs_after = requests.get(f"{BASE_URL}/api/fixtures", timeout=15).json()
        m_after = next(f for f in fxs_after if f["id"] == match["id"])
        assert m_after["status"] == "finished"
        assert m_after["home_score"] == 3

        # Reset it
        r = admin_session.post(f"{BASE_URL}/api/results/{match['id']}/reset", timeout=15)
        assert r.status_code == 200, r.text

        # Verify reverted
        fxs_reset = requests.get(f"{BASE_URL}/api/fixtures", timeout=15).json()
        m_reset = next(f for f in fxs_reset if f["id"] == match["id"])
        assert m_reset["status"] == "scheduled"
        assert m_reset["home_score"] is None
        assert m_reset["away_score"] is None

        # Standings: all 4 Grup B teams should be back to 0
        standings = requests.get(f"{BASE_URL}/api/standings", timeout=15).json()
        group_b = [s for s in standings if s["group"] == "B"]
        assert len(group_b) == 4
        for s in group_b:
            assert s["played"] == 0
            assert s["points"] == 0
            assert s["goals_for"] == 0
            assert s["goals_against"] == 0
