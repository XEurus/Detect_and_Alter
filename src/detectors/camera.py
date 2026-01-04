import logging
from typing import Optional

import cv2
import numpy as np

logger = logging.getLogger(__name__)


class Camera:
    def __init__(self, camera_index: int = 0) -> None:
        self.camera_index = camera_index
        self._capture: Optional[cv2.VideoCapture] = None
        self._is_opened = False

    def open(self) -> bool:
        if self._is_opened:
            return True

        self._capture = cv2.VideoCapture(self.camera_index)
        if not self._capture.isOpened():
            logger.error(f"Failed to open camera at index {self.camera_index}")
            return False

        self._is_opened = True
        logger.info(f"Camera opened at index {self.camera_index}")
        return True

    def close(self) -> None:
        if self._capture is not None:
            self._capture.release()
            self._capture = None
        self._is_opened = False
        logger.info("Camera closed")

    def read_frame(self) -> Optional[np.ndarray]:
        if not self._is_opened or self._capture is None:
            logger.warning("Attempted to read from closed camera")
            return None

        ret, frame = self._capture.read()
        if not ret:
            logger.warning("Failed to read frame from camera")
            return None

        return frame

    @property
    def is_opened(self) -> bool:
        return self._is_opened

    @property
    def frame_width(self) -> int:
        if self._capture is None:
            return 0
        return int(self._capture.get(cv2.CAP_PROP_FRAME_WIDTH))

    @property
    def frame_height(self) -> int:
        if self._capture is None:
            return 0
        return int(self._capture.get(cv2.CAP_PROP_FRAME_HEIGHT))

    @property
    def fps(self) -> float:
        if self._capture is None:
            return 0.0
        return self._capture.get(cv2.CAP_PROP_FPS)

    def __enter__(self) -> "Camera":
        self.open()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self.close()
