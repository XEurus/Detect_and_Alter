import logging
import os
import threading
import time
from datetime import datetime
from pathlib import Path
from typing import Optional, TYPE_CHECKING

import cv2
import numpy as np

from src.config.settings import get_config
from src.models.entities import Recording
from src.models.enums import RecordingStatus

if TYPE_CHECKING:
    from src.detectors.camera import Camera

logger = logging.getLogger(__name__)


class VideoService:
    def __init__(self) -> None:
        self._config = get_config()
        self._current_recording: Optional[Recording] = None
        self._video_writer: Optional[cv2.VideoWriter] = None
        self._is_recording = False
        self._last_detection_time: Optional[float] = None
        self._lock = threading.Lock()
        self._stop_timer: Optional[threading.Timer] = None
        self._camera: Optional["Camera"] = None
        self._recording_thread: Optional[threading.Thread] = None
        self._stop_recording_flag = threading.Event()

    def set_camera(self, camera: "Camera") -> None:
        self._camera = camera

    def start_recording(self, alert_id: str, frame: np.ndarray) -> Optional[Recording]:
        with self._lock:
            if self._is_recording:
                self._last_detection_time = time.time()
                return self._current_recording

            if self._camera is None:
                logger.error("Camera not set for VideoService")
                return None

            recordings_dir = Path(self._config.paths.recordings)
            date_str = datetime.now().strftime("%Y-%m-%d")
            date_dir = recordings_dir / date_str
            date_dir.mkdir(parents=True, exist_ok=True)

            timestamp = datetime.now().strftime("%H%M%S_%f")
            filename = f"{alert_id}_{timestamp}.avi"
            filepath = date_dir / filename

            height, width = frame.shape[:2]
            fourcc = cv2.VideoWriter_fourcc(*"XVID")

            camera_fps = self._camera.fps
            if camera_fps <= 0:
                camera_fps = self._config.recording.fps
            fps = camera_fps

            self._video_writer = cv2.VideoWriter(
                str(filepath),
                fourcc,
                fps,
                (width, height),
            )

            if not self._video_writer.isOpened():
                logger.error(f"Failed to create video writer: {filepath}")
                return None

            self._current_recording = Recording(
                alert_id=alert_id,
                file_path=str(filepath),
                status=RecordingStatus.RECORDING,
            )

            self._is_recording = True
            self._last_detection_time = time.time()
            self._stop_recording_flag.clear()

            self._recording_thread = threading.Thread(
                target=self._recording_loop,
                args=(fps,),
                daemon=True,
            )
            self._recording_thread.start()

            logger.info(f"Started recording at {fps} FPS: {filepath}")
            return self._current_recording

    def _recording_loop(self, fps: float) -> None:
        interval = 1.0 / fps
        logger.debug(f"Recording loop started at {fps} FPS (interval: {interval:.4f}s)")

        while not self._stop_recording_flag.is_set():
            loop_start = time.time()

            if self._camera is None:
                break

            frame = self._camera.read_frame()
            if frame is not None:
                with self._lock:
                    if self._video_writer is not None and self._is_recording:
                        self._video_writer.write(frame)

            elapsed = time.time() - loop_start
            sleep_time = max(0, interval - elapsed)
            if sleep_time > 0:
                time.sleep(sleep_time)

        logger.debug("Recording loop ended")

    def write_frame(self, frame: np.ndarray) -> bool:
        return True

    def update_detection_time(self) -> None:
        with self._lock:
            self._last_detection_time = time.time()
            if self._stop_timer is not None:
                self._stop_timer.cancel()
                self._stop_timer = None

    def check_stop_delay(self) -> bool:
        with self._lock:
            if not self._is_recording:
                return False

            if self._last_detection_time is None:
                return False

            elapsed = time.time() - self._last_detection_time
            return elapsed >= self._config.recording.stop_delay

    def schedule_stop(self, callback: Optional[callable] = None) -> None:
        stop_delay = self._config.recording.stop_delay

        def _delayed_stop():
            if self.check_stop_delay():
                self.stop_recording()
                if callback:
                    callback(self._current_recording)

        with self._lock:
            if self._stop_timer is not None:
                self._stop_timer.cancel()
            self._stop_timer = threading.Timer(stop_delay, _delayed_stop)
            self._stop_timer.start()

    def stop_recording(self) -> Optional[Recording]:
        with self._lock:
            if not self._is_recording:
                return None

            self._stop_recording_flag.set()

            if self._stop_timer is not None:
                self._stop_timer.cancel()
                self._stop_timer = None

        if self._recording_thread is not None:
            self._recording_thread.join(timeout=2.0)
            self._recording_thread = None

        with self._lock:
            if self._video_writer is not None:
                self._video_writer.release()
                self._video_writer = None

            self._is_recording = False

            if self._current_recording is not None:
                filepath = Path(self._current_recording.file_path)
                if filepath.exists():
                    file_size = filepath.stat().st_size
                    duration = int(
                        (datetime.now() - self._current_recording.start_time).total_seconds()
                    )
                    self._current_recording.complete(file_size, duration)
                    logger.info(
                        f"Recording completed: {filepath} "
                        f"({file_size} bytes, {duration}s)"
                    )
                else:
                    self._current_recording.fail()
                    logger.error(f"Recording file not found: {filepath}")

            recording = self._current_recording
            self._current_recording = None
            return recording

    def check_max_duration(self) -> bool:
        with self._lock:
            if not self._is_recording or self._current_recording is None:
                return False

            elapsed = (datetime.now() - self._current_recording.start_time).total_seconds()
            return elapsed >= self._config.recording.max_duration

    def check_disk_space(self, min_mb: int = 100) -> tuple[bool, int]:
        recordings_dir = Path(self._config.paths.recordings)
        recordings_dir.mkdir(parents=True, exist_ok=True)

        stat = os.statvfs(recordings_dir)
        free_mb = (stat.f_bavail * stat.f_frsize) // (1024 * 1024)

        return free_mb >= min_mb, free_mb

    @property
    def is_recording(self) -> bool:
        return self._is_recording

    @property
    def current_recording(self) -> Optional[Recording]:
        return self._current_recording
