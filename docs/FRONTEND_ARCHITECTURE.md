# KAIREZ v0.4.0 — Frontend component map

The two entry points are `frontend/src/main.jsx` (React 18/Vite, recommended) and `frontend/src/main.js` (offline rehearsal runtime, loaded by `frontend/offline/index.html`). Both mount the same `App` and page components. No HTML-string rendering or legacy `innerHTML` page scripts are used. The browser is not authoritative for game state, deadlines, roles or scores.

## Component ownership

| File | Responsibility |
|---|---|
| `frontend/src/App.js` | Route-to-component mapping, session initialization, staff role checks, shared branding refresh, status messages |
| `components/ui.js` | Shell, backdrop, reusable controls, progress, rankings, base Page class and polling |
| `components/Question.js` | Shared guest and LED question rendering, answer states, timer, media, results |
| `pages/guest/Home.js` | Landing and links to activities |
| `pages/guest/Game.js` | Table captain join, quiz and poll participation |
| `pages/guest/Blessings.js` | Blessing form |
| `pages/guest/Photos.js` | Photo upload, preview and consent |
| `pages/guest/Mosaic.js` | Mosaic progress and published snapshot |
| `pages/guest/Info.js` | Fortune and film information |
| `pages/guest/Leaderboard.js` | Published rankings |
| `pages/staff/Content.js` | Editable branding, portrait, question bank and media checklist |
| `pages/staff/Moderation.js` | Content review |
| `pages/staff/Judging.js` | Photo score submission |
| `pages/staff/Login.js` | Staff sign-in |
| `pages/staff/QuestionFields.js` | Reusable question editor |
| `pages/control/ShowDesk.js` | Live production and emergency controls |
| `pages/control/Control.js` | Event setup, prizes, tables, uploads and exports |
| `pages/control/CoupleForm.js` | Capture couple responses |
| `pages/Display.js` | All LED display modes, connection status and local sound |
| `services/api.js` | HTTP transport, payload helpers, compression, CSV export |

Paths in the table are relative to `frontend/src/` except where written explicitly.

## Theme

- CSS shared by both entries: `frontend/src/styles/style.css` and `frontend/src/styles/react-theme.css`.
- `Backdrop` receives the shared branding object. A background layer is separate from foreground content, so opacity changes do not dim text/buttons. Use `background_position` for crop alignment and `background_opacity` for intensity. The opacity setting is limited to 45% to keep the foreground legible; validate with the real image and LED brightness.
- Guest portal and staff shell share the same backdrop; the LED component unmounts it on blackout.
- `GET /api/wedding` exposes branding and an image revision; `GET /api/wedding/background` serves the approved public portrait or illustrative silhouette. Admin-only `POST` (multipart `file`) and `DELETE` on `/api/admin/wedding/background` replace/reset it. The original photo is not stored; Pillow re-encodes and removes metadata.
- Real wedding portrait is distinct from `target.jpg` used for the mosaic. Never use a private image for the public background without permission.

## Development conventions

Keep API paths stable. Add features in the relevant page or extract a smaller component. Existing code uses React class components and `createElement` for the no-build rehearsal runtime. After the team verifies React 18 and commits a lockfile, new features may use JSX and hooks in the modern build; if doing so, retire or separately maintain the React 16 rehearsal entry. Do not add hooks to modules used by the old runtime. Keep server-side validation, role checks and moderation in FastAPI regardless of frontend rendering.

From `frontend/`, run `npm run check`, the API tests and the Chromium integration test after changing shared components. Run `npm install && npm run build` and real browser/phone tests before the live release. Do not run Vite development mode at the actual event. See README and RELEASE_NOTES for limits.

## v0.5.0 theme and usability

Both frontend entries load `frontend/src/styles/invitation-theme.css` after the existing styles. This contains the shared royal palette, responsive card and LED treatments, focus and reduced-motion styles. The guest guide lives in `pages/guest/Home.js` and is routed at `/help`. `LivePage` now tracks the last successful state fetch; game and submission pages disable new submissions while stale. Moderation filters by status; judging reloads each designated judge’s saved scores. No database migration is needed.
