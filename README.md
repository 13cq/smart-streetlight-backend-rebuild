# 智慧路灯节能系统后端复现项目

本项目是一个智慧路灯节能系统后端复现项目，主要用于学习和实践后端接口开发、物联网数据接入、数据库设计、缓存优化、队列削峰、Agent 智能问答等内容。

项目基于 FastAPI 实现后端服务，通过 MQTT 接收路灯设备上报数据，使用 MySQL 保存历史数据和最新状态，并结合 Redis 缓存提升高频查询性能。

---

## 1. 项目目标

本项目围绕“智慧路灯节能系统”展开，主要实现以下目标：

1. 设备管理：支持路灯设备的新增、查询、修改、删除。
2. 光照数据上报：支持 HTTP 和 MQTT 两种方式上报设备数据。
3. 最新状态维护：使用 `device_latest_status` 表保存每台设备的最新状态。
4. 历史数据保存：使用 `light_data` 表保存每一次光照上报记录。
5. 阈值配置：支持为设备配置光照阈值。
6. 自动控制判断：根据光照强度和阈值判断开灯、关灯或保持状态。
7. 控制日志记录：保存手动控制和自动判断相关记录。
8. 设备离线检测：定时检查设备心跳状态。
9. Redis 缓存：缓存设备最新状态，减少 MySQL 高频查询压力。
10. MQTT 数据队列：将 MQTT 上报数据先放入队列，再由后台消费者批量写入数据库，降低 MySQL 高频写入压力。
11. Agent 问答：结合数据库上下文和 LLM，实现面向智慧路灯系统的智能问答能力。

---

## 2. 技术栈

| 类型 | 技术 |
|---|---|
| 后端框架 | FastAPI |
| 数据库 | MySQL |
| ORM | SQLAlchemy |
| 配置管理 | Pydantic Settings |
| MQTT 客户端 | paho-mqtt |
| 缓存 | Redis |
| 定时任务 | APScheduler |
| Agent / LLM | OpenAI-compatible API |
| 接口文档 | Swagger / OpenAPI |

---

## 3. 项目结构

```text
backend/
├── app/
│   ├── core/
│   │   ├── config.py              # 项目配置
│   │   ├── database.py            # 数据库连接
│   │   └── redis_client.py        # Redis 客户端
│   │
│   ├── models/
│   │   ├── device.py              # 设备模型
│   │   ├── light_data.py          # 光照历史数据模型
│   │   ├── device_latest_status.py# 设备最新状态模型
│   │   ├── threshold_config.py    # 阈值配置模型
│   │   └── alarm_log.py           # 报警日志模型
│   │
│   ├── schemas/
│   │   ├── device.py              # 设备请求/响应 Schema
│   │   ├── light_data.py          # 光照数据 Schema
│   │   ├── device_latest_status.py# 最新状态响应 Schema
│   │   └── threshold_config.py    # 阈值配置 Schema
│   │
│   ├── routers/
│   │   ├── health.py              # 健康检查接口
│   │   ├── devices.py             # 设备管理接口
│   │   ├── light_data.py          # 光照数据接口
│   │   ├── threshold.py           # 阈值配置接口
│   │   ├── controls.py            # 控制接口
│   │   ├── alarm_logs.py          # 报警日志接口
│   │   └── agent.py               # Agent 问答接口
│   │
│   ├── services/
│   │   ├── latest_status_service.py# 最新状态 upsert 逻辑
│   │   ├── latest_status_cache.py # Redis 最新状态缓存
│   │   ├── telemetry_queue.py     # MQTT 内存队列
│   │   ├── telemetry_consumer.py  # 后台批量消费者
│   │   ├── auto_control.py        # 自动控制判断
│   │   ├── control_service.py     # 控制业务逻辑
│   │   ├── agent_context.py       # Agent 数据库上下文
│   │   ├── agent_intent.py        # Agent 意图识别
│   │   └── llm_client.py          # LLM 客户端
│   │
│   ├── mqtt/
│   │   ├── client.py              # MQTT 客户端连接与订阅
│   │   └── handlers.py            # MQTT 消息处理
│   │
│   ├── tasks/
│   │   └── offline_task.py        # 设备离线检测任务
│   │
│   └── main.py                    # FastAPI 启动入口
│
├── requirements.txt
├── .env.example
└── README.md
4. 核心架构设计
4.1 写入链路优化

原始设计中，MQTT 每收到一条设备上报数据，就立即写入 MySQL 并执行一次 commit()。

MQTT 数据
↓
handler
↓
写 MySQL
↓
commit

当设备数量增加后，这种方式会导致 MySQL 承受大量高频写入和事务提交压力。

当前复现项目已改造为：

MQTT 数据
↓
handler 解析数据
↓
put_telemetry(data)
↓
Python 内存队列
↓
后台 telemetry_consumer
↓
批量写入 MySQL
↓
统一 commit

这样可以减少数据库事务提交次数，提高高频上报场景下的系统吞吐能力。

4.2 读取链路优化

历史表 light_data 会不断增长，如果每次查询设备最新状态都从历史表中排序查询：

ORDER BY reported_at DESC LIMIT 1

数据量大后查询压力会增大。

因此项目增加了 device_latest_status 最新状态表：

light_data：
保存每一次上报，适合历史追溯、趋势分析、统计分析。

device_latest_status：
每台设备只保存一条最新状态，适合前端大屏、设备详情页、Agent 高频读取。

同时引入 Redis 缓存最新状态：

前端 / Agent 查询最新状态
↓
先查 Redis
↓
Redis 命中：直接返回
↓
Redis 未命中：查 MySQL device_latest_status
↓
写回 Redis
↓
返回结果
5. 主要功能模块
5.1 设备管理

设备管理模块用于维护智慧路灯设备信息。

主要能力：

新增设备
查询设备
修改设备
删除设备
维护设备在线状态
保存设备编号 device_code

设备编号示例：

SL-001
SL-002
SL-003
5.2 光照数据上报

系统支持两种上报方式：

HTTP 上报

通过接口上报设备光照数据，适合接口测试和联调。

MQTT 上报

真实物联网场景下，设备通过 MQTT Broker 上报数据。

MQTT payload 示例：

{
  "deviceId": "SL-001",
  "lightIntensity": 68.5,
  "lampStatus": "ON",
  "voltage": 220.0,
  "timestamp": "2026-07-11T07:56:39.899Z"
}

其中：

字段	含义
deviceId	设备编号，对应系统中的 device_code
lightIntensity	光照强度
lampStatus	灯状态
voltage	电压
timestamp	设备上报时间
5.3 最新状态表

device_latest_status 用于保存每台设备的最新状态。

设计原则：

一台设备只对应一条最新状态记录。

因此 device_id 字段需要添加唯一约束。

数据更新逻辑：

第一次上报：insert
后续上报：update
5.4 Redis 最新状态缓存

Redis 用于缓存设备最新状态，减少 MySQL 高频读取压力。

缓存 key 示例：

device:SL-001:latest

缓存 value 示例：

{
  "id": 1,
  "device_id": 1,
  "device_code": "SL-001",
  "light_intensity": 68.5,
  "lamp_status": "ON",
  "voltage": 220.0,
  "reported_at": "2026-07-11T07:56:39.899000",
  "updated_at": "2026-07-11T07:56:40.000000"
}

当前采用 Cache Aside 旁路缓存模式：

先查 Redis
Redis 没有再查 MySQL
MySQL 查到后写回 Redis
5.5 MQTT 内存队列

当前阶段使用 Python 内存队列实现高频写入削峰。

核心文件：

app/services/telemetry_queue.py
app/services/telemetry_consumer.py

队列职责：

MQTT handler：
负责接收数据、解析数据、放入队列。

telemetry_queue：
负责暂存待写入数据。

telemetry_consumer：
负责从队列批量取出数据并写入 MySQL。

当前内存队列的限制：

1. 后端进程重启后，队列数据会丢失。
2. consumer 取出数据但 commit 前崩溃，数据可能丢失。
3. 多进程部署时，每个进程有自己的内存队列。

后续可以升级为 Redis List、Redis Stream、RabbitMQ 或 Kafka。

5.6 自动控制判断

系统根据设备光照强度和阈值配置判断动作：

条件	动作
光照低于 low_threshold	TURN_ON
光照高于 high_threshold	TURN_OFF
位于阈值区间	KEEP
阈值配置关闭	DISABLED

自动判断函数位于：

app/services/auto_control.py

注意：该函数不应在内部自行 commit()，应由外层 consumer 或业务调用方统一提交事务。

5.7 Agent 智能问答

Agent 模块用于根据用户问题查询系统数据，并结合 LLM 生成回答。

Agent 当前链路：

用户问题
↓
agent_intent.py 识别设备编号和意图
↓
agent_context.py 查询数据库上下文
↓
llm_client.py 调用大模型
↓
返回回答

Agent 查询设备最新状态时，优先基于 device_latest_status，避免直接扫描历史表。

6. 环境配置
6.1 安装依赖

进入后端目录：

cd backend

创建虚拟环境：

python -m venv .venv

激活虚拟环境：

.\.venv\Scripts\Activate.ps1

安装依赖：

pip install -r requirements.txt
6.2 配置环境变量

复制配置模板：

Copy-Item .env.example .env

.env 示例：

APP_NAME=Smart Streetlight Backend
API_PREFIX=/api

MYSQL_HOST=127.0.0.1
MYSQL_PORT=3307
MYSQL_USER=root
MYSQL_PASSWORD=your_password
MYSQL_DATABASE=smart_streetlight

MQTT_HOST=127.0.0.1
MQTT_PORT=1883
MQTT_USERNAME=
MQTT_PASSWORD=
MQTT_TOPIC=streetlight-rebuild/+/telemetry

REDIS_HOST=127.0.0.1
REDIS_PORT=6379
REDIS_DB=0
REDIS_PASSWORD=

LLM_ENABLED=false
LLM_PROVIDER=openai-compatible
LLM_API_KEY=
LLM_BASE_URL=
LLM_MODEL=
LLM_TIMEOUT_SECONDS=20

注意：

.env 保存本机真实配置，不要提交到 GitHub。
.env.example 只保存模板配置，可以提交。
7. 启动项目

建议测试后台 consumer 时先不要使用 --reload，避免 reload 导致后台线程重复启动。

uvicorn app.main:app --host 127.0.0.1 --port 8000

启动成功后访问：

http://127.0.0.1:8000

接口文档：

http://127.0.0.1:8000/docs
8. MQTTX 测试
8.1 MQTT topic

发送到后端订阅的 telemetry topic，例如：

streetlight-rebuild/SL-001/telemetry
8.2 MQTT payload
{
  "deviceId": "SL-001",
  "lightIntensity": 68.5,
  "lampStatus": "ON",
  "voltage": 220.0,
  "timestamp": "2026-07-11T07:56:39.899Z"
}
8.3 MQTTX Script 随机数据

可以在 MQTTX Script 中使用如下代码模拟设备随机上报：

function handlePayload(value, msgType, index) {
  const deviceId = "SL-001";

  const lightIntensity = Number((Math.random() * 500).toFixed(1));

  let lampStatus = "ON";
  if (lightIntensity < 100) {
    lampStatus = "ON";
  } else if (lightIntensity > 300) {
    lampStatus = "OFF";
  } else {
    lampStatus = Math.random() > 0.5 ? "ON" : "OFF";
  }

  const voltage = Number((210 + Math.random() * 20).toFixed(1));

  const payload = {
    deviceId: deviceId,
    lightIntensity: lightIntensity,
    lampStatus: lampStatus,
    voltage: voltage,
    timestamp: new Date().toISOString()
  };

  return JSON.stringify(payload);
}

execute(handlePayload);

后端正常时应看到类似日志：

MQTT telemetry 数据已放入队列, device_code=SL-001, light_intensity=...
MQTT 自动判断结果: device_code=SL-001, light_intensity=..., action=...
批量写入成功: 1 条 telemetry 数据
9. 数据库验证

查看历史光照数据：

SELECT id, device_id, light_intensity, lamp_status, voltage, reported_at
FROM light_data
ORDER BY id DESC
LIMIT 10;

查看设备最新状态：

SELECT *
FROM device_latest_status;

预期结果：

light_data：
每次上报都会新增一条历史记录。

device_latest_status：
同一台设备只保留一条最新状态记录。
10. 当前已完成的架构优化
10.1 读优化
历史表 light_data
↓
最新状态表 device_latest_status
↓
Redis 缓存 latest-status

解决问题：

减少前端、Agent 高频读取 MySQL 的压力。
10.2 写优化
MQTT handler 直接写库
↓
改造成
MQTT handler 入队 + telemetry_consumer 批量写库

解决问题：

减少 MySQL 高频写入和高频 commit 压力。
11. 后续优化方向

当前项目仍是学习复现版本，后续可以继续优化：

将 Python 内存队列升级为 Redis List。
使用 Redis Stream 实现更可靠的消费确认。
使用 RabbitMQ / Kafka 支持高可靠消息队列。
增加失败重试和死信队列。
增加批量写入失败后的逐条降级处理。
增加设备编号到设备 ID 的缓存，减少频繁查询 devices 表。
增加接口自动化测试。
增加日志文件输出。
增加 Docker Compose 一键启动 MySQL、Redis、MQTT Broker。
增加前端可视化大屏。
12. 学习收获

通过本项目复现，主要学习了：

FastAPI 后端项目结构设计。
SQLAlchemy ORM 模型设计。
MySQL 表关系和唯一约束设计。
MQTT 设备数据接入。
历史表和最新状态表分离设计。
Redis 缓存与 Cache Aside 模式。
Python 内存队列与批量消费者模型。
高并发场景下的读写分离优化思路。
后台线程和 FastAPI lifespan 生命周期管理。
Agent 基于数据库上下文回答系统问题的基本流程。
13. 项目说明

本项目为学习复现项目，重点在于理解智慧路灯系统后端的核心业务链路和架构优化思路。

当前版本适合用于：

课程设计
后端学习
物联网项目复现
接口测试练习
简历项目整理
架构优化学习

不建议直接作为生产系统使用。生产环境还需要补充权限控制、消息可靠性、日志监控、异常告警、部署脚本、安全配置等内容。
