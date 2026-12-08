# KAIREZ v0.4.0 — React & Royal Portrait release

## Delivered
- Replaced the previous DOM-string frontend with real React components. Individual modules for each guest, staff and control page, shared question/leaderboard/form/backdrop components and API service. The previous vanilla runtime is not used or included.
- React 18 + Vite project setup and JSX entry; locally runnable React 16 offline rehearsal entry, with no CDN requests. The two entrypoints share component code.
- Faint replaceable portrait behind guest, staff and LED pages, with 0–45% opacity, crop position and neutral silhouette placeholder. Upload/delete restricted to admin, image validated and re-encoded, publicly visible intentionally. Blackout remains truly black. Branding refreshes every ~15 seconds.
- Seven activities, original role permissions, table codes, Show Desk, sound cues, moderation, judging, mosaic generation and editable question bank preserved. Backend schema unchanged except additive config fields; SQLite and polling remain.
- Optional guest QR and stopped-server backup tools, modern React multi-stage Dockerfile.

## Verification
- 4 pytest tests passed (3 inherited integration tests, including 100-captain burst, and new background endpoint/validation test).
- React JS syntax check and Python compilation passed.
- Chromium DOM test passed using the included React runtime and TestClient HTTP bridge: mobile home, table join, quiz, answer/reveal, blessings, moderation, branding, actual multipart portrait upload/reset, guest photo upload, Show Desk preview/launch, LED blackout/restore, leaderboard and keyboard controls. Screenshots from the bridge use the illustrative silhouette via a data URI.
- Direct Chromium network navigation and npm registry access blocked by environment. Modern npm/Vite build, native HTTP browser navigation, real photo fetching in browser, video/sound playback, physical fullscreen, real mobile devices and venue capacity still require testing. No npm lockfile supplied. The old bundled runtime is for offline rehearsal, not recommended for public production. No actual couple image or private invitation data is included.

## Upgrade from v0.3.0
Stop the old server. Back up its complete data directory. Extract into a new folder; point KAIREZ_DATA at a **copy** of existing data if retaining configuration. Never run two versions against the same database. Existing `wedding.json` loads with default background opacity/position when absent. Use a fresh live database for the wedding; do not migrate rehearsal guest entries. Build with `npm install` then `npm run build`; FastAPI serves the modern output automatically. Until then, the included offline React runtime can be used for isolated rehearsal. Read README.md and REPLACE_CONTENT.md.

## Release gate
Run modern build, check all 15 routes in real browsers, test image and film playback, test network at venue, approve media and question content, restore backup on spare host, and rehearse MC cues. Keep previous tested version available as rollback. Do not expose unreviewed MVP directly to the internet.

- QR and backup helpers completed smoke checks using a disposable fixture. Full restore rehearsal is still required.
