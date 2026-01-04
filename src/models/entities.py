import uuid
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional

import numpy as np

from src.models.enums import (
    AlertStatus,
    AlertType,
    DetectionMode,
    DetectionResult,
    NotificationChannel,
    NotificationStatus,
    RecordingStatus,
)


@dataclass
class DetectionEvent:
    event_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: datetime = field(default_factory=datetime.now)
    detection_type: DetectionMode = DetectionMode.BODY
    result: DetectionResult = DetectionResult.NONE
    confidence: Optional[float] = None
    frame_path: Optional[str] = None
    matched_person_id: Optional[str] = None
    bounding_boxes: list[tuple[int, int, int, int]] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "event_id": self.event_id,
            "timestamp": self.timestamp.isoformat(),
            "detection_type": self.detection_type.value,
            "result": self.result.value,
            "confidence": self.confidence,
            "frame_path": self.frame_path,
            "matched_person_id": self.matched_person_id,
            "bounding_boxes": self.bounding_boxes,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "DetectionEvent":
        return cls(
            event_id=data["event_id"],
            timestamp=datetime.fromisoformat(data["timestamp"]),
            detection_type=DetectionMode(data["detection_type"]),
            result=DetectionResult(data["result"]),
            confidence=data.get("confidence"),
            frame_path=data.get("frame_path"),
            matched_person_id=data.get("matched_person_id"),
            bounding_boxes=data.get("bounding_boxes", []),
        )


@dataclass
class Alert:
    alert_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    triggered_at: datetime = field(default_factory=datetime.now)
    alert_type: AlertType = AlertType.BODY_INTRUSION
    detection_event_id: str = ""
    screenshot_path: str = ""
    status: AlertStatus = AlertStatus.ACTIVE
    recording_id: Optional[str] = None

    def to_dict(self) -> dict:
        return {
            "alert_id": self.alert_id,
            "triggered_at": self.triggered_at.isoformat(),
            "alert_type": self.alert_type.value,
            "detection_event_id": self.detection_event_id,
            "screenshot_path": self.screenshot_path,
            "status": self.status.value,
            "recording_id": self.recording_id,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Alert":
        return cls(
            alert_id=data["alert_id"],
            triggered_at=datetime.fromisoformat(data["triggered_at"]),
            alert_type=AlertType(data["alert_type"]),
            detection_event_id=data["detection_event_id"],
            screenshot_path=data["screenshot_path"],
            status=AlertStatus(data["status"]),
            recording_id=data.get("recording_id"),
        )

    def acknowledge(self) -> None:
        self.status = AlertStatus.ACKNOWLEDGED

    def resolve(self) -> None:
        self.status = AlertStatus.RESOLVED


@dataclass
class KnownFace:
    person_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    person_name: str = ""
    face_encoding: Optional[np.ndarray] = None
    registered_at: datetime = field(default_factory=datetime.now)
    image_path: str = ""
    notes: Optional[str] = None

    def to_dict(self) -> dict:
        return {
            "person_id": self.person_id,
            "person_name": self.person_name,
            "registered_at": self.registered_at.isoformat(),
            "image_path": self.image_path,
            "notes": self.notes,
        }

    @classmethod
    def from_dict(cls, data: dict, encoding: Optional[np.ndarray] = None) -> "KnownFace":
        return cls(
            person_id=data["person_id"],
            person_name=data["person_name"],
            face_encoding=encoding,
            registered_at=datetime.fromisoformat(data["registered_at"]),
            image_path=data["image_path"],
            notes=data.get("notes"),
        )


@dataclass
class Recording:
    recording_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    alert_id: str = ""
    start_time: datetime = field(default_factory=datetime.now)
    end_time: Optional[datetime] = None
    file_path: str = ""
    file_size: Optional[int] = None
    duration: Optional[int] = None
    status: RecordingStatus = RecordingStatus.RECORDING

    def to_dict(self) -> dict:
        return {
            "recording_id": self.recording_id,
            "alert_id": self.alert_id,
            "start_time": self.start_time.isoformat(),
            "end_time": self.end_time.isoformat() if self.end_time else None,
            "file_path": self.file_path,
            "file_size": self.file_size,
            "duration": self.duration,
            "status": self.status.value,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Recording":
        return cls(
            recording_id=data["recording_id"],
            alert_id=data["alert_id"],
            start_time=datetime.fromisoformat(data["start_time"]),
            end_time=datetime.fromisoformat(data["end_time"]) if data.get("end_time") else None,
            file_path=data["file_path"],
            file_size=data.get("file_size"),
            duration=data.get("duration"),
            status=RecordingStatus(data["status"]),
        )

    def complete(self, file_size: int, duration: int) -> None:
        self.end_time = datetime.now()
        self.file_size = file_size
        self.duration = duration
        self.status = RecordingStatus.COMPLETED

    def fail(self) -> None:
        self.end_time = datetime.now()
        self.status = RecordingStatus.FAILED


@dataclass
class Notification:
    notification_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    alert_id: str = ""
    sent_at: Optional[datetime] = None
    channel: NotificationChannel = NotificationChannel.EMAIL
    status: NotificationStatus = NotificationStatus.PENDING
    error_message: Optional[str] = None
    retry_count: int = 0

    def to_dict(self) -> dict:
        return {
            "notification_id": self.notification_id,
            "alert_id": self.alert_id,
            "sent_at": self.sent_at.isoformat() if self.sent_at else None,
            "channel": self.channel.value,
            "status": self.status.value,
            "error_message": self.error_message,
            "retry_count": self.retry_count,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Notification":
        return cls(
            notification_id=data["notification_id"],
            alert_id=data["alert_id"],
            sent_at=datetime.fromisoformat(data["sent_at"]) if data.get("sent_at") else None,
            channel=NotificationChannel(data["channel"]),
            status=NotificationStatus(data["status"]),
            error_message=data.get("error_message"),
            retry_count=data.get("retry_count", 0),
        )

    def mark_sent(self) -> None:
        self.sent_at = datetime.now()
        self.status = NotificationStatus.SENT

    def mark_failed(self, error: str) -> None:
        self.error_message = error
        self.status = NotificationStatus.FAILED
        self.retry_count += 1


def create_detection_event(
    detection_type: DetectionMode,
    result: DetectionResult,
    confidence: Optional[float] = None,
    bounding_boxes: Optional[list[tuple[int, int, int, int]]] = None,
    matched_person_id: Optional[str] = None,
) -> DetectionEvent:
    return DetectionEvent(
        detection_type=detection_type,
        result=result,
        confidence=confidence,
        bounding_boxes=bounding_boxes or [],
        matched_person_id=matched_person_id,
    )


def create_alert(
    alert_type: AlertType,
    detection_event: DetectionEvent,
    screenshot_path: str,
) -> Alert:
    return Alert(
        alert_type=alert_type,
        detection_event_id=detection_event.event_id,
        screenshot_path=screenshot_path,
    )
