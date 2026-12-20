# EmailPro redesigned frontend

This package is a replacement `frontend/` folder for the existing Email Campaign Platform. It keeps the Flask backend and database unchanged and communicates with the backend through a Next.js server-side proxy, so `ADMIN_TOKEN` is not exposed to browser JavaScript or localStorage.

## Install on Windows / PowerShell

1. Stop your current frontend (`Ctrl+C`). Keep the backend and worker code.
2. Back up your existing `frontend` folder, then replace it with this package's `frontend` folder.
3. In PowerShell:

```powershell
cd frontend
npm install
Copy-Item .env.local.example .env.local
```

4. Open `frontend/.env.local` and set values matching `backend/.env`:

```env
API_BASE_URL=http://127.0.0.1:8000
ADMIN_TOKEN=your_actual_backend_admin_token
```

5. Start the frontend:

```powershell
npm run dev
```

6. Open http://localhost:3000.

## Start the backend and worker separately

Terminal 1:

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
python app.py
```

Terminal 2:

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
python worker.py
```

## Pages

- `/dashboard` — summary cards and campaign history.
- `/templates` — list, create, edit, and delete templates.
- `/campaign` — CSV import, campaign creation, enqueue, start/pause, progress, and raw status.

## API endpoints expected

- `GET /api/dashboard/summary`
- `GET /api/dashboard/history`
- `GET, POST /api/templates`
- `PUT, DELETE /api/templates/<id>`
- `POST /api/import-csv` (multipart field `file`)
- `POST /api/campaigns`
- `POST /api/campaigns/<id>/enqueue`
- `POST /api/campaigns/<id>/start`
- `POST /api/campaigns/<id>/pause`
- `GET /api/campaigns/<id>`
- `GET /api/status`

The UI tolerates a few common response shapes, but your backend must return the listed endpoints. Template creation uses `{ "subject": "...", "body_text": "..." }`.

## Sending real emails

Keep `ENABLE_SENDING=false` while checking the UI. Before enabling sending, configure Gmail SMTP and a valid Google App Password in the backend environment, use a CSV containing only your own test address or recipients who consented, and verify your sender settings. Never commit `.env` or `.env.local` files. The Slack webhook and Gmail app password are secrets; do not put them in frontend code.

## Notes

This is a frontend redesign and API integration package, not a rewrite or production certification of the backend. The existing backend's database, worker reliability, concurrency-safe daily cap, retry classification, migrations, and compliance controls must be tested separately before production use.
