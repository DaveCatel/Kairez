# KAIREZ v0.5.1 — Repository organization patch

This release reorganizes v0.5.0 without changing its seven wedding experiences, invitation-inspired palette, API contracts, or database schema.

- Python application, content, tests and tools now reside in `backend/`.
- React source resides in `frontend/src/`: components, activity pages, staff and control pages, shared API service, styles and entry points. npm and Vite are configured inside `frontend/`.
- `npm run build` generates `frontend/dist/`; FastAPI serves it at startup. Restart FastAPI after building. The offline rehearsal entry remains available when no modern build exists. Only frontend asset directories are mounted publicly; backend files and data are not exposed as static files.
- Dockerfiles use the repository root build context; Compose defaults to the modern frontend. An optional rehearsal override uses a distinct data volume and bundled React runtime.
- README, frontend architecture, replacement guide and eight-page operations manual reflect the new paths. Archived historical notes and the original requirements are retained for reference, not current setup instructions.

## v0.5.1 verification

- `cd backend; python -m pytest -q tests/test_system.py tests/test_background.py tests/test_layout.py`: **5 passed**, including the retained 100-captain API burst and new static route, relative import, staff-display redirect and private-path tests.
- `cd frontend; npm run check`: passed `.js` syntax checks.
- `cd backend; python tests/browser_dom.py`: passed real Chromium React rendering and isolated API bridge integration after relocation.
- The eight-page updated operations manual was rendered and visually inspected.
- npm registry DNS is unavailable (`EAI_AGAIN`); React 18/Vite build and Docker build remain unverified here. The included React 16 rehearsal runtime is not a substitute for a modern production build. Actual network, devices, LED, audio and approved wedding media still require venue testing.

## Upgrade

Stop the old server and copy its entire data directory to a safe backup. Transfer the approved data to `backend/data/` or set `KAIREZ_DATA` to an absolute path. No migration required for v0.5.0 data. Do not overwrite an existing new data directory, and never move rehearsal submissions into production. Install dependencies in their respective folders and follow the root README.

---

# Previous release: v0.5.0 — Royal visual refinement and operations release

## Changes
- New warm royal gold/champagne/ivory/deep espresso palette, double-line ornamental frame, stronger serif hierarchy, responsive guest cards, improved focus and reduced-motion rules. Both React entry points load `frontend/src/styles/invitation-theme.css`.
- Invitation source: https://kairos-pharez.pages.dev/ (royal wording and decorative gold bow inspected; stylesheet unavailable). Exact original colour values have not been verified. This is an invitation-inspired approximation. Centralized tokens allow adjustment once official values arrive.
- Replaceable faint background photograph remains managed through Content Studio. The packaged placeholder is a silhouette, not a real photograph of the couple.
- New `/help` guest guide, status indicator and stale-state submission safeguards. API timeouts provide explicit retry guidance. Initial LED remains black until event state loads. Existing signal interruption indicator and remote blackout retained.
- Moderation now defaults to pending and supports status filtering and pending counts. Photo thumbnails lazy-load.
- Judge entries return the current judge's saved scores; empty score inputs require deliberate entry, administrators cannot submit scores, and score status is shown.
- Eight-page Word operations manual included. Covers server, admin, operator, LED, MC, moderators, judges, captains, guests, backup and incident procedures.

## Verification (8 December 2026)
- `npm run check`: passed React JavaScript syntax checks.
- `python -m pytest -q tests/test_system.py tests/test_background.py`: 4 passed, including 100 concurrent table-captain submissions in the existing burst test, role enforcement, privacy, judging, saved score retrieval, background portrait, blackout and database persistence.
- `python tests/browser_dom.py`: passed in Chromium with isolated backend bridge, including guest portal and guide, quiz, blessings, moderation status filter, branding and portrait replacement, photo upload, Show Desk, LED blackout/restore and leaderboard.
- Preview images from the tested offline React runtime use synthetic data. Browser bridge is not a direct HTTP, media playback or network load test. New stale-connection states and judge score entry need a venue/browser rehearsal; saved-score retrieval covered by API tests.
- Modern React 18/Vite and Docker builds remain unverified in this environment; build and test on the development machine. Physical LED, AV, phone compatibility, guest Wi-Fi and production content still pending. Not a security audit or production capacity guarantee.

## Upgrade
Stop v0.4.0, back up its complete data directory and preserve it separately. Extract this release into a new folder. Configure `KAIREZ_DATA` to point at a copied, approved data directory if upgrading; use a clean live database if still rehearsing. Rebuild the modern frontend with `npm install` and `npm run build` and restart FastAPI. Existing schema is compatible. Keep rehearsal watermark enabled until all content is approved. Never copy sample submissions into the wedding database. Use the operations manual for the rehearsal and final release gate.
