# KAIREZ — The Royal Wedding Experience

**Product requirements, technical specification and implementation handoff**  
**Version:** 1.0 — Proposed MVP baseline  
**Prepared:** 7 December 2026  
**Event:** Kairos Lache & Pharez Uche | Saturday, 12 December 2026  
**Owner:** Technology Department  
**Audience:** Software developers, UI/UX designers, multimedia team, network engineers and event operators  
**Delivery target:** Production rehearsal and release freeze by 11 December 2026

---

## 1. Project overview

KAIREZ is the combination of **KAI**ros and Pha**REZ**. It is a mobile-first, interactive wedding entertainment platform designed to transform the royal reception into a participatory experience for approximately 500–1,000 guests.

Guests access the experience through a shared QR code, participate in games, send blessings, submit photographs and contribute to a collective wedding portrait. The Technology Department controls the live experience from a centralized operator dashboard, with a dedicated presentation interface for the venue's LED screen.

The platform is a companion to the digital invitation, not a replacement for it. It must not modify or duplicate the existing RSVP, personalized invitation, admission pass or seating-management system.

### 1.1 Objectives

- Entertain and involve guests of different ages and technical abilities.
- Deliver seven coordinated experiences through one branded interface.
- Preserve the dignity, faith-centred character and royal atmosphere of the wedding.
- Enable meaningful guest participation without installing an app or creating a conventional account.
- Provide reliable LED-screen presentation and real-time game control.
- Produce a digital collection of blessings, photographs and a commemorative mosaic for the couple.
- Deliver a stable MVP within five preparation days, with offline alternatives for critical activities.
- Keep the architecture reusable for future events without building unnecessary multi-tenant or commercial features now.

### 1.2 Event context and source

| Field | Value |
|---|---|
| Couple | Kairos Lache and Pharez Uche |
| Wedding date | Saturday, 12 December 2026 |
| Solemnization | 12:00 WAT, Dominion Church Global, Molyko, Buea |
| Reception | Believers Royal Auditorium, immediately after the church service |
| Expected guests | 500–1,000 (planning estimate) |
| Venue | Indoor reception |
| Main display | LED screen; native resolution to be confirmed |
| Preparation window | 7–11 December 2026 |
| Budget | Not yet confirmed; prioritize existing equipment and software |
| Delivery approach | Hybrid: custom application plus existing multimedia tools and offline backups |

**Branding and event reference:** [Kairos & Pharez — A Royal Wedding](https://kairos-pharez.pages.dev/). The personalized invitation provided by the project owner was reviewed on 7 December 2026. Its individual invitation query token is intentionally omitted from this team handoff. Do not embed or reuse personalized invitation links, guest passes or private invitation data in the public KAIREZ application.

---

## 2. Brand identity and design system

### 2.1 Theme

- **Product name:** KAIREZ
- **Full title:** KAIREZ — The Royal Wedding Experience
- **Wedding theme (from invitation):** Opportune Breakforth Time
- **Invitation's closing motto:** “Two Hearts. One Covenant. One Throne. One Legacy.”
- **Proposed platform tagline:** A Royal Celebration. A Shared Legacy.
- **Guest-facing call to action:** Celebrate · Participate · Remember

The invitation presents Kairos as opportune time and Pharez as breakforth, using royal chambers, covenant, honour, dignity and legacy as recurring concepts. KAIREZ should extend that experience into the reception using restrained, elegant royal styling. It should feel like a continuation of the wedding invitation rather than a generic arcade or event application.

### 2.2 Proposed visual direction

The invitation's textual theme was verified; the exact CSS, typefaces, artwork and colour values have not been independently inspected. The following tokens are a **proposed** implementation palette. Obtain the original brand assets or a screenshot from the invitation designer on Day 1 and adjust these tokens if necessary. Do not delay core development for branding refinements.

| Token | Proposed value | Use |
|---|---|---|
| `--color-bg` | `#101014` | Main dark background / LED canvas |
| `--color-surface` | `#202027` | Cards and control panels |
| `--color-gold` | `#D4B77D` | Primary accent, borders and headings |
| `--color-gold-deep` | `#9A783F` | Decorative accent on light surfaces |
| `--color-ivory` | `#F7F0E3` | Main text on dark background |
| `--color-muted` | `#C2B8A6` | Secondary text on dark background |
| `--color-paper` | `#FBF7EE` | Light guest forms and keepsakes |
| `--color-ink` | `#29241E` | Text on light surfaces |
| `--color-success` | `#80C49A` | Correct answers / success |
| `--color-danger` | `#F19A92` | Errors / rejected submissions |

Typography: an elegant serif for titles (e.g. Cinzel or Cormorant Garamond), and a readable sans-serif for content (e.g. Inter or system sans-serif). Bundle fonts locally or use fallback fonts; do not depend on an external font CDN at the event. Verify WCAG AA text contrast, and never communicate status through colour alone.

Design requirements:

- Use royal-inspired typography, restrained gold detailing, ivory, dark surfaces and approved portrait photography.
- Create a KAIREZ wordmark; use the approved couple monogram or crest only if supplied and authorized.
- Avoid excessive glitter, tiny text, distracting transitions, heavy background video and cartoonish game graphics.
- Design mobile-first; support 360 px width, large tap targets, clear loading/error states and slow connections.
- Default display canvas is 16:9; verify actual LED controller resolution and safe area. Use large readable text (e.g. 64 px headlines at 1080p), high contrast and no essential details at the edges.
- Use subtle transitions and locally stored sound effects, with reduced-motion support for guest devices. No automatic audio on guest phones.
- Use approved/licensed photographs, video, music, fonts and graphics only. Never scrape private invitation assets or guest information.

### 2.3 Branded activity names

| Selected activity | KAIREZ presentation name |
|---|---|
| Wedding Arena | The Royal Arena |
| Compatibility Challenge | Two Hearts, One Mind |
| Digital Blessing Wall | The Royal Blessing Wall |
| Wedding Fortune Wheel | The Royal Fortune Wheel |
| Digital Love Story Premiere | A Story Written by Grace |
| Wedding Photo Challenge | The Royal Portrait Challenge |
| Live Photo Mosaic | One Love, Many Faces |

Names are proposed presentation labels; internal module names remain stable. The owner may approve or change labels independently of the software.

---

## 3. Scope and release priorities

All seven activities are in scope. Priorities refer to implementation complexity, not whether the activity is delivered.

| Module | MVP priority | Delivery approach |
|---|---|---|
| Guest portal, event control, LED display | P0 | Custom |
| Royal Arena | P0 | Custom quiz engine; offline slides fallback |
| Compatibility Challenge | P0 | Reuse question/poll engine |
| Blessing Wall | P0 | Custom moderated text submission |
| Fortune Wheel | P0 | Custom draw logic and simple animation |
| Love Story Premiere | P0 | External video editor + local MP4 playback |
| Photo Challenge | P1 | Shared photo intake; manual judging fallback |
| Photo Mosaic | P1 | Pillow script/worker, interval snapshots; backup mosaic |
| Continuous animated mosaic, individual lucky draws, public photo voting | P2 | Optional only after all P0/P1 acceptance tests pass |

**Out of scope:** RSVP or access-control integration, payment processing, donation processing, AI photo generation, native mobile apps, public social feed, guest accounts/passwords, commercial multi-tenancy, complex analytics, and facial recognition. Do not add them during this release.

---

## 4. Users, access and interfaces

| Actor | Capabilities |
|---|---|
| Guest | Enter via shared QR code, vote, send blessings, upload photos with consent |
| Table captain | Submit one official quiz answer per table/question, represent the table in polls and photo entries |
| Administrator | Configure event, tables, questions, prizes, staff roles and exports |
| Event operator | Open/close questions, reveal results, switch LED modes, run draws |
| Moderator | Review blessings and photos; approve, reject or mark private as appropriate |
| Judge | Score approved photo entries, if judging UI enabled |
| Display operator | View protected presentation screen; use local media backup when needed |
| MC | Introduce activities and communicate cues to the event operator; no account required |

| Route | Audience / purpose |
|---|---|
| `/` | Guest welcome, activity navigation and event branding |
| `/play` | Captain join, current question, answer acknowledgement and score |
| `/vote` | Compatibility poll |
| `/blessings` | Blessing submission and receipt |
| `/photos` | Photo upload, category and permissions |
| `/mosaic` | Public progress count / approved snapshot |
| `/leaderboard` | Published rankings only |
| `/admin/login` | Staff authentication |
| `/admin/control` | Event operations, preview and take-live controls |
| `/admin/content` | Configure quiz, polls, tables, prizes and settings |
| `/admin/moderation` | Message and photograph queues |
| `/admin/judging` | Optional scoring interface |
| `/display` | Dedicated read-only LED presentation view |

### 4.1 Guest access model

A shared **KAIREZ experience QR code** points to the guest portal. This is separate from the invitation's personal Royal Pass QR code. Clearly label them differently. Staff may assist guests who do not own smartphones.

Guest portal creates an opaque server-issued session token, with optional display name. No compulsory phone number or email. Table captains enter a unique table code (not just a guessable table number) printed or distributed by protocol. Only one active captain lease per table; operator can revoke/reassign on request. Reconnecting on the same device restores the active session. The server must enforce captain permissions; hiding controls in the UI is insufficient.

**Planning assumption:** approximately 50–100 teams of ten people. Import actual table numbers and codes from an approved manual list/CSV; do not integrate with invitation data without explicit approval and documented API access.

---

## 5. Detailed activity requirements

### 5.1 The Royal Arena — Wedding Arena (P0)

**Goal:** a team-based game show engaging every reception table, with synchronized questions on the LED and captain phones.

| Round | Content | Questions |
|---|---|---:|
| 1 — Know the Couple | Approved facts about Kairos and Pharez | 4 |
| 2 — Scripture Masters | Bible and marriage trivia | 4 |
| 3 — Through the Years | Approved childhood photos and picture identification | 3 |
| 4 — Sound of Praise | Recognize gospel songs from authorized clips | 3 |
| 5 — Battle of Minds | Logic puzzles and visual riddles | 3 |
| 6 — Grand Finale | High-value question | 1 |
| Total | | 18 |

**Rules:** one valid submission per table/question; first accepted answer locks. Standard correct answers earn 100 points, final correct answer 200; incorrect or absent answers earn zero. Maximum 1,900 points. No speed bonus. Use 15–30 seconds per question (longer for audio/visual puzzles if configured). Rank by total points; tied teams share rank until an operator-run numerical estimation tiebreaker. Closest answer wins; equal distances trigger another tiebreaker. Operator may record the verified tiebreak outcome without altering standard points.

**Question states:** `READY -> OPEN -> LOCKED -> REVEALED -> COMPLETE`. Server controls deadline. A question may be `VOIDED` by authorized operator with an audit reason; void questions count for zero for every team. Use a fresh question ID for any replacement. Only one question/poll can accept answers at once.

**Operator sequence:** preview question/media -> show it and open timer -> lock automatically or manually -> reveal correct answer and response counts -> show leaderboard -> advance. Keep the correct answer and unpublished results off guest APIs until reveal. Server computes scores from stored accepted answers; reveal retries must not duplicate points.

**Phone:** lobby, table identity, four choices (or configured number), countdown, submitted/locked confirmation, revealed answer and published score. Recover current question after refresh; never imply an answer was accepted before server acknowledgement.

**LED:** large prompt/options/media, timer, response count (not individual choices), reveal, distribution and top teams. Audio plays from the presentation system, not phones.

**Content:** quiz questions require verified answers; obtain the couple's approval for personal content and media. Do not invent relationship details. Example scripture question: In 1 Corinthians 13:13, which of faith, hope and love is greatest? Answer: love.

**Duration:** approximately 25–30 minutes split into two rounds of programming. **Fallback:** locally stored question slides, paper A/B/C/D cards, manual score sheet and independent timer.

### 5.2 Two Hearts, One Mind — Compatibility Challenge (P0)

**Goal:** audience predicts the couple's answers in a lighthearted back-to-back paddle game.

Use one vote per table by default (reuses captain credentials and limits concurrent traffic). The operator may enable individual guest-session voting only after network/load tests. Clearly display whether results represent tables or individual sessions; anonymous sessions are not verified unique persons.

**Sequence:** MC reads question -> operator opens poll for 15–20 seconds -> lock -> display audience percentages and total votes -> couple raises paddles -> operator records each person's answer or skip -> reveal. Percentage denominator is valid accepted votes. No votes = display 'No votes yet', not invented percentages. Neither poll results nor couple answers are published before their corresponding reveal.

Suggested questions: who plans surprises, takes more photographs, starts dancing, remembers anniversaries, initiates family devotion, or writes longer love messages? Prepare 8–12 approved prompts. Both choose same person = 'In agreement'; different choices = 'Different perspectives'. No relationship scoring, embarrassing topics or judgments. No Arena points awarded.

**Duration:** 10–15 minutes. **Fallback:** raised hands or A/B cards, physical paddles and slides.

### 5.3 The Royal Blessing Wall (P0)

Guests submit optional display name, category (prayer, scripture, advice, congratulations), message (1–240 characters) and visibility (`PUBLIC` or `PRIVATE_COUPLE`). Default to private or require explicit visibility selection. Clearly explain that public approval permits LED display and keepsake inclusion; private messages are visible only to authorized staff and the couple. Confirm submission and moderation status, without publishing automatically.

Moderation states: `PENDING`, `APPROVED`, `REJECTED`. Visibility is a separate field; only `APPROVED + PUBLIC` messages may enter the display feed. Private messages can be reviewed for the private keepsake. Operator can pause or remove content immediately. Rotate selected messages every 8–12 seconds; no raw HTML, untrusted links, private messages or personal contact details on the LED. Rate-limit submissions and render escaped text.

Export authorized public/private messages separately as UTF-8 CSV or JSON, then format the couple's **Royal Book of Blessings** offline. Exclude rejected content and honour withdrawal requests where feasible.

**Duration:** open throughout reception; displayed only during approved breaks. **Fallback:** paper blessing cards and preapproved slides.

### 5.4 The Royal Fortune Wheel (P0)

Default to free table-based prize draws from a confirmed list of occupied, eligible tables. No purchase, donation, payment or gift required; this is entertainment, unrelated to invitation gift arrangements. Individual draw is optional P2 and must use a distinct opt-in eligible list.

Operator selects prize -> previews eligible count -> confirms draw -> server selects uniformly using a secure random choice -> persists winner and eligible-list snapshot (or equivalent auditable record) atomically -> LED animates to the stored winner -> operator marks claimed/unclaimed. Exclude previous winners by default within the configured draw series. For 50–100 tables, use rolling names/numbers instead of tiny wheel slices. An idempotency key prevents a retry creating a second winner. Any redraw requires an authorized reason, preserves original result and excludes ineligible/previously selected entries according to the draw policy. If no eligible entries remain, show a clear error.

**Duration:** 3–4 short draws (1–2 minutes each), subject to prize availability and MC schedule. **Fallback:** offline number draw and written winner log.

### 5.5 A Story Written by Grace — Digital Love Story Premiere (P0)

Produce a 5–7 minute cinematic tribute using existing video tools (CapCut, DaVinci Resolve or team preference). No custom editing system required.

| Segment | Approximate time | Content |
|---|---|---|
| Opening | 0:00–0:30 | KAIREZ titles; wedding theme |
| Individual journeys | 0:30–1:15 | Approved early photographs and milestones |
| Two paths converge | 1:15–2:30 | Verified story of how they met |
| Faith and love | 2:30–3:30 | Approved shared milestones |
| Voices of love | 3:30–5:30 | Short greetings from family, friends and diaspora |
| One covenant | 5:30–6:00 | Closing tribute and approved scripture |

Media team collects consented assets immediately, confirms story with designated representatives, uses authorized music and exports 1080p H.264/AAC MP4 (or tested venue format). Store on primary and backup playback computers. Operator previews and cues playback with the MC; `VIDEO` display mode may show a branded standby screen while local VLC/other tested player takes the LED output. Guest portal may show the activity title, not stream the film. Resume normal display on completion.

**Fallback:** local backup MP4 or prepared photo slideshow.

### 5.6 The Royal Portrait Challenge — Wedding Photo Challenge (P1)

Categories: The Joyful Table (happiest group photo); The Creative Heart (creative love-themed pose); Elegance in Unity (table portrait); The Joy of Celebration (candid joyful moment). One official entry per table per category. General guest mosaic contributions are independent of challenge eligibility.

**Upload:** select/take photo -> choose category and table (captain for official entry) -> preview -> independently consent to challenge display, mosaic use and private keepsake as applicable -> submit -> receive pending status. Person submitting must have permission from pictured people, including parent/guardian permission where appropriate for children. Never auto-publish photographs. No public raw-media directory or original image download endpoint.

**Processing:** accept JPEG/PNG/WebP, and HEIC only if tested conversion is available; otherwise guide guest to supported format. Browser resize to ~1600 px longest side and ~0.5–1 MB where practical. Server validates actual decoded format, size and pixel limits; normalize EXIF orientation, re-encode and strip metadata, store safe generated filename, create thumbnail; reject malformed/oversized files. Hard upload limit proposed: 5 MB; decoded limit: 20 megapixels. Enforce limits at proxy and application; use bounded upload queue/concurrency. Show retryable errors, and avoid duplicate entries on retries.

**Moderation:** `PENDING -> APPROVED/REJECTED`; apply consent-specific visibility. Approved challenge entry can be scored by three designated judges. Use one score per judge/entry and four 0–10 criterion ratings. Weighted score out of 100 = creativity × 3.5 + relevance × 3 + team participation × 2 + photographic quality × 1.5. Rank by average score across the same number of judges; break ties by creativity then designated head judge. If judging UI is not ready, use a spreadsheet/paper score sheet and operator imports or manually publishes verified winners. People's Choice poll is P2.

**Duration:** entries open 60–90 minutes, close before judging and finale. **Fallback:** designated photographers transfer approved images locally; judges score offline.

### 5.7 One Love, Many Faces — Live Photo Mosaic (P1)

**Goal:** reveal a portrait of Kairos and Pharez composed of approved wedding guest photographs, symbolizing a community celebrating one union.

Use an approved high-resolution target portrait from the media team. Photo challenge and individual submissions feed the same repository, but only approved photos with explicit mosaic permission may become tiles. Pre-collect consented fallback photographs before the event.

**MVP algorithm (Pillow + optional NumPy):**

1. Crop target portrait to the approved LED canvas; preserve subject framing.
2. Center-crop/resize each tile image to a common aspect ratio; cache its average RGB (or perceptual colour vector if implemented).
3. Divide the target into a configurable grid (start with 24×14 or 32×18, adjusting canvas/tile dimensions to the actual display).
4. Compute target cell average colours and select closest tile by squared Euclidean RGB distance. Penalize repeated use and avoid identical adjacent tiles where possible.
5. Compose the tiles into an output image; optionally apply modest target-image blending (e.g. 15–30%) to improve portrait recognition.
6. Save a screen-ready snapshot and a higher-resolution keepsake export. Store snapshot ID, timestamp, unique photo count, grid dimensions and asset path. Write atomically so display never reads a partial image.

Run generation in a separate process/worker or operator-invoked script, not the API request path. Cache approved thumbnails; allow at most one generation job at a time. Refresh snapshots every 3–5 minutes or on operator request. Avoid per-upload regeneration. Display actual counts of approved contributions and a configurable target; do not claim all images are unique when tiles are reused. If progress is shown as partially filled, use a separate fill/reveal mask rather than claiming colour matching is complete. A simple approved-photo collage/progress screen with periodic mosaic snapshots is sufficient for MVP.

When submissions close, freeze a consented input manifest and generate the final mosaic. Preview and approve it before public reveal. Allow moderator removal of a withdrawn photo from future snapshots and regenerate as appropriate. Prepare a pre-generated backup mosaic and a simple fallback portrait. If the backup is used, describe it accurately rather than presenting it as a completed live guest mosaic.

**Duration:** continuous collection; 2–3 minute finale. **Acceptance:** valid output from 50, 100 and 300 consented sample images; output reviewed on actual LED; no rejected/non-consented photo enters manifest.

---

## 6. System architecture

### 6.1 Recommended stack

| Layer | Technology / decision |
|---|---|
| Frontend | React + TypeScript + Vite; CSS/Tailwind per team's familiarity |
| API | FastAPI + Pydantic |
| Persistence | PostgreSQL, SQLAlchemy and Alembic migrations |
| Real-time | WebSocket state invalidation + REST snapshot/reconnect; polling fallback |
| Image processing | Pillow, optional NumPy; isolated worker/script |
| File storage | Persistent local volume, access-controlled derivatives |
| Reverse proxy | Nginx (SPA, API, WebSocket, upload limits) |
| Deployment | Docker Compose; single host and one API worker for MVP |
| Media | Local MP4/VLC or existing presentation software |
| Network | MikroTik, wired backbone, suitable dual-band APs |

Use a modular monolith, not microservices. One API worker is the proposed initial deployment because an in-memory WebSocket connection registry is process-local. Persist all authoritative state in PostgreSQL; never rely on the socket process for correctness. If scaling to multiple API workers, implement cross-process event distribution (e.g. Redis pub/sub) and test before release. Avoid extra infrastructure unless required. Pin tested dependency versions in lockfiles; avoid last-minute upgrades.

```mermaid
flowchart TD
    Guest[Guest phones / Table captains] --> LAN[Venue network]
    Staff[Staff laptops / tablets] --> LAN
    Display[LED presentation PC] --> LAN
    LAN --> Nginx[Nginx reverse proxy]
    Nginx --> Web[React static frontend]
    Nginx --> API[FastAPI modular monolith]
    API --> DB[(PostgreSQL)]
    API --> Media[(Persistent media storage)]
    Worker[Mosaic worker / operator script] --> DB
    Worker --> Media
    Playback[Local video / backup slides] --> Display
```

**Deployment choice:** prefer local-first if the actual venue Wi-Fi can serve expected participation; choose cloud instead if it is demonstrably more reliable. Pick one authoritative deployment after venue testing. Do not attempt untested dual-write or automatic cloud/local failover. Offline fallback consists of independent slides, video and documented manual processes. Use trusted HTTPS for authenticated staff and guest traffic where feasible; test certificates and DNS in advance. If secure network access cannot be provided, keep staff actions on a protected wired/local interface and do not expose sensitive content or credentials over unsecured guest Wi-Fi.

### 6.2 Shared event control engine

The event state coordinates all experiences. Exactly one primary LED mode is live, independently of which guest submissions are open.

`WELCOME | QUIZ | LEADERBOARD | POLL | BLESSINGS | DRAW | VIDEO | PHOTOS | MOSAIC | STANDBY`

Separate `preview` from `live`: choosing a mode does not take it live until explicitly confirmed. Separate `activity availability` from `display mode`: guests can submit blessings and photos while games are displayed, unless uploads are paused for network performance. Operator can take `STANDBY` immediately, pause uploads, stop a poll, void a quiz or remove unsafe content.

Persist live mode, active question/poll ID, phase, authoritative deadline, published content reference and monotonic state revision. Update in transactions and broadcast after commit. Clients ignore older revisions, fetch a full snapshot on startup/reconnect and resynchronize after missed events. Server uses UTC timestamps, presents local WAT, and calculates actual acceptance by server clock rather than client timers. Clock synchronization and restart behavior must be tested.

### 6.3 Suggested repository

```text
kairez/
  README.md
  .env.example
  .gitignore
  compose.yaml
  frontend/
    src/
      app/             # routing, providers, app shell
      components/      # shared widgets and themes
      features/        # arena, polls, blessings, draws, photos, mosaic
      admin/           # control, content, moderation, judging
      display/         # large-screen scenes
      lib/             # API client, realtime, session, validation
    public/            # approved local branding / static assets
  backend/
    app/
      main.py
      core/            # configuration, auth, db, state, realtime
      modules/         # domain services, routers, models, schemas
      workers/         # image processing / mosaic
    alembic/
    tests/
  infra/nginx/
  scripts/             # seed, backup, restore, load tests, mosaic CLI
  docs/                # runbook, QA, content templates, operator cues
```

Commit source, lockfiles, migrations, anonymized test fixtures and setup docs. Never commit secrets, guest media, private invitation data, real database dumps or production credentials. Use a shared repo and short-lived branches; integrate daily. Suggested feature owners: core/realtime, guest/game UI, admin/moderation, media/mosaic, QA/infra (combine roles as staffing requires).

---

## 7. Database model and integrity

Use UUID or consistent generated primary keys; UTC timestamps; event-scoped foreign keys and indexes. For MVP, seed one event. Keep original and derivative media references distinct where retained. Exact field types/migration names may be refined by the team, but preserve the invariants below.

| Entity | Key fields / constraints |
|---|---|
| `events` | id, slug, title, date, branding, settings; unique slug |
| `event_state` | event_id unique, live_mode, active_question_id, active_poll_id, phase, deadline_at, revision, published_ref |
| `activities` | event_id, kind, availability, settings; unique event/kind |
| `staff_users` | id, username, password_hash, role, active |
| `guest_sessions` | id, event_id, session_token_hash, optional display_name, table_id, expires_at |
| `tables` | id, event_id, number, captain_code_hash, eligible, captain_session_id, lease_version; unique event/number |
| `quiz_sessions` | id, event_id, status, title |
| `questions` | id, quiz_session_id, order, type, prompt, choices JSON, correct_choice, points, duration, media_id, status, deadline_at |
| `quiz_responses` | id, question_id, table_id, guest_session_id, choice, accepted_at; unique question/table |
| `polls` | id, event_id, prompt, choices, status, voting_scope, deadline_at, published results flag, couple responses |
| `poll_votes` | id, poll_id, voter_key, guest_session_id, table_id nullable, choice, accepted_at; unique poll/voter_key |
| `blessings` | id, event_id, guest_session_id, display_name, category, message, visibility, status, moderated_by, created_at |
| `prizes` | id, event_id, label, quantity, active |
| `draw_results` | id, event_id, prize_id, series, winner_ref, eligible_snapshot, idempotency_key, status, reason, created_by; unique event/idempotency_key |
| `media_assets` | id, event_id, safe storage key, mime, dimensions, bytes, checksum, thumbnail reference |
| `photo_submissions` | id, event_id, guest_session_id, table_id, category nullable, media_id, consent flags, status, created_at |
| `photo_scores` | id, entry_id, judge_id, criterion scores; unique entry/judge |
| `mosaic_snapshots` | id, event_id, output asset, grid, unique_photo_count, input manifest, status, created_at |
| `audit_logs` | id, event_id, staff_id, action, entity_ref, non-sensitive metadata, timestamp |

Additional constraints:

- Use a partial unique index on official photo challenge entry `(event_id, table_id, category)` where category is non-null and entry is active; replacement requires explicit withdrawal/rejection policy. General contributions have no category or official table entry.
- For poll voter keys, use a server-derived `table:<id>` or `guest:<id>` based on poll scope. Never trust voter IDs in client payloads.
- Enforce question status/deadline and response uniqueness in one transaction with appropriate locking/atomic conditional writes. Do the same for votes, draw eligibility/prize inventory and state revisions.
- Derive leaderboard from responses + revealed non-void questions, not from incrementing client-supplied scores. Tie handling is a separate auditable result.
- Sanitize exports against spreadsheet formula injection. Index pending moderation queues, responses by question, votes by poll and eligible photo flags. Never expose staff password hashes, captain codes, private data or correct answers to public schemas.

---

## 8. API contracts (initial)

Prefix REST endpoints with `/api`. Public state returns only published information; protected endpoints enforce role permissions. Exact route naming may be adjusted consistently before coding.

| Method | Path | Responsibility |
|---|---|---|
| POST | `/guest/session` | Create or restore guest session |
| POST | `/table/join` | Claim captain lease with table code |
| GET | `/event/state` | Public snapshot and server time |
| GET | `/quiz/current` | Current public question |
| POST | `/quiz/answer` | Submit captain answer |
| GET | `/quiz/leaderboard` | Published scores |
| POST | `/polls/{id}/vote` | Submit vote |
| GET | `/polls/{id}/results` | Published results only |
| POST | `/blessings` | Submit message |
| GET | `/blessings/public` | Approved public messages only |
| POST | `/photos` | Multipart upload + metadata/consent |
| GET | `/mosaic/current` | Published snapshot + progress |
| POST | `/admin/login` | Staff login |
| POST | `/admin/logout` | Staff logout |
| GET/PATCH | `/admin/event` | Admin event settings |
| POST | `/admin/display` | Preview/take-live command |
| PATCH | `/admin/activities/{kind}` | Enable/pause activity |
| POST | `/admin/quiz/questions` | Create/import questions |
| POST | `/admin/quiz/{id}/open` | Start question, set deadline |
| POST | `/admin/quiz/{id}/lock` | Close question |
| POST | `/admin/quiz/{id}/reveal` | Publish answer and score state |
| POST | `/admin/quiz/{id}/void` | Void with reason |
| POST | `/admin/polls` | Create poll |
| POST | `/admin/polls/{id}/open` | Open poll |
| POST | `/admin/polls/{id}/lock` | Close poll |
| POST | `/admin/polls/{id}/reveal` | Publish audience results |
| POST | `/admin/polls/{id}/couple` | Record/publish couple responses |
| GET | `/admin/moderation` | Pending content queues |
| PATCH | `/admin/blessings/{id}` | Review/revoke approval |
| PATCH | `/admin/photos/{id}` | Review/revoke approval |
| POST | `/admin/draws` | Idempotent prize draw |
| PATCH | `/admin/draws/{id}` | Claim/void with reason |
| POST | `/admin/photos/{id}/scores` | Judge score (optional UI) |
| POST | `/admin/mosaic/generate` | Queue snapshot generation |
| POST | `/admin/mosaic/{id}/publish` | Publish reviewed snapshot |
| GET | `/admin/exports/{kind}` | Authorized export |
| GET | `/health` | Basic service health; no secrets |
| WS | `/ws/event` (not under `/api`) | Authorized state invalidations |

Implement staff-only content editing, prize/table import and captain reset using small CRUD screens or documented admin scripts. Public asset endpoints expose only explicitly published approved derivatives. Private assets require role checks.

### 8.1 Example payloads

Illustrative IDs and timestamps below are fixtures, not real scheduled question times.

```json
{
  "revision": 42,
  "display_mode": "QUIZ",
  "active_question_id": "q-07",
  "phase": "OPEN",
  "server_time": "2026-12-12T15:00:00Z",
  "deadline_at": "2026-12-12T15:00:25Z",
  "activities": {"blessings": true, "photos": false}
}
```

`POST /api/quiz/answer`

```json
{"question_id": "q-07", "choice_id": "B", "request_id": "unique-client-request-id"}
```

Server derives table from authenticated captain session. Success returns accepted answer, server receipt time and state; repeated identical request returns same receipt. A different answer after acceptance returns `409 ANSWER_ALREADY_SUBMITTED`. Late responses return `409 QUESTION_CLOSED`. Invalid credentials return `401/403`. Rate-limit returns `429`. Never reveal correct answer in the acceptance response.

`POST /api/blessings`

```json
{
  "display_name": "Anonymous",
  "category": "PRAYER",
  "message": "May your home be filled with peace and joy.",
  "visibility": "PRIVATE_COUPLE"
}
```

Return `201` with submission ID and `PENDING`. Use structured error codes and human-readable messages; avoid raw stack traces.

WebSocket event example:

```json
{"type": "state.changed", "revision": 43}
```

Clients fetch role-appropriate REST snapshot on invalidation. Suggested fallback poll interval: 2–3 seconds for display/active game, slower when idle, with jitter/backoff; load test before committing. Do not send private messages, unpublished answers or unapproved assets via a general broadcast channel.

---

## 9. Security, privacy and accessibility

- Staff authentication with modern password hashing (Argon2id or tested bcrypt), role checks, session expiry and protected cookies; use CSRF protection for cookie-authenticated writes and restrict origins. Never use shared default passwords in production.
- Guest session tokens opaque, scoped to event and expiring. Keep captain credentials separate from staff credentials. Rate-limit joins, votes, uploads and submissions; combine per-session limits with sensible network limits so shared NAT does not block legitimate guests.
- Validate all text, choices, IDs and file content on server. Escape user text. Restrict file paths, sizes, pixel count and types. Disable executable uploads and direct public access to originals. No face identification or biometric processing.
- Use separate consent for public photo display, mosaic use and any private keepsake reuse. Clearly state who can access each item, how to request removal and retention policy. No public posting after the event without separate authorization.
- Proposed retention: remove unnecessary guest data and working uploads within 30 days **after delivery of keepsakes**, subject to approval and applicable requirements; define backup expiration as well. Retain only authorized couple keepsakes. Confirm policy with event owner before launch.
- Guest participation is voluntary; no compulsory personal registration. Provide physical answer cards, table representatives and assisted submissions. Use legible fonts, labelled controls, large tap targets, visible focus and text alternatives where applicable.
- Backups contain private content: encrypt or otherwise protect access, restrict to assigned staff, and remove temporary copies after handoff.

---

## 10. Performance and infrastructure

### 10.1 Proposed acceptance targets (not guaranteed capacity)

| Metric | Test target |
|---|---|
| Concurrent game captains | 100 valid concurrent captains, one submission each per question |
| Lightweight guest sessions | 500 concurrent sessions as stretch target; validate actual host/APs |
| Answer/vote acknowledgement | p95 under 1 second at tested target load |
| LED state update | p95 under 1 second via WebSocket on tested LAN; polling fallback slower |
| Upload size | Typical 0.5–1 MB after compression; hard limit 5 MB |
| Upload isolation | Bounded processing; quiz/vote latency remains within target during allowed uploads |
| Restart recovery | Restore committed answers, draw records, deadlines and live state; reconnect clients |
| Supported devices | Test Android Chrome, iOS Safari, staff desktop Chrome/Edge |

Example storage estimate: 400 photos × 0.75 MB = 300 MB of compressed submissions, excluding thumbnails, originals, generated mosaics, videos and backups. Reserve adequate disk space; check free space and CPU during event. Use a configurable upload pause during games. Limit concurrent photograph processing and stagger upload encouragement. If target load fails, reduce participation to captains and assisted uploads rather than claiming readiness.

### 10.2 Venue setup

Main host, backup laptop, LED-connected computer, control laptop, moderator devices, MikroTik router, gigabit switch, suitable dual-band APs, Ethernet cabling, power backup and offline media copies. Initial AP planning estimate 3–5 only; survey venue, hardware, interference, coverage and actual client capacity before choosing count/channel plan. Wired connections for host, control and display. Segment guest access from staff/network management; permit guests only to required application ports, DNS and internet if provided. Verify DHCP capacity, routing, DNS, reconnect behavior and Android/iPhone behavior on local-only Wi-Fi. Avoid a captive portal dependency unless already tested.

Provide printed instructions with Wi-Fi name, KAIREZ URL/QR and table captain access code. Test URL from seating areas, not only near access points. If cloud hosting is chosen, test from actual guest carriers and venue Wi-Fi. Keep an offline control/playback laptop independent of the main server.

### 10.3 Operational deployment

Docker Compose services: reverse proxy/frontend, API, PostgreSQL and optional image worker. Persistent DB/media volumes; restrict database port to internal network. `.env.example` documents `DATABASE_URL`, session secret, event slug, allowed origins, media path, upload size, deployment URL and admin bootstrap procedure; production secrets supplied separately.

Suggested release steps: build pinned images -> configure secrets/volumes -> start services -> migrate -> seed event/tables/questions -> verify health -> test QR and staff login -> run load tests -> export backup -> test restoration on spare host -> freeze release. Document exact commands in repo README, including rollback. Avoid switching authoritative DB while active. If restore is needed, stop writes, recover the latest tested backup and explain any data loss to operator before resuming.

---

## 11. Five-day implementation plan

Wedding is 12 December; the five preparation days are **7–11 December**. Work in parallel. Do not schedule new feature development on wedding day.

| Day | Software / QA | Media & operations | Exit criterion |
|---|---|---|---|
| Mon 7 Dec | Repo, theme tokens, migrations, sessions, table codes, staff login, event state and display shell | Obtain branding/portrait, approve roles and game content, collect media, survey venue | Guest portal + staff control can switch a real display view |
| Tue 8 Dec | Arena, poll engine, scores, blessing moderation, draw logic | Finalize questions, prize list, MC cues; edit love story | Four core interactive experiences pass end-to-end tests |
| Wed 9 Dec | Photo intake/moderation, judging fallback/UI, mosaic script, exports, integration | Collect fallback mosaic tiles, prepare offline slides, continue video | All seven activities demonstrable via simplest reliable implementation |
| Thu 10 Dec | Load, restart, security, upload and device tests; fix defects | LED/audio tests, network tests, backup video and mosaic | Measured capacity and offline fallbacks verified |
| Fri 11 Dec | Full rehearsal; release freeze; backup/restore and final bug fixes only | MC rehearsal, print QR/table cards, confirm cues and staffing | Owner signs go/no-go checklist; release backed up |
| Sat 12 Dec | Deploy verified release, monitor, support, export | Execute approved reception programme | Smooth event, no live development |

**Day 1 decisions that unblock the team:** designate feature owners; agree on actual seating/captain system; choose local/cloud by evidence; confirm branding assets and target portrait; select moderators/judges; obtain MC's time allocations, consent/retention policy and prize availability. Defaults in this file are proposals, not approvals. Do not block initial repo/core work while these are resolved.

### 11.1 Minimum division of work

| Workstream | Deliverable |
|---|---|
| Core/backend lead | Models, migrations, authentication, event state, quiz/poll/draw services, API |
| Frontend lead | Guest UI, game screens, shared theme, LED views and reconnect behavior |
| Admin/moderation developer | Control panel, content config, moderation, exports, optional judging |
| Media/mosaic developer | Image validation/derivatives, mosaic script, snapshot integration |
| QA/infra owner | Compose, network, load tests, backups, rehearsal, release freeze |
| Multimedia team | Approved assets, love story, quiz media and offline presentation |
| Event director/MC liaison | Approvals, time cues, staffing and escalation |

Staffing is not confirmed. If the development team is small, combine roles and cut P2 first; use manual judging and an operator-run mosaic script instead of building optional dashboards/animation. If quiz/poll engine is not stable by end of Day 2, switch to offline slides or an already-tested existing quiz service with verified participant limits and budget.

---

## 12. Reception run of show (draft)

Entertainment must never interrupt solemnization, prayers, speeches or other scheduled moments. MC/event director approves actual slots; do not assume a specific reception start time.

| Cue | LED / activity | Duration / operation |
|---|---|---|
| Guests arrive | Welcome, QR, blessing wall, photo progress | Open submissions; assist tables |
| Warm-up | Fortune Wheel | 1–2 min |
| First game slot | Arena part I | 12–15 min |
| Meal / natural break | Blessings, photo progress, optional draw | Continuous; pause uploads when needed |
| Couple interaction | Compatibility Challenge | 10–15 min |
| Special tribute | Love Story Premiere | 5–7 min |
| Second game slot | Arena part II and leaderboard | 12–15 min |
| Awards | Photo winners and final draw | ~5 min |
| Signature finale | One Love, Many Faces mosaic reveal | 2–3 min |
| Closing | KAIREZ thank-you screen | Export and secure data after event |

Approximately 50–65 minutes of active entertainment, spread across the reception; timing must fit official programme. Close photo entries with enough time for moderation, judging, final mosaic generation and review before awards. Each operator has cue sheet, next-screen preview and direct offline standby option.

---

## 13. QA and acceptance criteria

Before release, record test environment, result, measured latency, defects and responsible owner. Use synthetic photos/messages for testing unless real content is approved. A failed critical test triggers a fallback or scope reduction, not a waived security requirement.

- [ ] Guest QR opens correct KAIREZ portal on Android and iPhone; no personal Royal Pass needed.
- [ ] Valid table code claims captain session; invalid/reused lease denied; operator can reassign.
- [ ] Staff login, role checks and unauthorized API/asset access tests pass.
- [ ] 100 concurrent table answers for one question: exactly one accepted per table, duplicate retries safe, late answers rejected, correct scores calculated once.
- [ ] Correct answers and unpublished results are absent from guest REST/WS responses.
- [ ] Poll voting scope and percentage denominator correct, including zero votes and repeated votes.
- [ ] Restart mid-question recovers deadline and committed responses; disconnected client resyncs; void and tiebreak procedures tested.
- [ ] Pending, rejected and private blessings never appear publicly; moderator removal takes effect; exports separate visibility.
- [ ] Draw persists one winner per request; retries/refresh do not redraw; prior winners excluded as configured; no-eligible-entry and prize exhaustion tested.
- [ ] Valid photo uploaded, compressed and moderated; malformed/oversized file rejected; private originals inaccessible; duplicate official entries prevented.
- [ ] Mosaic consumes only approved and consented photos, works with low input counts and repeated tiles, creates valid LED snapshot and backup; generation does not block game requests.
- [ ] LED screens readable from far seating area; actual aspect ratio, safe area, audio and video tested.
- [ ] Upload pause, polling fallback, network disruption and guest reconnect tested.
- [ ] Backup database/media restore verified on alternate environment; offline materials accessible without internet.
- [ ] Full MC rehearsal complete; actual activity timings, moderation staffing and operator responsibilities agreed.
- [ ] No production secrets, private links, guest content or credentials in repository or public exports.

---

## 14. Failure and fallback matrix

| Incident | Action |
|---|---|
| Internet failure (local deployment) | Continue on tested LAN; guide guests to Wi-Fi |
| Guest Wi-Fi overload | Pause uploads, restrict active game devices to captains, switch individual polls to table votes or manual mode |
| Application/server failure | Take offline standby screen; continue with slides/cards; restore only when safe |
| Quiz/poll timer or state inconsistency | Lock/void affected question with reason; use replacement question or manual voting |
| Fortune Wheel failure | Offline random draw; log winners manually |
| Inappropriate content | Remove/stop display immediately; moderator reviews queue |
| Photo upload failure | Use designated photographers and assisted local transfers with consent |
| Mosaic generation failure | Use reviewed backup mosaic or approved target portrait, with honest MC description |
| Video failure | Switch to backup computer/MP4 or prepared slideshow |
| Power disruption | UPS where available; follow venue power recovery plan; resume with offline cues |

The MC continues with the programme while engineers troubleshoot offstage. Do not expose stack traces, private admin screens or moderation queues to the LED.

---

## 15. Deliverables and definition of done

### 15.1 Before wedding

- Working guest portal, operator dashboard, role-protected moderation and LED display.
- All seven activity paths, including reliable manual/local fallback variants where necessary.
- Version-controlled source, pinned dependencies, `.env.example`, migrations, seed instructions and tested deployment/runbook.
- Verified QR cards, table credentials, question bank, poll prompts, approved assets, prizes and consent text.
- Final Love Story MP4, backup mosaic, offline game slides and backup score/draw sheets.
- Load-test evidence, QA results, release tag and protected backup.

### 15.2 After wedding

- Quiz and draw results; approved photo challenge winners.
- Private Royal Book of Blessings export, with audience permissions respected.
- Approved photo archive and final high-resolution mosaic for the couple, within granted permissions.
- Authorized media copies, secure backup handoff and retention/deletion plan.
- Brief technical retrospective: what worked, failures, actual participation and potential future improvements.

A feature is done when it is implemented or has an agreed manual fallback, has passed applicable acceptance tests, has been rehearsed with the operator, respects consent/security requirements, and is documented. A screenshot or untested UI is not a finished feature.

---

## 16. Immediate developer kickoff

1. Create the shared `kairez` repository and assign module owners.
2. Agree on this baseline and record approved changes in the repo. Do not interpret proposals as already approved.
3. Seed a local dummy event with 100 synthetic tables and sample questions; use no real guest data during development.
4. Implement session/auth, DB migrations and the event control state first. Connect guest and LED clients to the same authoritative state.
5. Build quiz and poll on the shared question lifecycle; integrate Blessing Wall and Fortune Wheel in parallel.
6. Reuse one photo intake pipeline for the challenge and mosaic; implement a stand-alone Pillow script early to prove feasibility.
7. Integrate continuously, demonstrate each day's exit criterion and freeze by 11 December.

**Guiding principle:** The software supports the celebration. It must never become a source of delay, embarrassment or unnecessary complexity.

**KAIREZ — Opportune Breakforth Time. A Royal Celebration. A Shared Legacy.**
