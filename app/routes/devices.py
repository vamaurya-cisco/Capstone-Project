from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.db.dependencies import get_device_service, get_probe_device
from app.models import AlertResponse, DeviceCreate, DeviceResponse, DeviceSummary, StatusUpdate
from app.services.device_service import DeviceService
from app.services.probe import ProbeResult, simulate_device_probe

router = APIRouter()
Service = Annotated[DeviceService, Depends(get_device_service)]


@router.post(
    "/devices",
    response_model=DeviceResponse,
    status_code=status.HTTP_201_CREATED,
    responses={409: {"description": "Device ID already exists"}},
)
def register_device(device: DeviceCreate, service: Service) -> DeviceResponse:
    return service.register(device)


@router.get("/devices", response_model=list[DeviceResponse])
def list_devices(service: Service) -> list[DeviceResponse]:
    return service.list()


@router.get("/devices/summary", response_model=DeviceSummary)
def get_device_summary(service: Service) -> DeviceSummary:
    return service.get_device_summary()


@router.get(
    "/devices/{device_id}",
    response_model=DeviceResponse,
    responses={404: {"description": "Device not found"}},
)
def get_device(device_id: str, service: Service) -> DeviceResponse:
    return service.get(device_id)


@router.get(
    "/devices/{device_id}/probe",
    responses={404: {"description": "Device not found"}},
)
async def probe_device(
    device_id: str, device: Annotated[DeviceResponse, Depends(get_probe_device)]
) -> ProbeResult:
    return await simulate_device_probe(device_id)


@router.patch(
    "/devices/{device_id}/status",
    response_model=DeviceResponse,
    responses={404: {"description": "Device not found"}},
)
def update_status(device_id: str, update: StatusUpdate, service: Service) -> DeviceResponse:
    return service.update_status(device_id, update.status)


@router.get("/alerts", response_model=list[AlertResponse])
def list_alerts(service: Service) -> list[AlertResponse]:
    return service.list_alerts()


@router.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}
