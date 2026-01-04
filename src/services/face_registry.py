import json
import logging
import shutil
from pathlib import Path
from typing import Optional

import numpy as np

from src.config.settings import get_config
from src.models.entities import KnownFace

logger = logging.getLogger(__name__)


class FaceRegistry:
    def __init__(self) -> None:
        self._config = get_config()
        self._known_faces: dict[str, KnownFace] = {}
        self._encodings: list[np.ndarray] = []
        self._person_ids: list[str] = []

    def load_known_faces(self) -> int:
        faces_dir = Path(self._config.paths.known_faces)
        if not faces_dir.exists():
            logger.info("Known faces directory does not exist")
            return 0

        self._known_faces.clear()
        self._encodings.clear()
        self._person_ids.clear()

        count = 0
        for person_dir in faces_dir.iterdir():
            if not person_dir.is_dir():
                continue

            metadata_path = person_dir / "metadata.json"
            encoding_path = person_dir / "encoding.npy"

            if not metadata_path.exists() or not encoding_path.exists():
                logger.warning(f"Incomplete face data in {person_dir}")
                continue

            try:
                with open(metadata_path, "r", encoding="utf-8") as f:
                    metadata = json.load(f)

                encoding = np.load(encoding_path)

                face = KnownFace.from_dict(metadata, encoding)
                self._known_faces[face.person_id] = face
                self._encodings.append(encoding)
                self._person_ids.append(face.person_id)
                count += 1

            except Exception as e:
                logger.error(f"Failed to load face from {person_dir}: {e}")

        logger.info(f"Loaded {count} known faces")
        return count

    def register_face(
        self,
        person_name: str,
        image_path: str,
        notes: Optional[str] = None,
    ) -> Optional[KnownFace]:
        try:
            import face_recognition
        except ImportError:
            logger.error("face_recognition library not installed")
            return None

        image = face_recognition.load_image_file(image_path)
        encodings = face_recognition.face_encodings(image)

        if len(encodings) == 0:
            logger.error(f"No face found in image: {image_path}")
            return None

        if len(encodings) > 1:
            logger.warning(f"Multiple faces found in image, using first one: {image_path}")

        encoding = encodings[0]

        face = KnownFace(
            person_name=person_name,
            face_encoding=encoding,
            image_path=image_path,
            notes=notes,
        )

        self._save_face(face, image_path)
        self._known_faces[face.person_id] = face
        self._encodings.append(encoding)
        self._person_ids.append(face.person_id)

        logger.info(f"Registered face: {person_name} (ID: {face.person_id})")
        return face

    def _save_face(self, face: KnownFace, original_image_path: str) -> None:
        faces_dir = Path(self._config.paths.known_faces)
        person_dir = faces_dir / face.person_id
        person_dir.mkdir(parents=True, exist_ok=True)

        metadata_path = person_dir / "metadata.json"
        with open(metadata_path, "w", encoding="utf-8") as f:
            json.dump(face.to_dict(), f, ensure_ascii=False, indent=2)

        encoding_path = person_dir / "encoding.npy"
        np.save(encoding_path, face.face_encoding)

        image_path = person_dir / "original.jpg"
        shutil.copy2(original_image_path, image_path)
        face.image_path = str(image_path)

    def delete_face(self, person_id: str) -> bool:
        if person_id not in self._known_faces:
            return False

        faces_dir = Path(self._config.paths.known_faces)
        person_dir = faces_dir / person_id

        if person_dir.exists():
            shutil.rmtree(person_dir)

        del self._known_faces[person_id]

        if person_id in self._person_ids:
            idx = self._person_ids.index(person_id)
            self._person_ids.pop(idx)
            self._encodings.pop(idx)

        logger.info(f"Deleted face: {person_id}")
        return True

    def find_match(
        self,
        face_encoding: np.ndarray,
        tolerance: Optional[float] = None,
    ) -> tuple[Optional[str], float]:
        if len(self._encodings) == 0:
            return None, 0.0

        try:
            import face_recognition
        except ImportError:
            logger.error("face_recognition library not installed")
            return None, 0.0

        if tolerance is None:
            tolerance = self._config.face_recognition.tolerance

        distances = face_recognition.face_distance(self._encodings, face_encoding)
        min_idx = np.argmin(distances)
        min_distance = distances[min_idx]

        if min_distance <= tolerance:
            person_id = self._person_ids[min_idx]
            confidence = 1.0 - min_distance
            return person_id, confidence

        return None, 1.0 - min_distance

    def get_face(self, person_id: str) -> Optional[KnownFace]:
        return self._known_faces.get(person_id)

    def list_faces(self) -> list[KnownFace]:
        return list(self._known_faces.values())

    @property
    def count(self) -> int:
        return len(self._known_faces)

    @property
    def encodings(self) -> list[np.ndarray]:
        return self._encodings

    @property
    def person_ids(self) -> list[str]:
        return self._person_ids
