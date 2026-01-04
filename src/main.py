import argparse
import logging
import signal
import sys
import time
from typing import Optional

from src.config.logging import setup_logging
from src.config.settings import get_config, load_config, set_config
from src.detectors.base import BaseDetector
from src.detectors.body_detector import BodyDetector
from src.detectors.camera import Camera
from src.models.enums import DetectionMode, DetectionResult
from src.services.alert_service import AlertService
from src.services.video_service import VideoService
from src.services.email_service import EmailService

logger = logging.getLogger(__name__)

_running = True


def signal_handler(signum, frame):
    global _running
    logger.info(f"Received signal {signum}, shutting down...")
    _running = False


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="入侵检测报警系统 - 人体检测和陌生人脸识别"
    )
    parser.add_argument(
        "--config",
        type=str,
        default="config/config.yaml",
        help="配置文件路径 (默认: config/config.yaml)",
    )
    parser.add_argument(
        "--mode",
        type=str,
        choices=["body", "face"],
        help="检测模式: body (人体检测) 或 face (人脸检测)",
    )
    parser.add_argument(
        "--camera",
        type=int,
        help="摄像头索引 (默认: 0)",
    )
    parser.add_argument(
        "--rate",
        type=int,
        help="每秒检测次数 (默认: 5)",
    )
    return parser.parse_args()


def get_detector(mode: DetectionMode) -> BaseDetector:
    if mode == DetectionMode.BODY:
        return BodyDetector()
    elif mode == DetectionMode.FACE:
        from src.detectors.face_detector import FaceDetector
        return FaceDetector()
    else:
        raise ValueError(f"Unknown detection mode: {mode}")


def run_detection_loop(
    camera: Camera,
    detector: BaseDetector,
    alert_service: AlertService,
    video_service: VideoService,
    detection_rate: int,
) -> None:
    global _running

    interval = 1.0 / detection_rate
    logger.info(f"Starting detection loop at {detection_rate} Hz (interval: {interval:.3f}s)")

    detector.initialize()

    detection_count = 0
    alert_count = 0

    while _running:
        loop_start = time.time()

        frame = camera.read_frame()
        if frame is None:
            logger.warning("Failed to read frame, retrying...")
            time.sleep(0.1)
            continue

        event = detector.detect(frame)
        detection_count += 1

        if video_service.is_recording:
            if event.result in (DetectionResult.BODY_DETECTED, DetectionResult.UNKNOWN_FACE):
                video_service.update_detection_time()
            elif video_service.check_stop_delay():
                video_service.stop_recording()
            elif video_service.check_max_duration():
                logger.info("Max recording duration reached")
                video_service.stop_recording()

        alert = alert_service.process_detection(event, frame)
        if alert is not None:
            alert_count += 1
            logger.warning(f"Alert #{alert_count}: {alert.alert_type.value}")

        elapsed = time.time() - loop_start
        sleep_time = max(0, interval - elapsed)
        if sleep_time > 0:
            time.sleep(sleep_time)

        if detection_count % 100 == 0:
            logger.info(f"Detection stats: {detection_count} frames, {alert_count} alerts")

    if video_service.is_recording:
        video_service.stop_recording()

    logger.info(f"Detection loop ended. Total: {detection_count} frames, {alert_count} alerts")


def main() -> int:
    args = parse_args()

    config = load_config(args.config)

    if args.mode:
        config.detection.mode = DetectionMode(args.mode)
    if args.camera is not None:
        config.camera.index = args.camera
    if args.rate is not None:
        config.detection.rate = args.rate

    set_config(config)
    setup_logging()

    logger.info("=" * 60)
    logger.info("入侵检测报警系统启动")
    logger.info(f"检测模式: {config.detection.mode.value}")
    logger.info(f"检测频率: {config.detection.rate} Hz")
    logger.info(f"摄像头索引: {config.camera.index}")
    logger.info("=" * 60)

    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    camera = Camera(config.camera.index)
    if not camera.open():
        logger.error("Failed to open camera")
        return 1

    try:
        detector = get_detector(config.detection.mode)
        video_service = VideoService()
        video_service.set_camera(camera)
        email_service = EmailService()
        alert_service = AlertService(
            video_service=video_service,
            email_service=email_service,
        )

        has_space, free_mb = video_service.check_disk_space()
        if not has_space:
            logger.warning(f"Low disk space: {free_mb}MB available")

        logger.info(f"Camera FPS: {camera.fps}")

        run_detection_loop(
            camera=camera,
            detector=detector,
            alert_service=alert_service,
            video_service=video_service,
            detection_rate=config.detection.rate,
        )
    except KeyboardInterrupt:
        logger.info("Interrupted by user")
    except Exception as e:
        logger.exception(f"Fatal error: {e}")
        return 1
    finally:
        camera.close()
        logger.info("System shutdown complete")

    return 0


if __name__ == "__main__":
    sys.exit(main())