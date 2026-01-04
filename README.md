# 家用的 弱鸡的 主打一个能用就行的 入侵检测报警系统
**项目使用speckit+Qoder开发 没有一滴汗水 代码也许没有很优美 主打能用就行**\
\
基于计算机视觉的智能入侵检测系统，支持人体检测和陌生人脸识别，提供实时告警、视频录制和邮件通知功能。
web相关目前还没有做 背后有精力就做前后端吧 只是让ai留了可扩展的地方
## 系统特性

- **双模式检测**：支持人体检测和人脸识别两种检测模式
- **实时告警**：检测到入侵事件时立即触发告警
- **视频录制**：自动录制告警事件前后的视频片段
- **邮件通知**：通过 SMTP 发送告警邮件
- **人脸管理**：支持注册、查询和删除已知人脸
- **灵活配置**：通过 YAML 文件或环境变量进行配置

## 技术栈

- **Python**: 3.11+
- **计算机视觉**: OpenCV, face_recognition
- **Web 框架**: FastAPI, Uvicorn
- **数据验证**: Pydantic
- **包管理**: uv

## 系统要求

- Python 3.11 或更高版本
- 摄像头设备
- Linux/macOS/Windows 操作系统

## 安装部署

### 1. 克隆项目

```bash
git clone <repository-url>
cd face_detect
```

### 2. 安装依赖

使用 uv 包管理器（推荐）：

```bash
# 安装 uv（如未安装）
curl -LsSf https://astral.sh/uv/install.sh | sh

# 同步项目依赖
uv sync
```

或使用传统 pip：

```bash
pip install -e .
```

### 3. 配置系统

复制示例配置文件并根据需求修改：

```bash
cp config/config.example.yaml config/config.yaml
```

主要配置项说明：

```yaml
detection:
  mode: body              # 检测模式: body (人体) / face (人脸)
  rate: 5                 # 检测频率 (Hz)

camera:
  index: 0                # 摄像头索引

email:
  enabled: true           # 是否启用邮件告警
  smtp_host: smtp.example.com
  smtp_port: 587
  username: your-email@example.com
  password: your-app-password
  from_addr: your-email@example.com
  to_addrs:
    - recipient@example.com

recording:
  enabled: true           # 是否启用录像
  stop_delay: 30          # 检测结束后继续录像时长（秒）
  max_duration: 300       # 单段录像最大时长（秒）
  fps: 20                 # 录像帧率

face_recognition:
  tolerance: 0.6          # 人脸识别阈值 (0.0-1.0，越小越严格)
  model: hog              # 人脸检测模型: hog / cnn
```

## 使用指南

### 启动检测系统

**人体检测模式**：

```bash
uv run python -m src.main --mode body
```

**人脸识别模式**：

```bash
uv run python -m src.main --mode face
```

**指定摄像头和检测频率**：

```bash
uv run python -m src.main --mode body --camera 0 --rate 10
```

### 人脸管理

**注册新人脸**：

```bash
uv run python -m src.cli register --name "张三" --image /path/to/photo.jpg --notes "员工"
```

**查看已注册人脸**：

```bash
uv run python -m src.cli list
```

**删除已注册人脸**：

```bash
uv run python -m src.cli delete --id <person-id>
```

## 项目结构

```
face_detect/
├── config/                 # 配置文件
│   └── config.example.yaml
├── src/
│   ├── api/               # API 接口
│   ├── config/            # 配置管理
│   ├── detectors/         # 检测器模块
│   │   ├── base.py
│   │   ├── body_detector.py
│   │   ├── camera.py
│   │   └── face_detector.py
│   ├── models/            # 数据模型
│   ├── services/          # 业务服务
│   │   ├── alert_service.py
│   │   ├── email_service.py
│   │   ├── face_registry.py
│   │   └── video_service.py
│   ├── cli.py            # 命令行工具
│   └── main.py           # 主程序入口
├── tests/                # 测试文件
├── data/                 # 数据目录（运行时自动创建）
│   ├── recordings/       # 录像文件
│   ├── known_faces/      # 已知人脸数据
│   ├── logs/             # 日志文件
│   └── screenshots/      # 截图文件
└── pyproject.toml        # 项目配置
```

## 环境变量配置

系统支持通过环境变量覆盖配置文件，所有环境变量以 `FACE_DETECT_` 为前缀：

```bash
export FACE_DETECT_detection__mode=face
export FACE_DETECT_detection__rate=10
export FACE_DETECT_camera__index=0
export FACE_DETECT_email__enabled=true
```

嵌套字段使用双下划线 `__` 分隔。

## 开发指南

### 运行测试

```bash
uv run pytest
```

### 代码格式化

```bash
uv run black src/ tests/
uv run isort src/ tests/
```

## 常见问题

### 1. 提示缺少 face_recognition_models

确保已安装 setuptools：

```bash
uv pip install setuptools
```

### 2. 摄像头无法打开

- 检查摄像头索引是否正确（通常为 0）
- 确认摄像头未被其他程序占用
- Linux 系统检查用户权限

### 3. 人脸识别准确率低

- 调整 `face_recognition.tolerance` 参数（降低值提高严格度）
- 使用 `cnn` 模型替代 `hog`（需要 GPU 支持）
- 确保人脸图片清晰且光照充足

## 许可证

本项目采用 MIT 许可证。

## 贡献指南

欢迎提交 Issue 和 Pull Request。

## 联系方式

如有问题或建议，请通过 Issue 反馈。
