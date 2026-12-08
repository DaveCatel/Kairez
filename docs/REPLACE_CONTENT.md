# KAREZ — replace the sample data before the wedding

The app starts with sample quiz questions and a rehearsal watermark. No actual wedding photos, film, personal quiz answers or guest list are bundled. The date/theme/names are from our project brief; confirm exact display wording with the wedding team.

## Content owner checklist

| Content | Where to replace | Notes |
|---|---|---|
| Names, wedding title, theme, date, tagline, welcome message, photo goal | `/admin/content` → Branding | Saved to `backend/data/wedding.json`; other tabs refresh within approximately 15 seconds. Alternatively edit `backend/content/wedding.json` for clean installations. If a saved data override exists it takes priority. |
| 18 Arena questions, correct answers, timer, points and round | `/admin/content` → Question bank | Edit unused questions directly or upload a JSON bank. `backend/content/questions.json` is the seed/example. The correct index in JSON starts at 0; UI uses 1. Replace-ready import preserves used questions and scores, removes unused questions and their media associations. |
| Compatibility prompts | Same question bank | Use `kind: "poll"` with two choices (actual approved display names); no correct answer. Vote results use one table captain. |
| Couple's childhood photos, gospel audio | `/admin/control` → Attach media | Only unused question; JPEG/PNG/WebP or MP3, up to 12 MB. Clear rights with couple and music owner. |
| Official photo challenge target | `/admin/control` → Mosaic studio | Approved landscape portrait (16:9 preferred), JPEG/PNG/WebP, up to 8 MB. Generate preview and publish manually. |
| Love story video | `backend/data/love-story.mp4` | H.264/AAC MP4 recommended; stop server or use atomic file replacement, then restart/reload LED. If KAIREZ_DATA differs, use that folder instead. Test sound and playback. |
| Actual table codes | `/admin/control` → Tables | Generate once in clean live DB. Save private CSV. Only one captain per table; reissue revokes previous code and captain. Never share full CSV. |
| Prizes | `/admin/control` → Add prize | Start clean, enter approved real prizes and inventory; mark occupied tables eligible. |
| Blessings/photos | Guest portal | Real guest submissions only; moderation required. |
| Background portrait | `/admin/content` → Replace background portrait | Approved JPEG/PNG/WebP up to 8 MB. Set opacity and crop in Branding. Stored in `KAIREZ_DATA/background.jpg`; publicly visible, separate from mosaic target. |
| Logo, colors and visual motifs | `frontend/src/styles/style.css`, `frontend/src/styles/react-theme.css`, `frontend/src/pages/guest/Home.js` | Proposed royal identity is built in; no final official logo file provided. |
| Rehearsal watermark | `/admin/content` → Branding | Disable ONLY after data and media are approved, test data removed, and final release verified. |

Example import item (illustrative, no invented personal answers):
```json
[
  {"kind":"quiz","round":"Scripture Masters","prompt":"Who married Ruth?","choices":["David","Boaz","Samuel","Solomon"],"correct":1,"points":100,"duration":25},
  {"kind":"poll","round":"Two Hearts, One Mind","prompt":"Who is more likely to plan a surprise?","choices":["Kairos","Pharez"],"duration":20}
]
```

## Disposable rehearsal setup

Install test dependency `httpx` and run from the `backend/` directory in PowerShell:

```powershell
.\.venv\Scripts\python.exe -m pip install httpx
# Use a separate PostgreSQL database with no karez schema.
$env:KAREZ_REHEARSAL_DATABASE_URL = '<rehearsal-postgres-uri>'
.\.venv\Scripts\python.exe tools/seed_rehearsal.py --directory rehearsal-data
$env:DATABASE_URL = $env:KAREZ_REHEARSAL_DATABASE_URL
$env:KAIREZ_DATA = (Join-Path (Get-Location) 'rehearsal-data')
$env:KAIREZ_ADMIN_PASSWORD = 'YOUR_OWN_LONG_REHEARSAL_PASSWORD'
.\.venv\Scripts\python.exe -m uvicorn app:app --host 0.0.0.0 --port 8000 --workers 1
```

The seeder refuses an existing directory or default live `backend/data/` directory. It creates eight table codes, sample prizes and sample messages, synthetic tiles, target artwork, placeholder film and a ready mosaic preview. The temporary seed login is revoked. Use your own role passwords to log in. The table captain slots are reset after seeding so you can claim them with the rehearsal CSV. Review sample awards manually; no judges' scores are seeded. Do not copy any rehearsal database or sample photos into live data. The sample images do not depict the couple or guests.

## Switch to the actual wedding

Stop Uvicorn. Back up rehearsal data if desired. Set `DATABASE_URL` to the initialized live PostgreSQL database. Use a **new** directory, e.g. `live-data`, via `KAIREZ_DATA`. Set actual staff secrets. Start the server. Import approved content, configure the table count, replace the target and film, enter prizes, verify the wedding theme and then run the readiness checklist. The actual wedding database must never contain seeded demonstration entries. Keep backups encrypted or physically secured. Do not remove the rehearsal watermark until the release is approved.
