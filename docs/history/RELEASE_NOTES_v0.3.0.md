# KAIREZ v0.3.0 — Show production release

## Changes from 0.2.0

- Dedicated `/admin/show` for admin/operator: persistent programme state, a private next-question preview, explicit start/lock/reveal/void controls, couple-response publishing, table counts, pending moderation counters, photo submission pause/resume, and a server connection freshness indicator. Existing full control, content, moderation and judging screens remain available.
- Emergency blackout is a persistent server-side overlay, independent of the underlying display mode. Switching activities or revealing results does not accidentally lift it. Restore displays the latest programme, not necessarily the screen that was visible when blackout began. Active deadlines, answers and uploads continue unless separately paused/locked. The feature is not a hardware kill switch: a disconnected LED cannot receive the command.
- Broadcast quiz and poll layout: high-contrast answer cards, live phase and countdown, animated reveal distributions, correct-answer highlighting, compatibility result display, and top-three podium with next two rankings. Existing scoring and draw semantics are unchanged. Ties retain the server's ranks; tied tables share rank rather than being falsely assigned distinct places.
- Local opt-in synthesized chimes on open, lock, reveal and draw. No external sound assets or copyrighted music included. LED shortcuts F (fullscreen), M (toggle sound), H (hide/show controls); sound defaults off on reload. Media playback remains manual; rehearse with sound operator.
- Network recovery: request timeouts (GET 8 seconds, normal write 30 seconds, multipart 90 seconds), LED signal interruption warning, show desk disables action buttons when status is stale. LED polling is approximately 0.9s; guest polls remain approximately 1.2s. No change to authoritative deadlines, scoring or data permissions. This is not a proven high-density network performance upgrade.
- No new Python or JavaScript dependencies. Existing SQLite schema receives an additive `blackout` column. All v0.2.0 sample content, replaceable branding, rehearsal utility and seven activities are preserved. Use a clean production data directory.

## Verification in the build environment

- `python -m pytest -q tests/test_system.py`: 3 passed, including existing 100-captain burst, scoring, privacy, photo and mosaic workflows, content replacement, blackout authorization, blackout persistence, question deadlines and programme restore.
- `node --check static/app.js`, `node --check static/show.js`, Python compilation: passed.
- `python tests/browser_dom.py`: passed in real Chromium using a TestClient fetch bridge (not actual HTTP navigation). Covered existing mobile and staff workflows, next-question preview, question launch, LED answer cards, blackout/restore, reveal, podium and H keyboard control. Screenshots captured from this browser test. Fullscreen and Web Audio must be validated on the physical output computer. Media transfer/playback and phone compatibility were not verified by this bridge.
- No actual wedding content, public deployment, venue testing or comprehensive security audit. Existing security and data-retention limitations remain. Direct HTTP browser smoke was attempted and Chromium returned `ERR_BLOCKED_BY_ADMINISTRATOR`; real HTTP browser navigation, real devices, network capacity, film playback, actual audio, LED dimensions and offline contingencies remain release gates. See `SHOW_RUNBOOK.md`.

## Upgrade

Stop v0.2.0. Copy its entire data directory while stopped to a secure backup. Extract v0.3.0 into a new folder; set `KAIREZ_DATA` to a **copy** of the previous data directory if preserving test/configuration data. Start with one worker; the migration runs automatically. Do not run two server versions against the same database. Roll back by restoring the pre-upgrade copy with the old application. For a real event use a fresh data directory, actual approved content and new role passwords. Do not import sample guest entries or publish the placeholder film/mosaic. Verify blackout is off before doors open.
