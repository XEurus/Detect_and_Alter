from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from datetime import datetime

router = APIRouter(prefix="/api/v1", tags=["intrusion-detection"])


class SystemStatus(BaseModel):
    running: bool
    mode: str
    uptime: int
    total_detections: int
    total_alerts: int
    active_alerts: int


class AlertResponse(BaseModel):
    alert_id: str
    triggered_at: datetime
    alert_type: str
    status: str
    screenshot_url: Optional[str] = None
    recording_id: Optional[str] = None


@router.get("/system/status", response_model=SystemStatus)
async def get_system_status():
    return SystemStatus(
        running=False,
        mode="body",
        uptime=0,
        total_detections=0,
        total_alerts=0,
        active_alerts=0,
    )


@router.post("/detection/start")
async def start_detection():
    raise HTTPException(status_code=501, detail="Not implemented - use CLI")


@router.post("/detection/stop")
async def stop_detection():
    raise HTTPException(status_code=501, detail="Not implemented - use CLI")


@router.get("/alerts")
async def list_alerts():
    return {"items": [], "total": 0, "page": 1, "limit": 20}


@router.get("/alerts/{alert_id}", response_model=AlertResponse)
async def get_alert(alert_id: str):
    raise HTTPException(status_code=404, detail="Alert not found")


@router.get("/recordings")
async def list_recordings():
    return {"items": [], "total": 0, "page": 1, "limit": 20}


@router.get("/faces")
async def list_known_faces():
    return {"items": [], "total": 0, "page": 1, "limit": 20}
