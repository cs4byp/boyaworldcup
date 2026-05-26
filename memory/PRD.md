# PokerBOYA World Cup 2026 Tracker

## Original Problem Statement
Build a public website to display World Cup 2026: fixtures, results, group standings, knockout phase. Admin panel for updating data, JWT auth. Manual input.

## Architecture
- Frontend: React (Public + Admin)
- Backend: FastAPI + MongoDB
- Auth: JWT httpOnly cookies

## Core Features Implemented (as of 2026-02-26)
- Public pages: Fixtures, Results, Standings, Knockout - no admin link visible
- Admin panel at `/admin` (auto-login screen if not authenticated)
- Single unified fixture model with `match_type` field
- **Auto-magic** on result input: fixture → results, recalculates group standings, updates knockout bracket
- Logo: PokerBoya (custom) + Russo One hero font with glow
- **Team flags**: flagcdn.com integration for 32 country flags
- **Seed Data button**: 1-click populate 32 teams × 8 groups × 48 group fixtures
- **Mobile responsive**: hamburger drawer sidebar in admin, adaptive grids

## URLs
- Public: `/`, `/results`, `/standings`, `/knockout`
- Admin: `/admin` + `/admin/matches`

## Admin Credentials
- Email: admin@worldcup.com
- Password: worldcup2026admin

## Match Types
- Group: Grup A, B, C, D, E, F, G, H
- Knockout: 16 Besar, Perempat Final, Semi Final, Perebutan Juara 3, Final

## Test Results
- Backend: 17/17 pytest tests passed
- Frontend: All public + admin pages render correctly with flags
- E2E: Seed → score input → standings/knockout auto-update verified

## Backlog (P1)
- Knockout fixtures: seed function for 16 Besar onward (after group stage finishes)
- Bracket connecting lines (visual)
- Match prediction/voting feature for fans
- Live score animation
- Bulk score input (CSV)
- Suppress harmless /api/auth/me 401 on public pages
