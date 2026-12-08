# KAIREZ v0.2.0 — rehearsal-ready developer release

## Changes from v0.1.0

- Refined royal black/gold/ivory guest portal, mobile navigation, LED-safe typography, countdown progress bars, live response count and animated prize reveal. Separate prize and film information pages.
- Content Studio (`/admin/content`): edit wedding identity and theme, welcome text, photo goal, and rehearsal watermark; export, import, edit and delete unused questions. Used questions and their scores cannot be edited or deleted. The existing question media can be replaced in Event Control.
- 18 general quiz questions and 10 sample compatibility prompts. Personal answers, couple photographs, actual film, awards, names of sponsors and songs are not invented. The sample bank is not the final approved game programme.
- Operator metrics, table code reissue, photo preview/compression, distinct mosaic tile-use count, and publishing a fully scored approved photo as an award on the LED. Return to normal photo rotation by taking the Photos mode live again. A moderator withdrawing a photo also withdraws any public award and affected mosaic.
- Isolated rehearsal seed utility, clearly marked synthetic sample photos, sample prizes and blessings, a non-personal target design, five-second silent film placeholder and a generated mosaic preview.
- Existing SQLite data can be migrated in place by the additive startup migrations. Stop the old server and back up its entire data directory first. No old wedding content is automatically replaced. New sample question bank seeds only an empty question table; import it in Content Studio if desired.

## Verification

- `python -m pytest -q tests/test_system.py`: 2 passing tests, including 100 table answers in a burst of 20 concurrent workers, restart persistence, moderation, role restrictions, score privacy, draw retry, award publishing, mosaic consent and content editing/import/reissue.
- `node --check static/app.js` and Python compilation: passed.
- `python tests/browser_dom.py`: real Chromium DOM integration with a TestClient-backed fetch bridge, passed for mobile home, table join, operator quiz, answer/reveal, blessing moderation, LED blessing and content editing. This does not test live browser HTTP navigation, uploads, video playback or all browsers. Browser navigation to localhost was blocked by the sandbox, so `tests/browser_smoke.py` still needs to run on the team's machine.
- `tools/seed_rehearsal.py` with 24 synthetic photos: passed. Mosaic preview generated successfully. No real wedding data is included.

## Remaining release gates

Confirm final content and consent, staff roles, password management, actual LAN/HTTPS, phone browser behavior (especially iOS and HEIC conversion), 100 table captains plus guest polling and upload load, LED resolution, film sound/playback, projector/LED controls, independent offline backups, and full rehearsal with MC. A 100-answer API test is not a guarantee of network capacity for 1,000 guests. Table-based quiz and compatibility voting remain the default. Real-time updates still use polling, not WebSockets; stack remains HTML/CSS/JS, FastAPI and SQLite WAL, single worker. No cloud deployment, real invitation integration, production security audit, or automatic high-availability failover. The sample footage is not a wedding film. Use only actual approved data for live deployment.
