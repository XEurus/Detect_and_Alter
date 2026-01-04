# 快速开始：入侵检测报警系统

**功能分支**: `001-intrusion-detection`  
**日期**: 2026-01-04

## 前置条件

- Python 3.11+
- 可用的摄像头设备
- SMTP 邮件服务（用于发送通知）
- Linux 系统（推荐 Ubuntu 20.04+）

### 系统依赖

```bash
# Ubuntu/Debian
sudo apt-get update
sudo apt-get install -y cmake build-essential libopenblas-dev liblapack-dev libx11-dev

# dlib 编译依赖 (face_recognition 需要)
sudo apt-get install -y libdlib-dev
```

## 安装步骤

### 1. 克隆并切换分支

```bash
git clone <repository-url>
cd face_detect
git checkout 001-intrusion-detection
```

### 2. 创建虚拟环境

```bash
# 使用 uv (推荐)
uv venv
source .venv/bin/activate

# 或使用 venv
python -m venv .venv
source .venv/bin/activate
```

### 3. 安装依赖

```bash
# 使用 uv
uv pip install -e ".[dev]"

# 或使用 pip
pip install -e ".[dev]"
```

### 4. 创建配置文件

```bash
cp config/config.example.yaml config/config.yaml
```

编辑 `config/config.yaml`：

```yaml
detection:
  mode: body  # body 或 face
  rate: 5     # 每秒检测次数

camera:
  index: 0    # 摄像头索引

email:
  enabled: true
  smtp_host: smtp.example.com
  smtp_port: 587
  username: your-email@example.com
  password: your-app-password
  from_addr: your-email@example.com
  to_addrs:
    - recipient@example.com
  use_tls: true

recording:
  enabled: true
  stop_delay: 30      # 未检测到入侵后停止延迟(秒)
  max_duration: 300   # 最大录制时长(秒)

paths:
  recordings: data/recordings
  known_faces: data/known_faces
  logs: data/logs

logging:
  level: INFO
  max_size_mb: 10
  backup_count: 5
```

### 5. 初始化目录

```bash
mkdir -p data/recordings data/known_faces data/logs
```

## 运行系统

### 命令行模式

```bash
# 启动人体检测模式
python -m src.main --mode body

# 启动陌生人脸检测模式
python -m src.main --mode face

# 指定配置文件
python -m src.main --config /path/to/config.yaml
```

### API 服务模式 (未来扩展)

```bash
uvicorn src.api:app --host 0.0.0.0 --port 8000
```

## 人脸注册

在使用陌生人脸检测模式前，需要先注册已知人脸：

```bash
# 注册单个人脸
python -m src.cli register-face --name "张三" --image /path/to/photo.jpg

# 批量注册
python -m src.cli register-face --name "李四" --image-dir /path/to/photos/

# 列出已注册人脸
python -m src.cli list-faces

# 删除人脸
python -m src.cli delete-face --id <person_id>
```

## 测试

```bash
# 运行所有测试
pytest

# 运行单元测试
pytest tests/unit/

# 运行集成测试
pytest tests/integration/

# 带覆盖率
pytest --cov=src --cov-report=html
```

## 常见问题

### 1. 摄像头无法打开

```bash
# 检查摄像头
ls /dev/video*

# 尝试不同索引
python -m src.main --camera-index 1
```

### 2. dlib/face_recognition 安装失败

```bash
# 确保安装了编译依赖
sudo apt-get install cmake build-essential

# 或使用预编译 wheel
pip install dlib --prefer-binary
```

### 3. 邮件发送失败

- 检查 SMTP 配置
- 确认使用应用专用密码（Gmail 等）
- 检查防火墙/网络

### 4. 检测不准确

- 确保光照充足
- 调整摄像头角度
- 尝试降低检测频率以提高准确性

## 配置参数说明

| 参数 | 说明 | 默认值 | 有效范围 |
|------|------|--------|----------|
| detection.mode | 检测模式 | body | body, face |
| detection.rate | 检测频率(次/秒) | 5 | 1-30 |
| camera.index | 摄像头索引 | 0 | 0+ |
| email.enabled | 启用邮件通知 | true | true, false |
| recording.enabled | 启用视频录制 | true | true, false |
| recording.stop_delay | 停止延迟(秒) | 30 | 5-300 |
| recording.max_duration | 最大时长(秒) | 300 | 30-3600 |
| logging.level | 日志级别 | INFO | DEBUG, INFO, WARNING, ERROR |

## 下一步

- 查看 [API 文档](./contracts/openapi.yaml) 了解 REST API
- 查看 [数据模型](./data-model.md) 了解数据结构
- 查看 [研究报告](./research.md) 了解技术选型
