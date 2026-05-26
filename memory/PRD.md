# PokerBOYA World Cup 2026 Tracker

## Original Problem Statement
Build a public website to display World Cup 2026: fixtures, results, group standings, knockout phase. Includes admin page for updating data. Admin login with username/password. Manual data input via admin panel.

## Architecture
- Frontend: React (Public pages + Admin panel)
- Backend: FastAPI + MongoDB
- Auth: JWT with httpOnly cookies

## Core Features Implemented
- Public pages: Fixtures, Results, Standings, Knockout (no admin link visible)
- Admin panel at `/admin` (login + dashboard + matches CRUD)
- Single unified "match" model with `match_type` field (Grup A-H or knockout stages)
- **Auto-magic on result input**:
  - Match disappears from Fixtures, appears in Results
  - If Group stage → group standings auto-recalculated
  - If Knockout → bracket auto-updated
- Logo: PokerBoya (custom uploaded)
- Hero title: "PokerBOYA WORLD CUP 2026" with Russo One font + green glow

## URLs
- Public: `/`, `/results`, `/standings`, `/knockout`
- Admin: `/admin` (auto-shows login if not authenticated)

## Admin Credentials
- Email: admin@worldcup.com
- Password: worldcup2026admin

## Match Types Available
- Group: Grup A, B, C, D, E, F, G, H
- Knockout: 16 Besar, Perempat Final, Semi Final, Perebutan Juara 3, Final

## Backlog (P1)
- Bulk import fixtures via CSV
- Team flags/logos
- Live score animation
- Mobile responsiveness fine-tuning
- Match prediction/voting feature
