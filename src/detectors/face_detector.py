import logging
from typing import Optional

import numpy as np

from src.config.settings import get_config
from src.detectors.base import BaseDetector
from src.models.entities import DetectionEvent, create_detection_event
from src.models.enums import DetectionMode, DetectionResult
from src.services.face_registry import FaceRegistry

logger = logging.getLogger(__name__)


class FaceDetector(BaseDetector):
    def __init__(self, face_registry: Optional[FaceRegistry] = None) -> None:
        super().__init__()
        self._config = get_config()
        self._face_registry = face_registry or FaceRegistry()
        self._face_locations_model = self._config.face_recognition.model

    def initialize(self) -> None:
        if self._is_initialized:
            return

        try:
            import face_recognition
            self._face_recognition = face_recognition
        except ImportError:
            raise RuntimeError("face_recognition library not installed")

        count = self._face_registry.load_known_faces()
        logger.info(f"FaceDetector initialized with {count} known faces")
        self._is_initialized = True

    def detect(self, frame: np.ndarray) -> DetectionEvent:
        if not self._is_initialized:
            self.initialize()

        processed_frame = self.preprocess_frame(frame)
        if processed_frame is None:
            return create_detection_event(
                detection_type=DetectionMode.FACE,
                result=DetectionResult.NONE,
            )

        rgb_frame = self._bgr_to_rgb(processed_frame)

        face_locations = self._face_recognition.face_locations(
            rgb_frame,
            model=self._face_locations_model,
        )

        if len(face_locations) == 0:
            return create_detection_event(
                detection_type=DetectionMode.FACE,
                result=DetectionResult.NONE,
            )

        face_encodings = self._face_recognition.face_encodings(
            rgb_frame,
            face_locations,
        )

        bounding_boxes = [
            (left, top, right, bottom)
            for (top, right, bottom, left) in face_locations
        ]

        for encoding in face_encodings:
            matched_id, confidence = self._face_registry.find_match(encoding)

            if matched_id is not None:
                face = self._face_registry.get_face(matched_id)
                logger.info(f"Known face detected: {face.person_name if face else matched_id}")
                return create_detection_event(
                    detection_type=DetectionMode.FACE,
                    result=DetectionResult.KNOWN_FACE,
                    confidence=confidence,
                    bounding_boxes=bounding_boxes,
                    matched_person_id=matched_id,
                )

        logger.warning(f"Unknown face(s) detected: {len(face_encodings)}")
        return create_detection_event(
            detection_type=DetectionMode.FACE,
            result=DetectionResult.UNKNOWN_FACE,
            confidence=None,
            bounding_boxes=bounding_boxes,
        )

    def _bgr_to_rgb(self, frame: np.ndarray) -> np.ndarray:
        import cv2
        return cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    def cleanup(self) -> None:
        self._is_initialized = False
        logger.info("FaceDetector cleaned up")

    def draw_detections(
        self,
        frame: np.ndarray,
        bounding_boxes: list[tuple[int, int, int, int]],
        is_known: bool = False,
        name: Optional[str] = None,
    ) -> np.ndarray:
        import cv2

        result = frame.copy()
        color = (0, 255, 0) if is_known else (0, 0, 255)
        label = name if name else ("Known" if is_known else "Unknown")

        for (left, top, right, bottom) in bounding_boxes:
            cv2.rectangle(result, (left, top), (right, bottom), color, 2)
            cv2.putText(
                result,
                label,
                (left, top - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                color,
                2,
            )

        return result

    @property
    def face_registry(self) -> FaceRegistry:
        return self._face_registry
