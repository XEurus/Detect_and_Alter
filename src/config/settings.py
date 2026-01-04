from pathlib import Path
from typing import Optional

import yaml
from pydantic import BaseModel, Field, field_validator
from pydantic_settings import BaseSettings

from src.models.enums import DetectionMode, LogLevel


class EmailConfig(BaseModel):
    """
    邮件告警相关配置。

    主要用于控制是否发送邮件告警、SMTP 服务器参数、收发邮箱等。
    """
    # 是否启用邮件告警功能
    enabled: bool = True
    # SMTP 服务器地址，例如：smtp.qq.com / smtp.gmail.com
    smtp_host: str = "smtp.126.com"
    # SMTP 服务器端口，通常 587（TLS）或 465（SSL）
    smtp_port: int = Field(default=587, ge=1, le=65535)
    # SMTP 登录用户名（通常是邮箱地址）
    username: str = ""
    # SMTP 登录密码或授权码
    password: str = ""
    # 发件人邮箱地址
    from_addr: str = ""
    # 收件人邮箱列表，可以配置多个接收告警的邮箱
    to_addrs: list[str] = Field(default_factory=list)
    # 是否使用 TLS 加密
    use_tls: bool = True

    @field_validator("to_addrs")
    @classmethod
    def validate_to_addrs(cls, v: list[str]) -> list[str]:
        """
        校验收件人地址列表。

        当前仅做占位，预留后续对邮箱地址格式等进行校验的扩展。
        """
        if not v:
            # 未配置收件人时，直接返回原值（空列表）
            return v
        # 未来可在此添加邮箱格式校验逻辑
        return v


class RecordingConfig(BaseModel):
    """
    录像相关配置。

    控制入侵事件触发后的录像行为，例如最长录像时长、停止延时等。
    """
    # 是否启用录像功能
    enabled: bool = True
    # 检测结束后继续录像的延迟时间（秒），用于保留缓冲画面
    stop_delay: int = Field(default=30, ge=5, le=300)
    # 单段录像的最大时长（秒），超过后可切分或停止
    max_duration: int = Field(default=300, ge=30, le=3600)
    # 录像帧率（FPS），控制视频录制的流畅度，常用值为 15-30
    fps: int = Field(default=24, ge=5, le=60)


class PathsConfig(BaseModel):
    """
    路径相关配置。

    定义录像、已知人脸、日志、截图等资源的存储目录。
    """
    # 录像文件保存目录
    recordings: str = "data/recordings"
    # 已知人脸图像/特征保存目录
    known_faces: str = "data/known_faces"
    # 日志文件保存目录
    logs: str = "data/logs"
    # 截图（告警截图等）保存目录
    screenshots: str = "data/screenshots"


class LoggingConfig(BaseModel):
    """
    日志系统配置。

    包含日志级别、单个日志文件的最大体积以及备份数量等。
    """
    # 日志级别，例如 DEBUG / INFO / WARNING / ERROR
    level: LogLevel = LogLevel.INFO
    # 单个日志文件最大大小（MB），超过后进行轮转
    max_size_mb: int = Field(default=20, ge=1, le=100)
    # 日志轮转备份文件数
    backup_count: int = Field(default=5, ge=1, le=20)


class DetectionConfig(BaseModel):
    """
    检测相关配置。

    用于控制检测模式（人体/人脸等）以及检测频率。
    """
    # 检测模式：人体检测 / 人脸检测 等，对应 DetectionMode 枚举
    mode: DetectionMode = DetectionMode.BODY
    # 检测帧率（每秒检测次数），数值越大检测越频繁，但计算开销越大
    rate: int = Field(default=2, ge=1, le=30)


class CameraConfig(BaseModel):
    """
    摄像头相关配置。

    目前仅包含摄像头索引，后续可扩展分辨率、帧率等参数。
    """
    # 摄像头索引，0 通常为默认摄像头
    index: int = Field(default=0, ge=0)


class FaceRecognitionConfig(BaseModel):
    """
    人脸识别相关配置。

    包含人脸比对容差和底层模型选择等参数。
    """
    # 人脸识别阈值（容差），值越小越严格，越不容易误报
    tolerance: float = Field(default=0.6, ge=0.0, le=1.0)
    # 使用的人脸检测模型（如 "hog" 或 "cnn"）
    model: str = "hog"


class SystemConfig(BaseSettings):
    """
    系统整体配置入口。

    该类聚合了所有子配置模块，并支持从环境变量读取配置：
    - 环境变量前缀：FACE_DETECT_
    - 使用双下划线 `__` 表示嵌套字段，例如：
      FACE_DETECT_logging__level=DEBUG
    """
    # 检测相关配置
    detection: DetectionConfig = Field(default_factory=DetectionConfig)
    # 摄像头相关配置
    camera: CameraConfig = Field(default_factory=CameraConfig)
    # 邮件告警配置
    email: EmailConfig = Field(default_factory=EmailConfig)
    # 录像配置
    recording: RecordingConfig = Field(default_factory=RecordingConfig)
    # 路径配置
    paths: PathsConfig = Field(default_factory=PathsConfig)
    # 日志配置
    logging: LoggingConfig = Field(default_factory=LoggingConfig)
    # 人脸识别配置
    face_recognition: FaceRecognitionConfig = Field(default_factory=FaceRecognitionConfig)

    class Config:
        # 环境变量前缀，所有相关配置均以此开头
        env_prefix = "FACE_DETECT_"
        # 嵌套字段之间的分隔符，用于映射到环境变量
        env_nested_delimiter = "__"


def load_config(config_path: Optional[str] = None) -> SystemConfig:
    """
    从指定 YAML 配置文件加载系统配置。

    加载顺序与优先级：
    1. 从 config_path 指定的 YAML 文件读取配置（如不指定则使用默认路径）
    2. 若文件不存在，则使用默认配置 + 环境变量覆盖
    3. 若存在，则以 YAML 内容为基础，再由 BaseSettings 机制叠加环境变量（如有）

    :param config_path: 配置文件路径，为 None 时使用默认 'config/config.yaml'
    :return: 填充好所有子配置的 SystemConfig 对象
    """
    if config_path is None:
        # 默认配置文件路径
        config_path = "config/config.yaml"

    path = Path(config_path)
    if not path.exists():
        # 配置文件不存在时，直接使用默认值（同时允许环境变量覆盖）
        return SystemConfig()

    # 读取 YAML 配置文件内容
    with open(path, "r", encoding="utf-8") as f:
        # 如果文件为空，safe_load 会返回 None，因此使用空字典兜底
        data = yaml.safe_load(f) or {}

    # 使用字典解包方式初始化 SystemConfig（BaseSettings 会额外处理环境变量）
    return SystemConfig(**data)


# 全局单例配置对象，用于避免重复读取和解析配置文件
_config: Optional[SystemConfig] = None


def get_config() -> SystemConfig:
    """
    获取当前系统配置（单例）。

    若尚未加载配置，将自动调用 load_config() 进行初始化。
    :return: SystemConfig 单例对象
    """
    global _config
    if _config is None:
        _config = load_config()
    return _config


def set_config(config: SystemConfig) -> None:
    """
    手动设置全局配置对象。

    常用于测试场景中注入自定义配置。
    """
    global _config
    _config = config


def reload_config(config_path: Optional[str] = None) -> SystemConfig:
    """
    重新从配置文件加载配置，并更新全局单例。

    :param config_path: 可选的配置文件路径，默认为 None（使用默认路径）
    :return: 更新后的 SystemConfig 对象
    """
    global _config
    _config = load_config(config_path)
    return _config