# NetPulse

<img width="2880" height="2184" alt="screencapture-127-0-0-1-8000-docs-2026-12-01-15_09_28" src="https://github.com/user-attachments/assets/1154413d-d3cd-4a33-8b7a-47cdaa397096" />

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

2. In `PATCH /devices/{device_id}/status`, enter `RTR-101` as the ID and
   `{"status": "offline"}` as the request body. Execute twice; both return 200.
3. Execute `GET /alerts`: there should be exactly one alert. Registering the
   same ID again returns 409. Restart the server for a clean slate or use
   another ID.

For submission, capture the six Swagger endpoints, successful registration,
the single alert after two updates, and passing pytest output.

## Architecture

The **routes** validate requests and translate service errors into HTTP
responses. The **service** enforces uniqueness and detects status transitions.
The **repository** owns device and alert storage and returns copies. The
**event** records an alert with a UTC timestamp when a device goes offline.
These modules are deployed together as one modular monolith.

A future database repository can implement the same `DeviceRepository`
interface and be passed to `DeviceService`, leaving its business rules intact.
FastAPI generates `/openapi.json` from the routes and Pydantic models, including
the examples and documented error responses, and uses it to render Swagger UI.
