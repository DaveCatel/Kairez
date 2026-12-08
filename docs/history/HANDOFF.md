# KAIREZ 0.4.0 handoff

**Current release:** see `RELEASE_NOTES.md` and `SHOW_RUNBOOK.md` for v0.4.0 changes and new release gates. The inherited implementation and remaining tasks below remain relevant.

**Read `RELEASE_NOTES.md` and `REPLACE_CONTENT.md` first.** The sections below are retained as the historical v0.1.0 handoff and may describe already-resolved tasks.

# KAIREZ developer handoff — 0.1.0

## Verified in the build environment

- Python compilation and JavaScript syntax checks.
- One passing end-to-end FastAPI integration test exercising staff login and role restrictions, 100 generated tables, captain exclusivity, quiz deadlines, duplicate answer handling, answer confidentiality, scoring/reveal retries, compatibility poll and couple answers, public/private blessing separation, draw idempotency and repeat-winner exclusion, moderation and protected photo access, three-judge weighted scoring, mosaic preview/publish/withdrawal, a burst of 100 table answer requests with 20 concurrent workers, and persistence across application restart.
- Actual network throughput, physical LED readability, audio/video playback, mobile browser behavior and Docker deployment are **not verified**. Chromium automation was attempted but navigation to the local test server was blocked by environment policy. Run the browser smoke test and manual rehearsal on the team's machines.

## Implementation coverage

| Experience | Included | Remaining before the wedding |
|---|---|---|
| Royal Arena | Timed quiz, table codes, score calculation, leaderboard, image/MP3 attachment | Approved 18-question bank, media rehearsals, manual tie-break procedure |
| Two Hearts, One Mind | Table vote, percentages after reveal, recorded couple answers | Couple-approved 8–12 questions, physical paddles |
| Royal Blessing Wall | Private/public submissions, moderator, rotating LED display, separate JSON exports | Design final book, retention/withdrawal handling, moderation staffing |
| Royal Fortune Wheel | Secure random draw, eligible tables, persisted results, claim status | Actual prizes, full wheel animation optional; current display is a number/name reveal |
| A Story Written by Grace | LED video playback mode | Actual approved film, local player backup and rehearsal |
| Royal Portrait Challenge | Photo upload, consent, review, three judge scoring and rank view | Finalist/winner publication workflow currently manual; test real phone photo formats |
| One Love, Many Faces | Target upload, Pillow mosaic background thread, preview, publish, contribution count | Approved portrait, pre-generated fallback, representative 50/100/300 photo trials and print export |

## Day 1 assignments (7 Dec)

- Backend lead: run tests, review auth/session policy and concurrency invariants. Add deployment settings and backup/restore runbook.
- Frontend lead: manually test each route on Android/iPhone and a desktop. Polish controls and LED safe area; prioritize accessible, reliable UI. Fix any browser issues before expanding features. React migration is implemented; run the Vite build on a connected developer machine and retest before freezing.
- Creative lead: verify couple branding, gather photo/video/audio permissions, complete actual quiz and compatibility questions. No invented personal answers.
- Infrastructure lead: confirm LED resolution, staff devices, networking, DHCP capacity, power/UPS and firewall. Test from the actual guest VLAN.

## Day 2–3 priorities

1. P0: integrate approved content, test end-to-end browser flows, and rehearse question timing, reveal and LED transitions.
2. P0: add admin question editing/deletion for unused questions, bulk content import, recover/reissue table codes, explicit void reason and manual tied-score adjudication. Current UI supports creating questions, attaching media and voiding without a recorded reason, but not full editing/import or code reissue.
3. P0: add login/guest-session abuse protections at reverse proxy, staff session expiry/revocation UI, controlled exports, moderation queues with pagination and clear withdrawal procedures. Use HTTPS and ACLs for real event.
4. P1: test multiple concurrent uploads, browser-side compression if needed, mosaic with 50/100/300 approved sample photos, and produce a backup mosaic. JPEG/PNG/WebP accepted; HEIC currently unsupported. Use JPEG camera settings or convert before upload.
5. P1: add photo finalist/winner publishing, explicit mosaic unique-used count, and automatic snapshot refresh only if safely tested. Current system generates manually and stores input manifest count, not unique tiles actually used. Final output is a 100 px/tile JPEG, no separate print export. Thread-based worker is an MVP compromise; consider a process worker for intensive jobs.
6. P0: document offline slides, physical voting and prize draw, backup film and independent display operations. No automatic cloud failover or full offline service worker in this build.

## Release gates (10–11 Dec)

- Test with 100 physical/simulated captain clients and simultaneous device polling; measure latency, error rates and server resources on actual host. Test 500 lightweight guest sessions if planning that level of participation. The local API burst test is **not** proof of this capacity.
- Pause photos during quiz if bandwidth is constrained; test router/APs, phone reconnection, captive portal behavior, public IP vs LAN access and firewall.
- Test exact LED resolution, video and audio, moderation, role separation, timer expiry, retries and backups. Confirm all private/public consent handling.
- Full rehearsal with MC, screen operator and designated moderators. Freeze software after rehearsal; no feature changes on wedding day.

## Design choices and limitations

Single-event SQLite monolith with React frontend rather than the planned PostgreSQL/WebSocket stack; polling rather than push; sample content, not approved final content; shared role passwords rather than individually named staff; table-level voting only; manual tie-break and photo awards; manual mosaic generation, simple winner reveal. No invitation data integration. Publicly approved content and live state are accessible to the guest portal by design. Unapproved/private content is restricted. No external deployment, live URL, production credentials or real wedding photographs/video are included.
