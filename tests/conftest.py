import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))


@pytest.fixture
def sample_config():
    return {
        "detection": {"mode": "body", "rate": 5},
        "camera": {"index": 0},
        "email": {
            "enabled": False,
            "smtp_host": "localhost",
            "smtp_port": 587,
            "username": "test",
            "password": "test",
            "from_addr": "test@example.com",
            "to_addrs": ["recipient@example.com"],
            "use_tls": False,
        },
        "recording": {"enabled": False, "stop_delay": 30, "max_duration": 300},
        "paths": {
            "recordings": "data/recordings",
            "known_faces": "data/known_faces",
            "logs": "data/logs",
            "screenshots": "data/screenshots",
        },
        "logging": {"level": "DEBUG", "max_size_mb": 10, "backup_count": 5},
        "face_recognition": {"tolerance": 0.6, "model": "hog"},
    }
