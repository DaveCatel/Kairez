# Deploy KAREZ with Supabase

KAREZ runs as one FastAPI container serving both the React build and the API. Supabase PostgreSQL stores event records in the private `karez` schema. The container needs a persistent disk for uploaded photos, question media, the film, mosaic images, and wedding branding. Keep the existing staff roles and passwords in backend secrets.

## Configure the connection

1. In the Supabase project, open **Connect** and copy the PostgreSQL **Session pooler** URI (port 5432). A direct connection also works on a host with IPv6. Substitute the database password, URL-encoding special characters. [Supabase connection guide](https://supabase.com/docs/guides/database/connecting-to-postgres)
2. Set `DATABASE_URL` in the private project-root `.env` for the importer and Compose. The placeholder is in `.env.example`. For verified TLS, use `sslmode=verify-full` and supply the Supabase CA via `sslrootcert` at a path accessible to the importer and the deployment. [Supabase TLS guide](https://supabase.com/docs/guides/platform/ssl-enforcement)
3. Set new, unique `KAIREZ_*_PASSWORD` values for the staff roles you use. Rotate the previously shared admin password. Keep `DATABASE_URL` server-side and keep the `karez` schema outside Supabase's exposed Data API schemas.

## Initialize or import once

Run from the repository root in PowerShell with the backend virtual environment installed.

```powershell
.\backend\.venv\Scripts\python.exe -m pip install -r backend/requirements.txt
```

For an existing event, stop the SQLite service so no new submissions arrive during cutover. Back up the complete data folder and import the database from the backup. Substitute the actual data directory if your event uses a Docker volume or a custom `KAIREZ_DATA` path.

```powershell
.\backend\.venv\Scripts\python.exe backend/tools/backup_event.py --source backend/data --destination backups/pre-supabase --server-stopped
.\backend\.venv\Scripts\python.exe backend/tools/migrate_postgres.py --sqlite backups/pre-supabase/kairez.db
```

The importer copies all 13 tables, checks row counts, and advances ID sequences. It creates the schema and imports rows in one transaction. A failed import rolls back. A second run against an existing `karez` schema stops before changing it.

For a **new event** use this command in place of the SQLite import. It creates the event state and loads the bundled questions.

```powershell
.\backend\.venv\Scripts\python.exe backend/tools/migrate_postgres.py --empty
```

## Deploy the service

Use the repository root as the build context and `backend/Dockerfile.react` as the Dockerfile. Configure one service instance, mount durable storage at `/data` writable by UID 10001, and route HTTPS traffic to the container. It listens on `PORT` (default 8000). Use `/health` for readiness. Set `DATABASE_URL`, the staff password secrets, and `KAIREZ_HTTPS=1` on the host.

With Docker Compose, run the following behind your HTTPS reverse proxy. The production override requires a database URL and admin password. Limit port 8000 access to the proxy.

```powershell
docker compose -f compose.yaml -f compose.production.yaml up -d --build
```

When importing, restore the original `media/` directory and any branding, background, film, target and mosaic files from the stopped backup into the mounted volume before opening guest traffic. Preserve relative paths and give the service user read/write access. PostgreSQL backups cover relational records. Back up the media volume separately.

Verify `/health`, sign in at `/admin/login`, compare question and team counts, and open a previously uploaded asset. Keep the original SQLite backup through cutover. To roll back before accepting new writes, restart the previous deployment with its saved data and an empty `DATABASE_URL`. Writes accepted after cutover need reconciliation before reverting.

For local Python use with the same root `.env`, start from `backend/` with `.\.venv\Scripts\python.exe -m uvicorn app:app --env-file ../.env`. Set `KAIREZ_HTTPS=0` for local HTTP. The backend requires an initialized PostgreSQL database for every run.
