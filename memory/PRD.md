# PokerBOYA World Cup 2026 Tracker

## Architecture
- Frontend: React (Public + Admin)
- Backend: FastAPI + MongoDB
- Auth: JWT httpOnly cookies

## Core Features (current state as of 2026-02-26)
- Public pages: Fixtures, Results, Standings, Knockout (no admin link)
- Admin at `/admin` (auto-login screen if not authenticated)
- Single fixture model with `match_type` field
- **Official FIFA WC 2026 data**: 48 teams × 12 groups (A-L) × 72 group fixtures
- **Coming Soon** empty states on Results & Knockout
- **Seed Data** button: 1-click load real WC2026 official draw
- **Generate Knockout** button: auto-create Round of 32 from top 2 each group + 8 best 3rd places (validates all 72 group matches finished first)
- **Auto-magic** on result input: fixture → results, recalculates group standings, propagates to knockout
- **Team flags** via flagcdn.com for all 48 country codes
- **Bracket connecting lines** (CSS) between knockout rounds
- **Mobile responsive**: drawer sidebar, adaptive layouts

## Match Types
- Group: Grup A through Grup L (12 groups)
- Knockout: 32 Besar, 16 Besar, Perempat Final, Semi Final, Perebutan Juara 3, Final

## Test Results
- Iteration 3: Backend 18/18 PASS, Frontend 100% e2e PASS
- Verified: seed → score all 72 → generate R32 → 16 R32 matches with 32 unique qualified teams

## URLs
- Public: `/`, `/results`, `/standings`, `/knockout`
- Admin: `/admin`, `/admin/matches`

## Admin Credentials
- Email: admin@worldcup.com
- Password: worldcup2026admin

## Backlog (P1)
- Add unique constraint on (match_type, home_team, away_team) to avoid duplicates
- Auto-generate 16 Besar from R32 winners, then QF, SF, Final
- Match prediction/voting feature
- Suppress harmless /api/auth/me 401 on public pages
- Add length guards in generate-knockout pairing (currently assumes 12 winners exactly)
