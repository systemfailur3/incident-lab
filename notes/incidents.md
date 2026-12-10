# incident-lab — real incidents caught while building

Raw notes for future runbooks. Only cases worth a runbook, no plain typos.

## INC-001 · Docker Desktop won't start on Windows 11 (2026-12-09)

- **Symptom:** Docker Desktop fails on start: `Wsl/Service/RegisterDistro/CreateVm/HCS/ERROR_NOT_FOUND`.
  `wsl --install -d Ubuntu` fails with `ERROR_VIRTDISK_PROVIDER_NOT_FOUND`.
- **Narrowing down:**
  - virtualization enabled in BIOS (Task Manager → CPU) — ok
  - WSL 2 installed, `wsl --status` — ok
  - folders not NTFS-compressed (`compact /q`) — ok
  - `diskpart create vdisk` fails too → not Docker, not WSL: Windows can't create any VHDX
  - drivers `vhdmp`, `fsdepends`, `vdrvroot` present; `vhdmp` was stopped, starting it by hand didn't help
  - `fltmc`: a third-party file system filter (a game anti-cheat driver) found; anti-cheat drivers are known to clash with virtualization; removed — still failing
  - `DISM /RestoreHealth` + `sfc /scannow` — no corruption
- **Likely cause:** Windows Insider build 26300 with broken virtual disk support.
- **Workaround:** moved development to GitHub Codespaces (Linux + Docker in the cloud).
- **Permanent fix (todo):** move to a stable Windows release.
- **Lesson:** test the lowest layer directly (`diskpart create vdisk`) to tell an app problem from an OS problem.

## INC-002 · App container exits on start: `failed to resolve host 'db5432'` (2026-12-09)

- **Symptom:** `app` container stops right after start, `docker compose logs app` ends with
  `psycopg.OperationalError: failed to resolve host 'db5432': Name or service not known` → `Application startup failed`.
- **Cause:** missing `:` in `DATABASE_URL` (`@db5432/lab` instead of `@db:5432/lab`), host and port merged into one hostname.
- **Fix:** correct the URL in `docker-compose.yml`, `docker compose up -d --build`.
- **How to find fast:** read the last line of the traceback; "resolve host" = DNS/hostname problem, check the connection string first.
- **Prevention idea:** validate `DATABASE_URL` on startup and log the host/port being used (without the password).

## INC-003 · Nmap probes in the Nginx log (2026-12-10)

- **Symptom:** small spike of `4xx` on the "Requests per second" panel (`GET none 4xx`, `HEAD none 4xx`), not caused by our own load test.
- **Found in logs:** `docker compose logs nginx | grep Nmap` → 4 requests, User-Agent `Nmap Scripting Engine`:
  `HEAD /` + `GET /` at 06:02:12 UTC, the same pair again at 06:02:34 UTC. Only `/`, no path brute force.
- **Checked:**
  - nmap is not installed in the Codespace (`which nmap` → exit 1), no nmap process running
  - all forwarded ports are Private (GitHub login or token required)
  - client IP in the log is `172.18.0.1` (Docker gateway): the real source is hidden behind the Codespaces port proxy
- **Assessment:** service detection probe (HEAD + GET on `/` is what nmap's HTTP scripts send), not an attack on the app. Source not identified from inside the environment.
- **Action:** none needed now; watch for repeats.
- **Lessons:**
  - a `4xx` spike on the dashboard is worth a look even when it's tiny
  - the User-Agent is the fastest clue
  - behind a proxy you lose the client IP; on a real server log `X-Forwarded-For` / `$remote_addr` from the edge
