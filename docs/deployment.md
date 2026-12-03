# CareGrid Production Deployment Guide (Vercel + Render + Supabase)

This guide covers deploying CareGrid across:
- **Database**: Existing **Supabase PostgreSQL** instance
- **Backend API**: **Render** Docker Web Service (`Dockerfile`)
- **Frontend UI**: **Vercel** static Vite SPA (`frontend/`)

---

## 1. Prepare Existing Supabase Database

1. **Ensure Alembic migrations are at head (`b8a1e4d620f3`)**:
   From a machine with your existing Supabase connection configured in `.env` (using a direct or session pooler `:5432` URL):
   ```bash
   python -m alembic current
   python -m alembic upgrade head
   ```
2. **Download the Supabase CA Certificate**:
   In **Supabase Dashboard → Project Settings → Database → SSL Configuration**, download the root CA certificate (e.g. `prod-ca-2021.crt`).
   CareGrid enforces `sslmode=verify-full` in production (`APP_ENV=production`) via `backend/db/config.py`.
3. **Verify your Supabase Connection String**:
   Because Render uses IPv4 outbound networking, use the **Shared Session Pooler** URI from Supabase **Connect** dialog (port `5432`):
   ```text
   postgresql://postgres.<project-ref>:<url-encoded-password>@<pooler-host>:5432/postgres?sslmode=verify-full
   ```
   > **Note:** Percent-encode reserved characters in the password (for example `@` → `%40`).

---

## 2. Deploy Backend on Render (Docker)

You can either create a **Blueprint** from `render.yaml` or create a **Web Service** manually from the GitHub repository:

1. **Service Settings**:
   - **Runtime**: `Docker`
   - **Dockerfile Path**: `./Dockerfile`
   - **Docker Build Context Directory**: `.`
   - **Health Check Path**: `/health/los`
2. **Secret File**:
   - Under **Environment → Secret Files**, add file **`supabase-ca.crt`** and paste the contents of your downloaded Supabase CA `.crt` file.
   - Render mounts this file at `/etc/secrets/supabase-ca.crt`.
3. **Environment Variables**:
   - `APP_ENV` = `production`
   - `DATABASE_URL` = `<your Supabase session pooler URI>`
   - `POSTGRES_SSLROOTCERT` = `/etc/secrets/supabase-ca.crt`
   - `JWT_SECRET_KEY` = `<strong random 32+ char secret>`
   - `CORS_ORIGINS` = `http://localhost:5173` *(update with your exact Vercel URL right after Step 3)*
4. **Verify Backend Health**:
   Once deployed (note your URL, e.g. `https://caregrid-api.onrender.com`):
   - `GET https://caregrid-api.onrender.com/` → `{"message": "CareGrid API is running"}`
   - `GET https://caregrid-api.onrender.com/health/los` → `200 OK` with `"status": "trained"`

---

## 3. Deploy Frontend on Vercel

1. Import the GitHub repository in **Vercel → Add New Project**.
2. Configure **Build & Development Settings**:
   - **Root Directory**: `frontend`
   - **Framework Preset**: `Vite` (detected automatically by `frontend/vercel.json`)
   - **Build Command**: `npm run build`
   - **Output Directory**: `dist`
3. Set **Environment Variables** in Vercel before deploying:
   - `VITE_API_BASE_URL` = `https://<your-render-service>.onrender.com` *(no trailing slash)*
4. Deploy. `frontend/vercel.json` automatically rewrites all client-side React Router paths (`/login`, `/queue`, `/beds`, `/admin`, etc.) to `/index.html`.

---

## 4. Connect CORS Between Vercel & Render

1. Copy your deployed Vercel URL (for example `https://caregrid-ui.vercel.app`).
2. In **Render → Environment**, update:
   ```text
   CORS_ORIGINS=https://caregrid-ui.vercel.app
   ```
   *(Use commas if adding preview/custom domains; omit trailing slashes and never use `*`.)*
3. Trigger a restart / redeploy on Render and sign in on the Vercel URL to verify end-to-end login, `/metrics`, `/patients`, `/beds`, and `/allocation/recommend`.

---

## 5. Teammate Local Docker Verification Commands

For a teammate with Docker installed to verify the production image before pushing/deploying:

```bash
# Build production API image
docker build -t caregrid-api .

# Run locally against Supabase with the CA cert mounted
docker run --rm -p 8000:8000 \
  -e APP_ENV=production \
  -e DATABASE_URL="postgresql://postgres.<ref>:<encoded-pw>@<pooler-host>:5432/postgres?sslmode=verify-full" \
  -e POSTGRES_SSLROOTCERT=/etc/secrets/supabase-ca.crt \
  -e JWT_SECRET_KEY="local-test-secret-key" \
  -e CORS_ORIGINS="http://localhost:5173" \
  -v /absolute/path/to/prod-ca-2021.crt:/etc/secrets/supabase-ca.crt:ro \
  caregrid-api
```

Then check:
```bash
curl -s http://localhost:8000/health/los
```
