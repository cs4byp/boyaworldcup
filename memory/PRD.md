# PokerBOYA World Cup 2026 Tracker

## Architecture
- Frontend: React (Public + Admin) | Backend: FastAPI + MongoDB | Auth: JWT httpOnly

## Core Features (final state)
- Public pages: Fixtures, Results (Coming Soon), Standings (12 grup), Knockout (Coming Soon)
- Admin at `/admin` (auto-login if not authenticated)
- **Real FIFA WC 2026 data**: 48 teams × 12 groups (A-L) × 72 group fixtures, June 11-July 19 2026
- **WIB times** in seed (23:00, 02:00, 05:00, 08:00) + "WIB" suffix in display
- **3 Admin actions** (Dashboard):
  - Seed Data: load real WC2026 data
  - Generate R32: top 2 each group + 8 best 3rd places
  - Next Round: auto-progress R32→R16→QF→SF→Final (+ auto Perebutan Juara 3)
- **Auto-magic** on score input: fixture→results, group standings recalc, knockout propagation
- **Team flags** via flagcdn.com (48 ISO codes)
- **Bracket connecting lines** between knockout rounds with green glow
- **Mobile responsive**: drawer sidebar, adaptive grids
- **Suppressed 401**: AuthContext skips /auth/me on non-admin routes

## Match Types
- Group: Grup A through Grup L (12)
- Knockout: 32 Besar, 16 Besar, Perempat Final, Semi Final, Perebutan Juara 3, Final

## Test Results
- Iteration 4: Backend 14/14 PASS, Frontend 100% PASS (next-round endpoint full progression chain verified)

## Admin Credentials
- admin@worldcup.com / worldcup2026admin

## Backlog (P1)
- Generate-next-round seeded bracket pairing (vs current insertion order)
- Knockout draw → 400 instead of silent home-team win (consider validation)
- Refresh token endpoint (currently issued but unused)
- Set cookies secure=True for HTTPS production

## Changelog
- 2026-06-09: **Logo public** → klik buka https://pokerboya.shop/boya di tab baru (target=_blank)
- 2026-06-09: **Standings bug fix** — semua tim dalam grup tetap muncul (0 stat) saat hanya sebagian match yang sudah diinput skornya, sesuai konsep livescore
- 2026-06-09: **Reset/Batalkan Skor** endpoint baru `POST /api/results/{id}/reset` + tombol merah di admin score modal untuk match yang sudah finished (revert ke status scheduled + recalc standings)
- 2026-06-09: **Edit skor** — judul modal otomatis berubah dari "Input Skor" → "Edit Skor" untuk match yang sudah finished
- 2026-06-04: CORS multi-origin + cookie `secure=True` (fix admin login lintas-domain di production)
- 2026-05-26: Removed "Made with Emergent" badge from public/index.html (preview only — re-deploy required for prod)
- 2026-05-26: Verified real WC2026 schedule seed → 72 group fixtures, 12 groups, 48 teams, WIB-correct kickoff times (opening 12 Jun 02:00 WIB)

