# 数据模型：入侵检测报警系统

**功能分支**: `001-intrusion-detection`  
**日期**: 2026-01-04

## 实体关系图

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│  SystemConfig   │     │   KnownFace     │     │ DetectionEvent  │
├─────────────────┤     ├─────────────────┤     ├─────────────────┤
│ detection_mode  │     │ person_id       │     │ event_id        │
│ detection_rate  │     │ person_name     │     │ timestamp       │
│ email_config    │     │ face_encoding   │     │ detection_type  │
│ recording_delay │     │ registered_at   │     │ result          │
│ paths           │     │ image_path      │     │ confidence      │
└─────────────────┘     └─────────────────┘     │ frame_path      │
                                                └────────┬────────┘
                                                         │ triggers
                                                         ▼
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   Recording     │◄────│     Alert       │────►│  Notification   │
├─────────────────┤     ├─────────────────┤     ├─────────────────┤
│ recording_id    │     │ alert_id        │     │ notification_id │
│ start_time      │     │ triggered_at    │     │ alert_id        │
│ end_time        │     │ alert_type      │     │ sent_at         │
│ file_path       │     │ detection_event │     │ channel         │
│ alert_id        │     │ screenshot_path │     │ status          │
│ file_size       │     │ status          │     │ error_message   │
│ duration        │     │ recording_id    │     └─────────────────┘
└─────────────────┘     └─────────────────┘
```

## 实体定义

### 1. SystemConfig (系统配置)

系统运行参数配置，从 YAML 文件加载。

| 字段 | 类型 | 必填 | 默认值 | 描述 |
|------|------|------|--------|------|
| detection_mode | enum | 是 | body | 检测模式: body/face |
| detection_rate | int | 是 | 5 | 每秒检测次数 (1-30) |
| camera_index | int | 是 | 0 | 摄像头索引 |
| email.enabled | bool | 是 | true | 是否启用邮件通知 |
| email.smtp_host | str | 是 | - | SMTP服务器地址 |
| email.smtp_port | int | 是 | 587 | SMTP端口 |
| email.username | str | 是 | - | SMTP用户名 |
| email.password | str | 是 | - | SMTP密码 |
| email.from_addr | str | 是 | - | 发件人地址 |
| email.to_addrs | list[str] | 是 | - | 收件人列表 |
| email.use_tls | bool | 是 | true | 是否使用TLS |
| recording.enabled | bool | 是 | true | 是否启用录制 |
| recording.stop_delay | int | 是 | 30 | 停止延迟(秒) |
| recording.max_duration | int | 是 | 300 | 最大录制时长(秒) |
| paths.recordings | str | 是 | data/recordings | 录制保存路径 |
| paths.known_faces | str | 是 | data/known_faces | 已知人脸路径 |
| paths.logs | str | 是 | data/logs | 日志路径 |
| logging.level | enum | 是 | INFO | 日志级别 |
| logging.max_size_mb | int | 是 | 10 | 日志文件最大大小 |
| logging.backup_count | int | 是 | 5 | 保留日志文件数 |

**验证规则**:
- detection_rate: 1 ≤ value ≤ 30
- recording.stop_delay: 5 ≤ value ≤ 300
- recording.max_duration: 30 ≤ value ≤ 3600
- email.smtp_port: 1 ≤ value ≤ 65535
- email.to_addrs: 至少一个有效邮箱

---

### 2. KnownFace (已知人脸)

注册的已知人员人脸信息。

| 字段 | 类型 | 必填 | 描述 |
|------|------|------|------|
| person_id | str | 是 | 唯一标识 (UUID) |
| person_name | str | 是 | 人员姓名 |
| face_encoding | bytes | 是 | 128维人脸特征向量 |
| registered_at | datetime | 是 | 注册时间 |
| image_path | str | 是 | 原始图片路径 |
| notes | str | 否 | 备注信息 |

**验证规则**:
- person_name: 1-100字符
- face_encoding: 必须为有效的128维向量

**存储格式**: 每个人脸存储为目录结构:
```
data/known_faces/
├── {person_id}/
│   ├── metadata.json    # person_id, person_name, registered_at, notes
│   ├── encoding.npy     # face_encoding numpy数组
│   └── original.jpg     # 原始图片
```

---

### 3. DetectionEvent (检测事件)

每次检测操作的结果记录。

| 字段 | 类型 | 必填 | 描述 |
|------|------|------|------|
| event_id | str | 是 | 唯一标识 (UUID) |
| timestamp | datetime | 是 | 检测时间 |
| detection_type | enum | 是 | 检测类型: body/face |
| result | enum | 是 | 检测结果: none/body_detected/known_face/unknown_face |
| confidence | float | 否 | 置信度 (0.0-1.0) |
| frame_path | str | 否 | 检测帧图片路径 |
| matched_person_id | str | 否 | 匹配到的已知人员ID |
| bounding_boxes | list | 否 | 检测框坐标列表 |

**状态转换**:
- none → body_detected (人体检测模式)
- none → known_face | unknown_face (人脸检测模式)

---

### 4. Alert (警报)

触发的警报记录。

| 字段 | 类型 | 必填 | 描述 |
|------|------|------|------|
| alert_id | str | 是 | 唯一标识 (UUID) |
| triggered_at | datetime | 是 | 触发时间 |
| alert_type | enum | 是 | 警报类型: body_intrusion/stranger_detected |
| detection_event_id | str | 是 | 关联的检测事件ID |
| screenshot_path | str | 是 | 截图路径 |
| status | enum | 是 | 状态: active/acknowledged/resolved |
| recording_id | str | 否 | 关联的录制ID |

**状态转换**:
```
active → acknowledged → resolved
  │
  └──────────────────→ resolved (自动超时)
```

---

### 5. Recording (录制视频)

入侵事件的视频录制。

| 字段 | 类型 | 必填 | 描述 |
|------|------|------|------|
| recording_id | str | 是 | 唯一标识 (UUID) |
| alert_id | str | 是 | 关联的警报ID |
| start_time | datetime | 是 | 开始时间 |
| end_time | datetime | 否 | 结束时间 |
| file_path | str | 是 | 视频文件路径 |
| file_size | int | 否 | 文件大小(字节) |
| duration | int | 否 | 时长(秒) |
| status | enum | 是 | 状态: recording/completed/failed |

**文件命名规则**:
```
data/recordings/{YYYY-MM-DD}/{alert_id}_{timestamp}.avi
```

---

### 6. Notification (通知)

发送的通知记录。

| 字段 | 类型 | 必填 | 描述 |
|------|------|------|------|
| notification_id | str | 是 | 唯一标识 (UUID) |
| alert_id | str | 是 | 关联的警报ID |
| sent_at | datetime | 否 | 发送时间 |
| channel | enum | 是 | 通知渠道: email |
| status | enum | 是 | 状态: pending/sent/failed |
| error_message | str | 否 | 失败原因 |
| retry_count | int | 是 | 重试次数 |

**状态转换**:
```
pending → sent
    │
    └──→ failed (重试后仍失败)
```

---

## 枚举定义

### DetectionMode
- `body`: 人体检测模式
- `face`: 陌生人脸检测模式

### DetectionResult
- `none`: 未检测到
- `body_detected`: 检测到人体
- `known_face`: 检测到已知人脸
- `unknown_face`: 检测到陌生人脸

### AlertType
- `body_intrusion`: 人体入侵
- `stranger_detected`: 陌生人检测

### AlertStatus
- `active`: 活动中
- `acknowledged`: 已确认
- `resolved`: 已解决

### RecordingStatus
- `recording`: 录制中
- `completed`: 录制完成
- `failed`: 录制失败

### NotificationStatus
- `pending`: 待发送
- `sent`: 已发送
- `failed`: 发送失败

### LogLevel
- `DEBUG`
- `INFO`
- `WARNING`
- `ERROR`
