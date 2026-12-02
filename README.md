# NetPulse
<img width="2880" height="2642" alt="screencapture-127-0-0-1-8001-docs-2026-12-02-14_41_33" src="https://github.com/user-attachments/assets/b2ff1b50-db31-46b0-8752-f93b493ad942" />

NetPulse is a beginner's FastAPI architecture exercise. It does not ping devices
and is not a production monitoring system. Devices and alerts live in memory and
are lost when the server restarts. Run one server process; multiple workers have
separate in-memory data.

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
   same ID again returns 409. Restart the server for a clean slate or use
   another ID.
5. Execute `GET /devices/RTR-101/probe`. This is a simulation, not a real
   network check; it does not change the device status or create alerts.

The static `/devices/summary` path is reserved for the summary, so do not use
`summary` as a device ID.

Compare sequential and concurrent simulated checks from the project root:

```powershell
.\.venv\Scripts\python.exe -m examples.async_probe_demo
```

For submission, capture the eight Swagger endpoints, successful registration,
the single alert after two updates, the probe, demo and passing pytest output.

## Architecture

The **routes** validate requests; application exception handlers translate
service errors into HTTP responses. The **service** enforces uniqueness,
summarizes devices and detects status transitions.
The **repository** owns device and alert storage and returns copies. The
**event** records an alert with a UTC timestamp when a device goes offline.
These modules are deployed together as one modular monolith.

A future database repository can implement the same `DeviceRepository`
interface and be passed to `DeviceService`, leaving its business rules intact.
FastAPI generates `/openapi.json` from the routes and Pydantic models, including
the examples and documented error responses, and uses it to render Swagger UI.
