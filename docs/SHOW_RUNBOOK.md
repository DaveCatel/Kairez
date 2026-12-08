# KAIREZ v0.3.0 — Live show operator runbook

## Roles and connections

- Show operator: `/admin/show` for questions, poll responses, modes, and emergency screen controls. Use a separate login/browser profile from guests; only admin/operator may use the desk.
- Full control operator: `/admin/control` for table setup, draws, mosaic snapshots and photo awards. Coordinate commands with the show operator; one person should be accountable for each cue. Avoid simultaneous conflicting control actions.
- LED operator: `/display` on the wired display computer. Sign in as display role, press F (fullscreen) or F11, optionally press M to unlock the synthesized sound cues, press H to hide controls. Confirm sound levels with the AV team, leave effects off during ceremony or film, and manually play question audio/video on cue. Sound is opt-in and resets after reload.
- MC: follow the cue sheet; request transitions from the show operator. Moderators and judges use separate accounts and browser profiles. Guests use `/` on their phones and table captains use their private table code.

## Live cue sequence (example, adapt with MC)

| Cue | Show Desk / full control action | MC action |
|---|---|---|
| Doors open | Welcome, open blessings/photos | Explain QR and voluntary participation |
| Warm-up | Full control: verify eligible tables, draw prize | Announce prize, call winner |
| Royal Arena | Preview selected unused question, confirm start | Read question; invite table discussion |
| Voting ends | Lock early if appropriate or wait for timer, then reveal | Announce answer and reaction |
| Arena break | Take Leaderboard live | Celebrate current scores (ties share ranks) |
| Meal | Take Blessing Wall live, allow submissions | Read selected blessings |
| Compatibility | Start poll, lock and reveal, publish couple responses | Couple raises paddles after voting |
| Love story | Take film mode live, LED operator manually plays | Introduce film; lower lights if safe |
| Portrait awards | Full control: publish approved, fully judged award | Announce winning table |
| Mosaic finale | Full control: review and publish approved snapshot | Introduce collective portrait |
| Closing | Welcome/thank-you; close submissions as agreed | Thank guests |

## Emergency blackout

The red button at the top of Show Desk hides the LED at the next successful display poll. It does not stop timers or voting. The LED must be connected; the desk's green status is the desk-to-server connection, not proof of LED connectivity. Restore programme removes the overlay. Commands from full control still update the underlying programme while blacked out. Blackout persists after restart. If the LED loses network, use the AV switcher or physical output controls; do not depend on remote blackout. Do not use the existing `Blackout` display mode in full control to clear the overlay; use Show Desk restore, then choose a visible mode if needed.

## Before show day

- Replace all sample questions, branding and placeholder media using `REPLACE_CONTENT.md`. Approve questions and answers with couple; check media timing, music permissions, guest consent, and spelling. Do not disable the rehearsal watermark until verified.
- Run separate rehearsal data, never the live database. Generate actual numbered tables/codes securely for production. Keep spare physical A/B/C/D answer cards, pre-exported slides, backup MP4 and prepared mosaic on a second device. Keep local copy of running order.
- Test at least 100 concurrent captains plus background polls and photo uploads under expected conditions. Do not assume the API test guarantees Wi-Fi capacity. Pause uploads if network is stressed. Test actual Android/iPhone network access, image formats, QR code access and photo compression. Verify switch/AP capacity and isolated guest access.
- Verify LED resolution/aspect ratio, long question text, font readability from the back row, audio playback and levels, fullscreen, keyboard control and manual backup switching. Keep screen controls hidden during show. Test blackout while question active and restore after reveal, and hardware fallback while display disconnected.
- Use unique role passwords; keep admin network/credentials protected, use trusted HTTPS where possible. Do not expose this MVP directly to the internet. Test restart/backup restoration, verify blackout off, and freeze code after dress rehearsal.

## Incident response

If show status is stale, stop issuing new software cues. If LED shows signal interruption, use independent offline presentation while checking the wired connection/server. Never rely on an old screen to represent new results. If an answer request times out, verify its recorded response before retrying. Draw retries must reuse the same request key; check draw history before initiating another draw. Do not restart or clear data just to resolve a display problem. If a question needs cancellation, void it with operator approval; it will not contribute points. Use physical participation if the app fails. Keep the wedding moving while technical staff troubleshoot separately.

## After event

Export approved blessings, results, draw records and approved media with appropriate access. Save the couple's keepsakes securely. Follow the agreed retention/deletion policy. Do not reuse guest photos for promotional content without permission.
