# 实施计划：入侵检测报警系统

**分支**: `001-intrusion-detection` | **日期**: 2026-01-04 | **规格**: [spec.md](./spec.md)
**输入**: 功能规格来自 `/specs/001-intrusion-detection/spec.md`

## 摘要

构建一个入侵检测系统，支持两种检测模式：人体检测（检测到任何人体即报警）和陌生人脸检测（仅对未注册人脸报警）。系统以可配置频率（默认5次/秒）执行检测，触发警报时发送邮件通知并自动录制视频。所有参数通过配置文件管理，采用模块化架构支持未来前后端集成。

## 技术上下文

**语言/版本**: Python 3.11+  
**主要依赖**: FastAPI, OpenCV, face_recognition, smtplib  
**存储**: 文件系统（视频、人脸数据、配置文件、日志）  
**测试**: pytest  
**目标平台**: Linux 服务器  
**项目类型**: 单体项目（模块化设计，支持未来扩展为前后端分离）  
**性能目标**: 5次检测/秒，CPU占用≤50%  
**约束**: 检测延迟<1秒，邮件发送<30秒，视频启动<2秒  
**规模/范围**: 单摄像头，单用户管理

## Constitution 检查

*门禁：必须在 Phase 0 研究前通过。Phase 1 设计后重新检查。*

Constitution 文件为模板状态，无具体约束。默认通过。

## 项目结构

### 文档 (本功能)

```text
specs/001-intrusion-detection/
├── plan.md              # 本文件 (/speckit.plan 命令输出)
├── research.md          # Phase 0 输出 (/speckit.plan 命令)
├── data-model.md        # Phase 1 输出 (/speckit.plan 命令)
├── quickstart.md        # Phase 1 输出 (/speckit.plan 命令)
├── contracts/           # Phase 1 输出 (/speckit.plan 命令)
└── tasks.md             # Phase 2 输出 (/speckit.tasks 命令)
```

### 源代码 (仓库根目录)

```text
src/
├── config/              # 配置管理模块
│   ├── __init__.py
│   └── settings.py      # 配置类定义
├── detectors/           # 检测器模块
│   ├── __init__.py
│   ├── base.py          # 检测器基类
│   ├── body_detector.py # 人体检测器
│   └── face_detector.py # 人脸检测器
├── services/            # 业务服务模块
│   ├── __init__.py
│   ├── alert_service.py # 警报服务
│   ├── email_service.py # 邮件服务
│   ├── video_service.py # 视频录制服务
│   └── face_registry.py # 人脸注册服务
├── models/              # 数据模型
│   ├── __init__.py
│   └── entities.py      # 实体定义
├── api/                 # API 接口（未来扩展用）
│   ├── __init__.py
│   └── routes.py
└── main.py              # 主入口

tests/
├── unit/                # 单元测试
├── integration/         # 集成测试
└── conftest.py          # pytest 配置

config/
└── config.yaml          # 用户配置文件

data/
├── known_faces/         # 已注册人脸数据
├── recordings/          # 视频录制文件
└── logs/                # 日志文件
```

**结构决策**: 采用单体项目结构，按功能模块划分。detectors/ 封装检测逻辑，services/ 处理业务流程，models/ 定义数据结构，api/ 预留扩展接口。

## 复杂度追踪

无 Constitution 违规，无需追踪。