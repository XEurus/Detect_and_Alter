import logging
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Optional

from src.config.settings import get_config
from src.models.enums import LogLevel

_logger_initialized = False


def setup_logging(
    log_dir: Optional[str] = None,
    level: Optional[LogLevel] = None,
    max_size_mb: Optional[int] = None,
    backup_count: Optional[int] = None,
) -> None:
    global _logger_initialized
    if _logger_initialized:
        return

    config = get_config()

    log_dir = log_dir or config.paths.logs
    level = level or config.logging.level
    max_size_mb = max_size_mb or config.logging.max_size_mb
    backup_count = backup_count or config.logging.backup_count

    log_path = Path(log_dir)
    log_path.mkdir(parents=True, exist_ok=True)

    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, level.value))

    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(getattr(logging, level.value))
    console_handler.setFormatter(formatter)
    root_logger.addHandler(console_handler)

    file_handler = RotatingFileHandler(
        filename=log_path / "face_detect.log",
        maxBytes=max_size_mb * 1024 * 1024,
        backupCount=backup_count,
        encoding="utf-8",
    )
    file_handler.setLevel(getattr(logging, level.value))
    file_handler.setFormatter(formatter)
    root_logger.addHandler(file_handler)

    alert_handler = RotatingFileHandler(
        filename=log_path / "alerts.log",
        maxBytes=max_size_mb * 1024 * 1024,
        backupCount=backup_count,
        encoding="utf-8",
    )
    alert_handler.setLevel(logging.WARNING)
    alert_handler.setFormatter(formatter)

    alert_logger = logging.getLogger("alerts")
    alert_logger.addHandler(alert_handler)

    _logger_initialized = True
    logging.info("Logging system initialized")


def get_logger(name: str) -> logging.Logger:
    if not _logger_initialized:
        setup_logging()
    return logging.getLogger(name)


def log_detection_event(event_type: str, result: str, confidence: Optional[float] = None) -> None:
    logger = get_logger("detection")
    msg = f"Detection: type={event_type}, result={result}"
    if confidence is not None:
        msg += f", confidence={confidence:.2f}"
    logger.info(msg)


def log_alert(alert_type: str, alert_id: str) -> None:
    logger = get_logger("alerts")
    logger.warning(f"ALERT: type={alert_type}, id={alert_id}")
