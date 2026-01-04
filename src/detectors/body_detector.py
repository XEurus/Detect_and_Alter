import logging
from typing import Optional

import cv2
import numpy as np

from src.detectors.base import BaseDetector
from src.models.entities import DetectionEvent, create_detection_event
from src.models.enums import DetectionMode, DetectionResult

logger = logging.getLogger(__name__)


class BodyDetector(BaseDetector):
    def __init__(self) -> None:
        super().__init__()
        self._hog: Optional[cv2.HOGDescriptor] = None

    def initialize(self) -> None:
        if self._is_initialized:
            return

        self._hog = cv2.HOGDescriptor()
        self._hog.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())
        self._is_initialized = True
        logger.info("BodyDetector initialized with HOG+SVM")

    def detect(self, frame: np.ndarray) -> DetectionEvent:
        if not self._is_initialized:
            self.initialize()

        processed_frame = self.preprocess_frame(frame)
        if processed_frame is None:
            return create_detection_event(
                detection_type=DetectionMode.BODY,
                result=DetectionResult.NONE,
            )

        quality_ok, quality_msg = self.check_frame_quality(processed_frame)
        if not quality_ok:
            logger.debug(f"Frame quality check failed: {quality_msg}")

        boxes, weights = self._detect_bodies(processed_frame)

        if len(boxes) == 0:
            return create_detection_event(
                detection_type=DetectionMode.BODY,
                result=DetectionResult.NONE,
            )

        bounding_boxes = [
            (int(x), int(y), int(x + w), int(y + h))
            for (x, y, w, h) in boxes
        ]

        confidence = float(max(weights)) if len(weights) > 0 else None

        logger.info(f"Detected {len(boxes)} body(ies) with max confidence: {confidence:.2f}")

        return create_detection_event(
            detection_type=DetectionMode.BODY,
            result=DetectionResult.BODY_DETECTED,
            confidence=confidence,
            bounding_boxes=bounding_boxes,
        )

    def _detect_bodies(self, frame: np.ndarray) -> tuple[list, list]:
        if self._hog is None:
            return [], []

        boxes, weights = self._hog.detectMultiScale(
            frame,
            winStride=(8, 8),
            padding=(4, 4),
            scale=1.05,
        )

        boxes = self._apply_nms(boxes, weights)

        return boxes, weights

    def _apply_nms(
        self,
        boxes: np.ndarray,
        weights: np.ndarray,
        overlap_thresh: float = 0.65,
    ) -> list:
        if len(boxes) == 0:
            return []

        boxes_list = boxes.tolist()
        weights_list = weights.flatten().tolist() if len(weights) > 0 else [1.0] * len(boxes)

        rects = [(x, y, x + w, y + h) for (x, y, w, h) in boxes_list]
        indices = cv2.dnn.NMSBoxes(
            [[x, y, x2 - x, y2 - y] for (x, y, x2, y2) in rects],
            weights_list,
            score_threshold=0.0,
            nms_threshold=overlap_thresh,
        )

        if len(indices) == 0:
            return boxes_list

        indices = indices.flatten() if hasattr(indices, 'flatten') else list(indices)
        return [boxes_list[i] for i in indices]

    def cleanup(self) -> None:
        self._hog = None
        self._is_initialized = False
        logger.info("BodyDetector cleaned up")

    def draw_detections(
        self,
        frame: np.ndarray,
        bounding_boxes: list[tuple[int, int, int, int]],
        color: tuple[int, int, int] = (0, 255, 0),
        thickness: int = 2,
    ) -> np.ndarray:
        result = frame.copy()
        for (x1, y1, x2, y2) in bounding_boxes:
            cv2.rectangle(result, (x1, y1), (x2, y2), color, thickness)
            cv2.putText(
                result,
                "Person",
                (x1, y1 - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                color,
                thickness,
            )
        return result
