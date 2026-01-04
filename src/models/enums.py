from enum import Enum


class DetectionMode(str, Enum):
    BODY = "body"
    FACE = "face"


class DetectionResult(str, Enum):
    NONE = "none"
    BODY_DETECTED = "body_detected"
    KNOWN_FACE = "known_face"
    UNKNOWN_FACE = "unknown_face"


class AlertType(str, Enum):
    BODY_INTRUSION = "body_intrusion"
    STRANGER_DETECTED = "stranger_detected"


class AlertStatus(str, Enum):
    ACTIVE = "active"
    ACKNOWLEDGED = "acknowledged"
    RESOLVED = "resolved"


class RecordingStatus(str, Enum):
    RECORDING = "recording"
    COMPLETED = "completed"
    FAILED = "failed"


class NotificationStatus(str, Enum):
    PENDING = "pending"
    SENT = "sent"
    FAILED = "failed"


class NotificationChannel(str, Enum):
    EMAIL = "email"


class LogLevel(str, Enum):
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
