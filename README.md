# NetPulse
<img width="2880" height="2642" alt="screencapture-127-0-0-1-8001-docs-2026-12-02-14_41_33" src="https://github.com/user-attachments/assets/b2ff1b50-db31-46b0-8752-f93b493ad942" />

NetPulse is a beginner's FastAPI architecture exercise. It does not ping devices
and is not a production monitoring system. Devices and alerts are stored in the
local `netpulse.db` SQLite file and persist when the server restarts. Run the
server from the project root so it finds the same database.

## Setup and run on Windows

Open this folder in VS Code. In a terminal at the project root:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

In VS Code, choose **Python: Select Interpreter** and select
`.venv\Scripts\python.exe`. Open http://127.0.0.1:8000/docs for Swagger UI or
http://127.0.0.1:8000/health for the health check. The root address
http://127.0.0.1:8000/ also redirects to Swagger. Press Ctrl+C in the server
terminal to stop it. Run tests in a separate terminal if the server is running.
If port 8000 is already in use, add `--port 8002` to the Uvicorn command and
open http://127.0.0.1:8002/docs instead.

## Swagger walkthrough

1. In `POST /devices`, select **Try it out**, enter the following and execute.
   Expect HTTP 201.

   ```json
   {
     "device_id": "RTR-101",
     "name": "Branch Router",
     "device_type": "router",
     "ip_address": "192.168.10.1",
     "status": "online"
   }
   ```

2. Register `SW-102` with name `Floor Switch`, type `switch`, IP
   `192.168.10.2`, and status `online`. Execute `GET /devices/summary` to
   see the totals and sorted device types.
3. In `PATCH /devices/{device_id}/status`, enter `RTR-101` as the ID and
   `{"status": "offline"}` as the request body. Execute twice; both return 200.
4. Execute `GET /alerts`: there should be exactly one alert. Registering the
   same ID again returns 409. After a restart, the records remain; use fresh
   IDs for another walkthrough.
5. Execute `GET /devices/RTR-101/probe`. This is a simulation, not a real
   network check; it does not change the device status or create alerts.

The static `/devices/summary` path is reserved for the summary, so do not use
`summary` as a device ID.

Compare sequential and concurrent simulated checks from the project root:

```powershell
.\.venv\Scripts\python.exe -m examples.async_probe_demo
.\.venv\Scripts\python.exe -m examples.sqlite_crud_demo
```

For submission, capture the eight Swagger endpoints, successful registration,
the single alert after two updates, the probe, demo and passing pytest output.

## Architecture

The **routes** validate requests; application exception handlers translate
service errors into HTTP responses. The **service** enforces uniqueness,
summarizes devices and detects status transitions.
The **repository** owns device and alert storage and returns copies. A
request-scoped database session commits the status update and its alert together
or rolls them both back on failure. Tests and the CRUD demo use temporary
databases and never delete the live data. The
**event** records an alert with a UTC timestamp when a device goes offline.
These modules are deployed together as one modular monolith.

The SQLite repository implements the same `DeviceRepository` interface as the
in-memory implementation, leaving the service's business rules intact.
FastAPI generates `/openapi.json` from the routes and Pydantic models, including
the examples and documented error responses, and uses it to render Swagger UI.

## Python runtime

Uvicorn is the ASGI server and FastAPI is the ASGI application. ASGI supports
async endpoints such as the simulated probe, unlike the older synchronous WSGI
interface. Database operations run in synchronous dependencies and routes on
worker threads, so the simulated probe does not block the async event loop.
