import logging
import smtplib
import threading
from datetime import datetime
from email.mime.base import MIMEBase
from email.mime.image import MIMEImage
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email import encoders
from pathlib import Path
from typing import Optional

from src.config.settings import get_config
from src.models.entities import Alert, Notification
from src.models.enums import NotificationStatus

logger = logging.getLogger(__name__)


class EmailService:
    MAX_RETRIES = 3
    RETRY_DELAY = 5

    def __init__(self) -> None:
        self._config = get_config()
        self._notifications: dict[str, Notification] = {}

    def send_alert_email(
        self,
        alert: Alert,
        async_send: bool = True,
    ) -> Notification:
        notification = Notification(alert_id=alert.alert_id)
        self._notifications[notification.notification_id] = notification

        if not self._config.email.enabled:
            logger.info("Email notifications disabled")
            notification.mark_failed("Email notifications disabled")
            return notification

        if async_send:
            thread = threading.Thread(
                target=self._send_with_retry,
                args=(notification, alert),
            )
            thread.daemon = True
            thread.start()
        else:
            self._send_with_retry(notification, alert)

        return notification

    def _send_with_retry(self, notification: Notification, alert: Alert) -> None:
        for attempt in range(self.MAX_RETRIES):
            try:
                self._send_email(alert)
                notification.mark_sent()
                logger.info(f"Alert email sent for alert {alert.alert_id}")
                return
            except Exception as e:
                notification.retry_count = attempt + 1
                logger.warning(
                    f"Email send attempt {attempt + 1} failed: {e}"
                )
                if attempt < self.MAX_RETRIES - 1:
                    import time
                    time.sleep(self.RETRY_DELAY)

        notification.mark_failed(f"Failed after {self.MAX_RETRIES} attempts")
        logger.error(f"Failed to send alert email after {self.MAX_RETRIES} attempts")

    def _send_email(self, alert: Alert) -> None:
        email_config = self._config.email

        msg = MIMEMultipart()
        msg["From"] = email_config.from_addr
        msg["To"] = ", ".join(email_config.to_addrs)
        msg["Subject"] = self._get_subject(alert)

        body = self._get_body(alert)
        msg.attach(MIMEText(body, "plain", "utf-8"))

        if alert.screenshot_path and Path(alert.screenshot_path).exists():
            self._attach_screenshot(msg, alert.screenshot_path)

        if email_config.use_tls:
            server = smtplib.SMTP(email_config.smtp_host, email_config.smtp_port)
            server.starttls()
        else:
            server = smtplib.SMTP(email_config.smtp_host, email_config.smtp_port)

        try:
            server.login(email_config.username, email_config.password)
            server.send_message(msg)
        finally:
            server.quit()

    def _get_subject(self, alert: Alert) -> str:
        alert_type_str = {
            "body_intrusion": "人体入侵",
            "stranger_detected": "陌生人检测",
        }.get(alert.alert_type.value, "入侵")

        return f"[入侵警报] {alert_type_str} - {alert.triggered_at.strftime('%Y-%m-%d %H:%M:%S')}"

    def _get_body(self, alert: Alert) -> str:
        alert_type_str = {
            "body_intrusion": "检测到人体入侵",
            "stranger_detected": "检测到陌生人",
        }.get(alert.alert_type.value, "检测到入侵")

        return f"""
入侵检测报警系统通知

警报类型: {alert_type_str}
触发时间: {alert.triggered_at.strftime('%Y-%m-%d %H:%M:%S')}
警报ID: {alert.alert_id}
检测事件ID: {alert.detection_event_id}

请及时查看监控区域情况。

---
此邮件由入侵检测报警系统自动发送
"""

    def _attach_screenshot(self, msg: MIMEMultipart, screenshot_path: str) -> None:
        try:
            with open(screenshot_path, "rb") as f:
                img_data = f.read()

            img = MIMEImage(img_data)
            img.add_header(
                "Content-Disposition",
                "attachment",
                filename=Path(screenshot_path).name,
            )
            msg.attach(img)
        except Exception as e:
            logger.error(f"Failed to attach screenshot: {e}")

    def get_notification(self, notification_id: str) -> Optional[Notification]:
        return self._notifications.get(notification_id)

    def get_notifications_for_alert(self, alert_id: str) -> list[Notification]:
        return [
            n for n in self._notifications.values()
            if n.alert_id == alert_id
        ]
