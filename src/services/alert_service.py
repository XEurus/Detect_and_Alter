import logging
import os
from datetime import datetime
from pathlib import Path
from typing import Callable, Optional, TYPE_CHECKING

import cv2
import numpy as np

from src.config.settings import get_config
from src.models.entities import Alert, DetectionEvent, create_alert
from src.models.enums import AlertStatus, AlertType, DetectionResult

if TYPE_CHECKING:
    from src.services.video_service import VideoService
    from src.services.email_service import EmailService

logger = logging.getLogger(__name__)


AlertCallback = Callable[[Alert], None]


class AlertService:
    def __init__(
        self,
        video_service: Optional["VideoService"] = None,
        email_service: Optional["EmailService"] = None,
    ) -> None:
        self._config = get_config()
        self._active_alerts: dict[str, Alert] = {}
        self._on_alert_callbacks: list[AlertCallback] = []
        self._video_service = video_service
        self._email_service = email_service

    def set_video_service(self, video_service: "VideoService") -> None:
        self._video_service = video_service

    def set_email_service(self, email_service: "EmailService") -> None:
        self._email_service = email_service

    def register_callback(self, callback: AlertCallback) -> None:
        self._on_alert_callbacks.append(callback)

    def process_detection(
        self,
        event: DetectionEvent,
        frame: Optional[np.ndarray] = None,
    ) -> Optional[Alert]:
        if not self._should_trigger_alert(event):
            return None

        alert_type = self._get_alert_type(event)
        screenshot_path = self._save_screenshot(frame, event) if frame is not None else ""

        alert = create_alert(
            alert_type=alert_type,
            detection_event=event,
            screenshot_path=screenshot_path,
        )

        self._active_alerts[alert.alert_id] = alert

        logger.warning(f"Alert triggered: {alert.alert_type.value} (ID: {alert.alert_id})")

        if self._video_service and self._config.recording.enabled and frame is not None:
            recording = self._video_service.start_recording(alert.alert_id, frame)
            if recording:
                alert.recording_id = recording.recording_id
                logger.info(f"Recording started for alert {alert.alert_id}")

        if self._email_service and self._config.email.enabled:
            self._email_service.send_alert_email(alert, async_send=True)
            logger.info(f"Email notification queued for alert {alert.alert_id}")

        for callback in self._on_alert_callbacks:
            try:
                callback(alert)
            except Exception as e:
                logger.error(f"Alert callback failed: {e}")

        return alert

    def _should_trigger_alert(self, event: DetectionEvent) -> bool:
        return event.result in (
            DetectionResult.BODY_DETECTED,
            DetectionResult.UNKNOWN_FACE,
        )

    def _get_alert_type(self, event: DetectionEvent) -> AlertType:
        if event.result == DetectionResult.BODY_DETECTED:
            return AlertType.BODY_INTRUSION
        elif event.result == DetectionResult.UNKNOWN_FACE:
            return AlertType.STRANGER_DETECTED
        return AlertType.BODY_INTRUSION

    def _save_screenshot(
        self,
        frame: np.ndarray,
        event: DetectionEvent,
    ) -> str:
        screenshots_dir = Path(self._config.paths.screenshots)
        screenshots_dir.mkdir(parents=True, exist_ok=True)

        date_str = datetime.now().strftime("%Y-%m-%d")
        date_dir = screenshots_dir / date_str
        date_dir.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now().strftime("%H%M%S_%f")
        filename = f"{event.event_id}_{timestamp}.jpg"
        filepath = date_dir / filename

        frame_with_boxes = self._draw_bounding_boxes(frame, event.bounding_boxes)
        cv2.imwrite(str(filepath), frame_with_boxes)

        logger.debug(f"Screenshot saved: {filepath}")
        return str(filepath)

    def _draw_bounding_boxes(
        self,
        frame: np.ndarray,
        bounding_boxes: list[tuple[int, int, int, int]],
    ) -> np.ndarray:
        result = frame.copy()
        for (x1, y1, x2, y2) in bounding_boxes:
            cv2.rectangle(result, (x1, y1), (x2, y2), (0, 0, 255), 2)
        return result

    def get_active_alerts(self) -> list[Alert]:
        return [
            alert for alert in self._active_alerts.values()
            if alert.status == AlertStatus.ACTIVE
        ]

    def acknowledge_alert(self, alert_id: str) -> bool:
        if alert_id not in self._active_alerts:
            return False
        self._active_alerts[alert_id].acknowledge()
        logger.info(f"Alert acknowledged: {alert_id}")
        return True

    def resolve_alert(self, alert_id: str) -> bool:
        if alert_id not in self._active_alerts:
            return False
        self._active_alerts[alert_id].resolve()
        logger.info(f"Alert resolved: {alert_id}")
        return True

    def get_alert(self, alert_id: str) -> Optional[Alert]:
        return self._active_alerts.get(alert_id)

    def set_recording_id(self, alert_id: str, recording_id: str) -> bool:
        if alert_id not in self._active_alerts:
            return False
        self._active_alerts[alert_id].recording_id = recording_id
        return True