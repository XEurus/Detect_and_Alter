# 任务清单：入侵检测报警系统

**输入**: 设计文档来自 `/specs/001-intrusion-detection/`  
**前置条件**: plan.md, spec.md, research.md, data-model.md, contracts/

**测试**: 未明确要求，不包含测试任务。

**组织方式**: 任务按用户故事分组，支持独立实现和测试每个故事。

## 格式: `[ID] [P?] [Story] 描述`

- **[P]**: 可并行执行（不同文件，无依赖）
- **[Story]**: 任务所属的用户故事（如 US1, US2, US3）
- 描述中包含确切的文件路径

---

## Phase 1: Setup (项目初始化)

**目的**: 创建项目基础结构和配置

- [x] T001 创建项目目录结构 src/, tests/, config/, data/
- [x] T002 更新 pyproject.toml 添加依赖: opencv-python, face_recognition, pydantic-settings, pyyaml
- [x] T003 [P] 创建 src/__init__.py, src/config/__init__.py, src/detectors/__init__.py, src/services/__init__.py, src/models/__init__.py, src/api/__init__.py
- [x] T004 [P] 创建 config/config.example.yaml 示例配置文件
- [x] T005 [P] 创建 data/known_faces/, data/recordings/, data/logs/ 目录结构
- [x] T006 [P] 创建 tests/conftest.py pytest 配置文件

---

## Phase 2: Foundational (基础设施 - 阻塞性前置)

**目的**: 所有用户故事依赖的核心基础设施

**⚠️ 关键**: 此阶段完成前，不能开始任何用户故事

### 2.1 配置系统 (支撑所有故事)

- [x] T007 实现枚举定义 (DetectionMode, DetectionResult, AlertType, AlertStatus, RecordingStatus, NotificationStatus, LogLevel) 在 src/models/enums.py
- [x] T008 实现 SystemConfig 配置模型 (Pydantic Settings) 在 src/config/settings.py
- [x] T009 实现配置加载和验证逻辑 (YAML + 环境变量) 在 src/config/settings.py
- [x] T010 [P] 创建默认配置常量和验证规则在 src/config/settings.py

### 2.2 核心实体

- [x] T011 [P] 实现 DetectionEvent 实体模型在 src/models/entities.py
- [x] T012 [P] 实现 Alert 实体模型在 src/models/entities.py
- [x] T013 实现实体工厂方法和序列化在 src/models/entities.py

### 2.3 检测器基础

- [x] T014 实现 BaseDetector 抽象基类在 src/detectors/base.py
- [x] T015 实现摄像头捕获封装在 src/detectors/camera.py

### 2.4 日志系统

- [x] T016 实现日志配置和初始化在 src/config/logging.py
- [x] T017 配置日志轮转和格式化在 src/config/logging.py

**检查点**: 基础设施就绪 - 可以开始用户故事实现

---

## Phase 3: User Story 1 - 人体检测报警 (Priority: P1) 🎯 MVP

**目标**: 检测到任何人体进入监控区域时触发警报

**独立测试**: 让任何人进入摄像头监控区域，系统应在1秒内检测到并触发警报

### 实现

- [x] T018 [US1] 实现 BodyDetector (HOG+SVM 人体检测) 在 src/detectors/body_detector.py
- [x] T019 [US1] 实现人体检测的置信度计算和边界框提取在 src/detectors/body_detector.py
- [x] T020 [US1] 实现 AlertService 警报服务在 src/services/alert_service.py
- [x] T021 [US1] 实现警报创建、状态管理和截图保存在 src/services/alert_service.py
- [x] T022 [US1] 实现检测主循环 (人体检测模式) 在 src/main.py
- [x] T023 [US1] 实现检测频率控制 (默认5次/秒) 在 src/main.py
- [x] T024 [US1] 实现命令行参数解析 (--mode, --config) 在 src/main.py

**检查点**: 用户故事1已完成，可以独立测试人体检测功能

---

## Phase 4: User Story 2 - 陌生人脸检测报警 (Priority: P1)

**目标**: 识别陌生人脸（非注册人员）并发出警报，已注册人员不触发警报

**独立测试**: 让已注册人脸和未注册人脸分别进入监控区域，系统应只对未注册人脸发出警报

### 实现

- [x] T025 [P] [US2] 实现 KnownFace 实体模型在 src/models/entities.py
- [x] T026 [US2] 实现 FaceRegistry 人脸注册服务在 src/services/face_registry.py
- [x] T027 [US2] 实现人脸注册 (图片 → 编码 → 存储) 在 src/services/face_registry.py
- [x] T028 [US2] 实现已知人脸加载和匹配在 src/services/face_registry.py
- [x] T029 [US2] 实现 FaceDetector (face_recognition 库) 在 src/detectors/face_detector.py
- [x] T030 [US2] 实现人脸检测、编码和比对逻辑在 src/detectors/face_detector.py
- [x] T031 [US2] 实现陌生人/已知人判断逻辑在 src/detectors/face_detector.py
- [x] T032 [US2] 集成 FaceDetector 到检测主循环在 src/main.py
- [x] T033 [US2] 实现人脸注册 CLI 命令在 src/cli.py

**检查点**: 用户故事2已完成，可以独立测试陌生人脸检测功能

---

## Phase 5: User Story 3 - 入侵视频录制 (Priority: P2)

**目标**: 检测到入侵后自动录制视频，直到超过配置时间阈值未检测到入侵

**独立测试**: 触发入侵检测后检查是否有视频文件生成，验证视频内容完整

### 实现

- [x] T034 [P] [US3] 实现 Recording 实体模型在 src/models/entities.py
- [x] T035 [US3] 实现 VideoService 视频录制服务在 src/services/video_service.py
- [x] T036 [US3] 实现视频录制开始/停止控制在 src/services/video_service.py
- [x] T037 [US3] 实现录制延迟停止逻辑 (stop_delay 配置) 在 src/services/video_service.py
- [x] T038 [US3] 实现最大录制时长限制在 src/services/video_service.py
- [x] T039 [US3] 实现视频文件命名和存储路径管理在 src/services/video_service.py
- [x] T040 [US3] 集成 VideoService 到 AlertService 在 src/services/alert_service.py

**检查点**: 用户故事3已完成，可以独立测试视频录制功能

---

## Phase 6: User Story 4 - 邮件通知 (Priority: P2)

**目标**: 检测到入侵时发送邮件通知，包含检测时间、类型和截图

**独立测试**: 触发警报后检查配置的邮箱是否收到通知邮件

### 实现

- [x] T041 [P] [US4] 实现 Notification 实体模型在 src/models/entities.py
- [x] T042 [US4] 实现 EmailService 邮件服务在 src/services/email_service.py
- [x] T043 [US4] 实现 SMTP 连接和认证在 src/services/email_service.py
- [x] T044 [US4] 实现邮件构建 (含截图附件) 在 src/services/email_service.py
- [x] T045 [US4] 实现邮件发送重试机制在 src/services/email_service.py
- [x] T046 [US4] 实现发送状态记录和错误处理在 src/services/email_service.py
- [x] T047 [US4] 集成 EmailService 到 AlertService 在 src/services/alert_service.py

**检查点**: 用户故事4已完成，可以独立测试邮件通知功能

---

## Phase 7: Polish & 跨切面关注点

**目的**: 影响多个用户故事的改进

- [x] T048 [P] 实现磁盘空间检查和警告在 src/services/video_service.py
- [x] T049 [P] 实现多人同时检测处理在 src/detectors/body_detector.py 和 src/detectors/face_detector.py
- [x] T050 [P] 实现低光照/模糊帧处理和日志记录在 src/detectors/base.py
- [x] T051 [P] 实现配置热重载支持在 src/config/settings.py
- [x] T052 实现优雅退出和资源清理在 src/main.py
- [x] T053 实现系统状态统计和健康检查在 src/main.py
- [x] T054 [P] 预留 API 路由框架在 src/api/routes.py
- [x] T055 验证 quickstart.md 流程

---

## 依赖与执行顺序

### 阶段依赖

- **Setup (Phase 1)**: 无依赖 - 可立即开始
- **Foundational (Phase 2)**: 依赖 Setup 完成 - **阻塞所有用户故事**
- **User Stories (Phase 3+)**: 全部依赖 Foundational 完成
  - 用户故事可以并行进行（如果有多人）
  - 或按优先级顺序进行 (P1 → P2)
- **Polish (Phase 7)**: 依赖所有期望的用户故事完成

### 用户故事依赖

| 用户故事 | 优先级 | 依赖 | 可并行 |
|----------|--------|------|--------|
| US1 人体检测 | P1 | Foundational | ✓ |
| US2 人脸检测 | P1 | Foundational | ✓ |
| US3 视频录制 | P2 | US1 或 US2 (AlertService) | 部分 |
| US4 邮件通知 | P2 | US1 或 US2 (AlertService) | 部分 |

### 每个用户故事内部

- 模型优先于服务
- 服务优先于集成
- 核心实现优先于边缘情况

### 并行机会

- Phase 1: T003, T004, T005, T006 可并行
- Phase 2: T010, T011, T012 可并行
- Phase 3-6: 不同用户故事可由不同开发者并行
- Phase 7: T048, T049, T050, T051, T054 可并行

---

## 并行示例: User Story 1

```bash
# Phase 2 基础设施并行任务:
Task: "实现 DetectionEvent 实体模型在 src/models/entities.py"
Task: "实现 Alert 实体模型在 src/models/entities.py"

# US1 内部顺序执行:
T018 → T019 → T020 → T021 → T022 → T023 → T024
```

---

## 实现策略

### MVP 优先 (仅 User Story 1)

1. 完成 Phase 1: Setup
2. 完成 Phase 2: Foundational (关键 - 阻塞所有故事)
3. 完成 Phase 3: User Story 1 (人体检测)
4. **停止并验证**: 独立测试人体检测功能
5. 可部署/演示 MVP

### 增量交付

1. Setup + Foundational → 基础就绪
2. 添加 US1 (人体检测) → 独立测试 → 部署/演示 (MVP!)
3. 添加 US2 (人脸检测) → 独立测试 → 部署/演示
4. 添加 US3 (视频录制) → 独立测试 → 部署/演示
5. 添加 US4 (邮件通知) → 独立测试 → 部署/演示
6. 每个故事增加价值且不破坏之前的功能

### 并行团队策略

多人开发时:

1. 团队共同完成 Setup + Foundational
2. Foundational 完成后:
   - 开发者 A: User Story 1 (人体检测)
   - 开发者 B: User Story 2 (人脸检测)
3. US1/US2 完成后:
   - 开发者 A: User Story 3 (视频录制)
   - 开发者 B: User Story 4 (邮件通知)

---

## 备注

- [P] 任务 = 不同文件，无依赖
- [Story] 标签将任务映射到特定用户故事
- 每个用户故事应可独立完成和测试
- 每个任务或逻辑组完成后提交
- 在任何检查点停止以独立验证故事
- 避免: 模糊任务、同文件冲突、破坏独立性的跨故事依赖