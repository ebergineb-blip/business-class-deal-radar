Business Class Deal Radar
=========================

Local-first web application to discover unusually cheap business class fares worldwide, with special focus on departures from Ireland. Everything runs on your machine via Docker.

### Stack

- **Backend**: FastAPI, Celery, SQLAlchemy, PostgreSQL, Redis
- **Frontend**: Next.js, React, Tailwind CSS, React Query, Leaflet
- **Infrastructure**: Docker, Docker Compose

### Quick start

#### Windows (PowerShell)

Run these from the **project folder**, not `C:\Windows\System32`.

```powershell
cd "C:\Users\eoinb\Desktop\CursorAI\business-class-deal-radar"
Copy-Item .env.example .env
```

#### Docker on Windows (no WSL)

This project uses **Linux containers** (`postgres`, `redis`, etc.). You can run them on Windows **without WSL** by using Docker Desktop’s **Hyper-V backend**:

- Install Docker Desktop
- In Docker Desktop: **Settings → General →** turn **off** “Use the WSL 2 based engine”
- Ensure Windows features required for Hyper-V / virtualization are enabled (Docker Desktop will prompt)

If your Windows edition doesn’t support Hyper-V, Docker Desktop will typically require WSL2 to run Linux containers.

#### Start the stack

1. Copy `.env.example` to `.env` in the project root and fill in any API keys you have (optional):

```bash
cp .env.example .env
```

2. From the project root, start the stack:

```bash
docker compose up --build
```

3. Access:

- Frontend dashboard: http://localhost:3000
- Backend API docs: http://localhost:8000/docs

### "Docker Desktop is unable to start"

If you see this error:

1. **Restart Docker Desktop** from the system tray (right‑click → Quit, then start again).
2. **Windows**: Ensure WSL 2 or Hyper‑V is enabled (Docker Desktop usually prompts). In Docker Desktop: **Settings → General** and try toggling "Use the WSL 2 based engine" or ensure your Windows version supports the chosen engine.
3. **Reboot** your PC if Docker was recently installed or updated.
4. If it still fails, see [Docker Desktop troubleshooting](https://docs.docker.com/desktop/troubleshoot/overview/).

### Run without Docker (local Python + Node)

If Docker won’t start, you can run backend and frontend on your machine:

1. **PostgreSQL** and **Redis** must be installed and running (e.g. from [postgresql.org](https://www.postgresql.org/download/windows/) and [Redis for Windows](https://github.com/microsoftarchive/redis/releases) or WSL).
2. Create a database (e.g. `flights`) and set in `.env`:
   - `POSTGRES_HOST=localhost`
   - `REDIS_URL=redis://localhost:6379/0`
3. **Backend** (from project root):
   ```powershell
   cd business-class-deal-radar\backend
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```
4. **Frontend** (new terminal):
   ```powershell
   cd business-class-deal-radar\frontend
   npm install
   npm run dev
   ```
5. Open http://localhost:3000 (API at http://localhost:8000).

