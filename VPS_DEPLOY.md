# SOQM Backend — VPS Deployment & Test Dataset

Runbook for hosting `soqm_backend` on a VPS and populating it with the test
dataset, so the deployed frontend (https://soqmfrontend.vercel.app) can switch
from demo mode to the real API. **No backend source files are modified** — the
dataset consists of three additive files:

| File | Purpose |
| --- | --- |
| `data/soqm_data.py` | The 8 ISQM-1 SOQM components (required by `seed_db.py`) |
| `data/test_users.py` | 16 test users — one canonical account per role (matching the frontend's demo accounts, password `demo1234`), extra staff, and one inactive account |
| `seed_test_users.py` | Idempotent seeder for the users (run after `seed_db.py`) |

## 1. Prerequisites

- VPS with Docker + Docker Compose, port 8000 reachable (or fronted by nginx/caddy)
- This repo copied to the VPS **including the `data/` folder** (it is gitignored)

## 2. Configure `.env` (repo root)

```env
DEBUG=false

DATABASE_URL=postgresql+asyncpg://soqm:<db-password>@soqm_db:5432/soqm
POSTGRES_DB=soqm
POSTGRES_USER=soqm
POSTGRES_PASSWORD=<db-password>

# Root account — must NOT collide with emails in data/test_users.py
SUPER_USER_NAME=Root
SUPER_USER_LAST=Admin
SUPER_USER_EMAIL=root@gt.dz
SUPER_USER_PWD=<strong-password>

JWT_SECRET_KEY=<long-random-string>
JWT_ALGO=HS256
ACCESS_TOKEN_TIME=8        # hours
REFRESH_TOKEN_TIME=7       # days
```

## 3. Start, migrate, seed

```sh
docker compose up -d --build
docker compose exec api alembic upgrade head     # create tables (compose only runs init_db.py)
docker compose exec api python seed_db.py        # roles, permissions, matrix, super user, 8 components
docker compose exec api python seed_test_users.py  # the 16 test users
```

## 4. Verify

```sh
curl http://localhost:8000/health                # → "soqm here"

# Login as the canonical SUPER_ADMIN test account
curl -s -X POST http://localhost:8000/api/v1/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"email": "superadmin@gt.dz", "password": "demo1234"}'
# → {"access_token": "..."}

# Components with the token (expect 8 items)
curl -s http://localhost:8000/api/v1/components -H "Authorization: Bearer <token>"

# Permission matrix: reviewer can log in but components must return 403 Access Denied
curl -s -X POST http://localhost:8000/api/v1/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"email": "reviewer@gt.dz", "password": "demo1234"}'

# Inactive account: must be rejected with 403 Invalid Credentials
curl -s -X POST http://localhost:8000/api/v1/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"email": "r.mansouri@gt.dz", "password": "demo1234"}'
```

## 5. Connect the Vercel frontend

The backend has **no CORS middleware** and uses a `SameSite=Lax` refresh
cookie, so the browser must see the API as **same-origin**. Two options:

### Option A — Vercel rewrite proxy (no VPS web server needed)

1. Put TLS in front of the API (recommended: Caddy on the VPS,
   `api.yourdomain.com → localhost:8000`).
2. In `soqm_frontend/vercel.json`, add the API rewrite **before** the SPA catch-all:

   ```json
   {
     "rewrites": [
       { "source": "/api/:path*", "destination": "https://api.yourdomain.com/api/:path*" },
       { "source": "/(.*)", "destination": "/index.html" }
     ]
   }
   ```
3. In the Vercel project settings, set `VITE_API_BASE_URL=/api/v1` and redeploy.
   Setting this variable automatically **disables demo mode** — the login screen
   stops showing test-account chips and authenticates against the real API
   (the same emails/password work, since the dataset mirrors them).

### Option B — everything on the VPS

Serve the frontend's `dist/` and proxy `/api` from the same nginx server:

```nginx
server {
    server_name soqm.yourdomain.com;
    root /var/www/soqm_frontend/dist;

    location /api/ { proxy_pass http://127.0.0.1:8000/api/; }
    location / { try_files $uri /index.html; }
}
```

Build the frontend with `VITE_API_BASE_URL=/api/v1 npm run build`.

## Test accounts reference

All passwords: `demo1234` (defined in `data/test_users.py`).

| Email | Role | components access |
| --- | --- | --- |
| superadmin@gt.dz | SUPER_ADMIN | ✅ |
| admin@gt.dz | ADMIN | ✅ |
| manager@gt.dz, n.belkacem@gt.dz | MANAGER | ✅ |
| operator@gt.dz, i.guerroudj@gt.dz, w.benmokhtar@gt.dz | OPERATOR | ✅ |
| reviewer@gt.dz, s.aitahmed@gt.dz, c.hamadi@gt.dz | REVIEWER | ❌ 403 (no permissions seeded) |
| champion@gt.dz, y.taleb@gt.dz | QUALITY_CHAMPION | ❌ 403 |
| viewer@gt.dz, o.zerhouni@gt.dz | VIEWER | ❌ 403 |
| r.mansouri@gt.dz | OPERATOR (inactive) | login itself fails (403 Invalid Credentials) |
