from abc import ABC, abstractmethod
from typing import Optional

import numpy as np

from src.models.entities import DetectionEvent


class BaseDetector(ABC):
    def __init__(self) -> None:
        self._is_initialized = False

    @abstractmethod
    def initialize(self) -> None:
        pass

    @abstractmethod
    def detect(self, frame: np.ndarray) -> DetectionEvent:
        pass

    @abstractmethod
    def cleanup(self) -> None:
        pass

    @property
    def is_initialized(self) -> bool:
        return self._is_initialized

    def preprocess_frame(self, frame: np.ndarray) -> Optional[np.ndarray]:
        if frame is None or frame.size == 0:
            return None
        return frame

    def check_frame_quality(self, frame: np.ndarray) -> tuple[bool, str]:
        if frame is None:
            return False, "Frame is None"
        if frame.size == 0:
            return False, "Frame is empty"

        brightness = np.mean(frame)
        if brightness < 20:
            return False, f"Frame too dark (brightness: {brightness:.1f})"
        if brightness > 240:
            return False, f"Frame too bright (brightness: {brightness:.1f})"

        blur_score = self._calculate_blur_score(frame)
        if blur_score < 50:
            return False, f"Frame too blurry (score: {blur_score:.1f})"

        return True, "OK"

    def _calculate_blur_score(self, frame: np.ndarray) -> float:
        import cv2
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY) if len(frame.shape) == 3 else frame
        return cv2.Laplacian(gray, cv2.CV_64F).var()
