from fastapi import FastAPI
from fastapi.responses import RedirectResponse

from app.routes.devices import router

app = FastAPI(title="NetPulse", description="In-memory device monitoring exercise")
app.include_router(router)


@app.get("/", include_in_schema=False)
async def root() -> RedirectResponse:
    return RedirectResponse(url="/docs")
