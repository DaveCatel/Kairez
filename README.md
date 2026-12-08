# KAIREZ — The Royal Wedding Experience

**Version 0.5.1 — Repository organization patch (same v0.5.0 experiences)**  
Kairos & Pharez · 12 December 2026 · *Opportune Breakforth Time*  
Two Hearts. One Covenant. One Throne. One Legacy.

This repository implements an upgraded working version of the seven experiences in `docs/REQUIREMENTS.md`. It is a standalone companion to the wedding invitation; no access to the invitation's guest passes or RSVP records is needed. The invitation wording and gold decorative ribbon were verified. The original stylesheet was not accessible; the new warm gold/champagne/ivory/deep-dark palette is an approximation, not an exact colour match. Edit centralized tokens in `frontend/src/styles/invitation-theme.css` after the designer supplies verified colours.

See `docs/RELEASE_NOTES.md` for the new features and verified tests, and **`docs/REPLACE_CONTENT.md` for the exact content replacement and disposable rehearsal procedure.**

## Recommended React/Vite setup (Windows)

Install Node.js 22+ and Python. From the project root, in terminal 1:

```powershell
cd frontend
npm install
npm run dev
```

In terminal 2 start the Python backend using the quick-start steps below. During development open `http://localhost:5173/`; Vite proxies `/api` to port 8000. To produce the modern React 18 production build:

```powershell
npm run build
```

Start/restart FastAPI and use `http://localhost:8000/`. FastAPI serves `frontend/dist/index.html` and its built assets after startup if present. Build first, then restart FastAPI. The Vite dev server is for development only; deploy the built bundle on the event server. No separate Node process or internet access is needed during the wedding after building.

**Important:** npm registry DNS was blocked in the build environment, so the modern npm installation and Vite build have not been executed here. The source has been exercised using the included genuine React 16.0/ReactDOM 16.0.1 offline rehearsal runtime. For the live deployment, build and retest with the declared React 18 dependencies; do not treat the old runtime as a modern production dependency. No npm lockfile has been generated; commit one after a successful install.

## Upgrade from v0.5.0

Stop the old server. Back up the entire old `data/` directory (or custom `KAIREZ_DATA` path). Copy it into the new `backend/data/` before starting the backend, or point `KAIREZ_DATA` at the existing directory using an absolute path. Do not overwrite a newly created database or reuse rehearsal data for production. Schema and API routes are unchanged. Keep the original archive until you have tested the new installation.

## Operations manual

Read `docs/KAIREZ_v0.5.1_Operations_Manual.docx` before rehearsal; it covers setup, administrator, show and LED operators, moderators, three judges, table captains, guests, incident response and shutdown.

## Portrait theme

Sign in as admin → `/admin/content` → **Replace background portrait**. Choose an approved JPEG/PNG/WebP image up to 8 MB. Set portrait opacity (0–45%; default 18%) and crop position in Wedding branding, then save. The background file is stored as `background.jpg` inside `KAIREZ_DATA`, re-encoded and stripped of EXIF. It is publicly readable by design. A neutral vector silhouette is shown until a real photograph is provided. The portrait appears behind guest, staff and LED pages; blackout hides it entirely. Existing open pages refresh branding approximately every 15 seconds. The separate mosaic target remains configured in Event Control.

## Backend quick start / offline React rehearsal (Windows PowerShell)

Extract the ZIP, open the `kairez` directory in VS Code and run from a fresh terminal:

```powershell
cd backend
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:KAIREZ_ADMIN_PASSWORD = 'REPLACE_WITH_A_LONG_UNIQUE_SECRET'
.\.venv\Scripts\python.exe -m uvicorn app:app --host 0.0.0.0 --port 8000 --workers 1
```

Use a genuinely strong, unique password rather than the example. The PowerShell environment variable lasts for that terminal session. To add roles, set `KAIREZ_OPERATOR_PASSWORD`, `KAIREZ_MODERATOR_PASSWORD`, `KAIREZ_JUDGE1_PASSWORD`, `KAIREZ_JUDGE2_PASSWORD`, `KAIREZ_JUDGE3_PASSWORD`, and `KAIREZ_DISPLAY_PASSWORD` in the same way before starting Uvicorn. The admin role cannot submit judge scores; assign three distinct judge accounts if using integrated judging. Missing password variables disable the corresponding role. No default credentials are created.

### Linux/macOS

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export KAIREZ_ADMIN_PASSWORD='REPLACE_WITH_A_LONG_UNIQUE_SECRET'
uvicorn app:app --host 0.0.0.0 --port 8000 --workers 1
```

### Docker

Copy `.env.example` to `.env` and fill in unique passwords; do not commit the file. From the project root run `docker compose up --build` (modern React). For isolated offline rehearsal, use `docker compose -f compose.yaml -f compose.rehearsal.yaml up --build`. The named volume persists the database and media. The Docker image has not been built in the supplied environment; verify on your machine. Use a single worker for this MVP.

## Routes

| Route | Use |
|---|---|
| `http://localhost:8000/` | Guest portal |
| `/help` | Guest participation guide |
| `/play` | Table captain quiz |
| `/vote` | Table-based compatibility vote |
| `/blessings` | Guest blessing form |
| `/photos` | Photograph upload |
| `/mosaic` | Mosaic progress |
| `/fortune` | Latest prize winner |
| `/story` | Film information |
| `/admin/content` | Administrator content studio |
| `/leaderboard` | Published quiz rankings |
| `/admin/login` | Staff login |
| `/admin/control` | Full control desk, question/prize/table setup, mosaic generation |
| `/admin/show` | Live Show Desk: preview, take live, lock/reveal, blackout and monitoring |
| `/admin/moderation` | Approve/reject blessings and photos |
| `/admin/judging` | Judge score entry |
| `/display` | Authenticated LED presentation screen |
| `/health` | Health check |

For another device on the venue network, use `http://SERVER_LAN_IP:8000/` rather than localhost. Allow inbound TCP 8000 on the host firewall **only on the trusted venue network**. Connect the control/LED machines by Ethernet; generate a QR code for the guest URL and separately distribute private captain codes. Check that guest devices can reach the host, while network ACLs prevent guest-to-guest access and management network access. Local Wi-Fi is not inherently secure: use a trusted HTTPS reverse proxy when feasible and set `KAIREZ_HTTPS=1` only when HTTPS works. Never expose this development build directly to the public internet. Use the browser's full-screen mode (F11) on the LED machine.

## First demonstration (10 minutes)

1. Open `/admin/login` as `admin`, then `/admin/control`. Generate 2 tables and save the private CSV immediately; plaintext codes are returned only at generation. Do not distribute the full CSV publicly. For the actual wedding use a clean database and actual table count (up to 150).
2. Open `/display` in another tab. Use the staff role `display` on a separate LED device, or admin for the local demo. Open `/play` on two separate phones or separate browser profiles (not two tabs of one profile). Enter each table's private code.
3. In Event Control select a ready quiz question and open it. Submit from the captain phones. Lock the question and reveal. Take `Leaderboard` live. The first accepted answer per table is final. Reopening a question is intentionally prohibited; create a replacement if necessary.
4. Open a poll from Event Control and visit `/vote` on the same captain devices. Lock and reveal; then publish the couple's responses. Kairos/Pharez labels are used instead of gender-dependent prompts.
5. Submit a blessing via `/blessings`. Approve in `/admin/moderation`. Take `Royal Blessing Wall` live. Private blessings never appear on the public feed.
6. Add a prize, mark occupied tables eligible, refresh the dashboard and confirm a draw. The server selects and persists a winner; a repeat request key returns the same draw. A subsequent new draw excludes previous winners. Mark as claimed when delivered.
7. Upload a test photo (with permission) via `/photos`. Approve it. Sign in as three judges in separate browser profiles to score official challenge entries. Load completed scores in the control dashboard. Approved photo display rotates entries; final awards are announced by the MC using verified results.
8. In the admin control dashboard upload the couple-approved target portrait, generate a mosaic, refresh until ready, review the preview and publish. At least one approved mosaic-consented photo is necessary. For the real event collect many photographs and use a 24×14 or 32×18 grid. Use 16:9-ish cropping; verify against the actual LED.
9. Copy the approved film to `backend/data/love-story.mp4` (or the configured data directory). With Docker, use `docker compose cp love-story.mp4 kairez:/tmp/love-story.mp4` then `docker compose exec kairez cp /tmp/love-story.mp4 /data/love-story.mp4`. Take `A Story Written by Grace` live and press play on the LED computer. Keep an independent local VLC backup.

## Architecture and deliberate MVP deviations

The frontend is now a React application, with individual activity pages and reusable UI components. The shared API remains FastAPI, SQLite WAL and state polling. TypeScript, PostgreSQL and WebSocket migration are intentionally deferred. React class components and `React.createElement` are used for compatibility with the bundled offline runtime; the Vite entry uses JSX and React 18 `createRoot`. Both entries share identical component source. No CDN dependencies at runtime.

```text
kairez/
├── backend/
│   ├── app.py                 # FastAPI, persistence, permissions, game logic
│   ├── mosaic.py              # Image processing
│   ├── requirements.txt
│   ├── content/               # Replaceable wedding configuration and media
│   ├── data/                  # Created at runtime (private, not committed)
│   ├── tests/                 # API and browser regression tests
│   ├── tools/                 # QR, backup and rehearsal utilities
│   ├── Dockerfile             # Offline rehearsal image
│   └── Dockerfile.react       # Modern React production image
├── frontend/
│   ├── package.json
│   ├── vite.config.js
│   ├── index.html
│   ├── src/
│   │   ├── main.jsx           # React 18 Vite entry
│   │   ├── main.js            # Offline rehearsal entry
│   │   ├── App.js             # Routing and shared state
│   │   ├── components/        # Shared UI and question components
│   │   ├── pages/guest/        # Guest experiences
│   │   ├── pages/staff/        # Login, content, moderation, judging
│   │   ├── pages/control/      # Show Desk and event configuration
│   │   ├── pages/Display.js    # LED presentation
│   │   ├── services/api.js     # Shared API client
│   │   └── styles/            # Shared theme and invitation colour tokens
│   ├── offline/              # Local React runtime and HTML fallback
│   ├── scripts/              # Frontend syntax checker
│   └── dist/                 # Generated by npm run build
├── docs/                     # Manual, specification and operator guide
├── compose.yaml
├── compose.rehearsal.yaml
├── .env.example
└── README.md
```

`backend/data/` is created at runtime; SQLite and processed photos persist here. Set `KAIREZ_DATA` to use another directory. Keep this folder off Git. Environment credentials are role-specific shared secrets for this single event; individual named staff accounts and MFA are not implemented. Staff login uses hashed random session tokens, same-site HTTP-only cookies, origin checks and basic process-local rate limits. This is not a comprehensive production security audit. Guest photo processing re-encodes JPEG and strips EXIF. Upload size is capped at 8 MB in application logic; configure a request body limit at the reverse proxy too. No raw HTML guest content is rendered.

For backups, stop the server and copy the whole data directory (database, media, target, film); restart and test restoration on a spare host. Do not simply copy a live SQLite DB without accounting for WAL. Export approved blessings and results using admin controls. Use private storage and delete unneeded guest content after the agreed retention period. There is no automatic cleanup job yet.

## Tests

Run Python tests from `backend/` and npm commands from `frontend/`.

```bash
pip install pytest httpx
python -m pytest -q tests/test_system.py tests/test_background.py tests/test_layout.py
cd ../frontend
npm run check
```

The integration tests use an isolated temporary data directory. The React Chromium DOM bridge test (`python tests/browser_dom.py`) passed but is not a real HTTP navigation or media playback test. It does not touch the wedding database. Optional browser smoke test: install `playwright`, install Chromium or point `CHROMIUM_PATH` to your executable, and run `python tests/browser_smoke.py`. Direct browser HTTP navigation is not verified in this build environment; run this script on a developer machine.

See `docs/SHOW_RUNBOOK.md` for the new live controls and `docs/history/HANDOFF.md` (historical) before deployment. Do not mistake a successful local test for production readiness at a crowded venue.

## Deployment helpers

Run Python helpers from `backend/`. Run Docker commands from the repository root.

- `python tools/backup_event.py --source data --destination backups/event-01 --server-stopped` copies the complete stopped-server data directory and writes a SHA-256 manifest. Keep the backup private.
- `pip install "qrcode[pil]"` then `python tools/create_qr.py --url http://192.168.88.10:8000/ --output KAIREZ_guest_QR.png` generates a public guest QR. Replace the example with your server's actual reachable LAN URL. Test by scanning from a phone. Never distribute captain codes in the public QR.
- `docker build -f backend/Dockerfile.react -t kairez:0.5.1 .` builds the React 18 bundle in a Node stage; the existing Dockerfile provides the offline rehearsal path. Neither Docker build was tested in this environment.
