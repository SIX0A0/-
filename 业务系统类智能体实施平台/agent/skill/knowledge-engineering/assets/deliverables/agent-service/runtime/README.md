# Agent 运行时（知识工程实施 · 环节4 模板）

把「场景知识」（系统提示词 + 知识文件）包装成一个带 API Key 鉴权的 **OpenAI 兼容服务**。
调用方像调 OpenAI 一样调它；本服务在请求里注入知识，再用上游真实密钥转发给大模型。

```
调用方 ──OpenAI协议 + 本地API Key──▶ 本服务(server.py) ──注入知识 + UPSTREAM_API_KEY──▶ 上游大模型
```

> 本目录是模板。环节4落地时把整个目录复制到 `projects/<项目>/04-目标Agent/agent-service/`，
> 填配置、填充 `knowledge/` 两份知识文件后再交付。

## 目录结构

```
runtime/
├── server.py                 # 核心服务（单文件，FastAPI）
├── requirements.txt          # 依赖：fastapi / uvicorn / httpx
├── config.json               # 运行配置（端口、上游地址、上游模型）
├── keys.json                 # 调用方 API Key 列表（热加载）
├── .env.example              # 环境变量模板，复制为 .env 使用
├── README.md                 # 本文件
└── knowledge/                # 场景知识（热加载）
    ├── system_prompt.md      # 目标Agent人设与行为规则（占位模板）
    └── facts.md              # 场景知识：背景/步骤/规则/口径/禁区/异常（占位模板）
```

## 5 分钟启动指南

前置：Python ≥ 3.10，仅支持 Linux / macOS / Windows。

```bash
# 1. 安装依赖（仅三个包）
pip install -r requirements.txt

# 2. 填 config.json：upstream_base_url（上游 OpenAI 兼容地址，含 /v1）、upstream_model
#    例：https://open.bigmodel.cn/api/paas/v4  +  glm-4-plus

# 3. 准备上游密钥（不写入 config.json，安全红线）
cp .env.example .env      # Windows 用 copy
# 编辑 .env，填 UPSTREAM_API_KEY=<上游真实密钥>

# 4. 启动
python server.py

# 5. 验证
curl http://127.0.0.1:8321/healthz
```

`/healthz` 返回 200 且 `knowledge.system_prompt_loaded` / `facts_loaded` 均为 `true`，即可对外服务。

### 配置优先级（重要）

| 配置项 | 来源1（高） | 来源2（低） |
|---|---|---|
| 上游地址 | 环境变量 `UPSTREAM_BASE_URL`（或 .env） | `config.json` 的 `upstream_base_url` |
| 上游模型 | 环境变量 `UPSTREAM_MODEL`（或 .env） | `config.json` 的 `upstream_model` |
| 上游密钥 | 环境变量 `UPSTREAM_API_KEY`（或 .env） | ——（**禁止**写入 config.json） |

即：**环境变量 > config.json**。`.env` 文件由 server.py 用标准库自行解析加载（KEY=VALUE 行，# 注释），
真实环境变量优先于 .env 里的同名变量。端口、Key 文件路径、知识目录只在 `config.json` 配置。

## 调用示例

服务地址：`http://127.0.0.1:<port>/v1`（局域网访问把 127.0.0.1 换成本机 IP）。
鉴权两种方式任选：`Authorization: Bearer <key>` 或 `X-API-Key: <key>`。

### curl

```bash
curl http://127.0.0.1:8321/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H "X-API-Key: ke-demo-0001" \
  -d '{
    "model": "any",
    "messages": [
      {"role": "user", "content": "你好，介绍一下你能做什么"}
    ],
    "stream": false
  }'
```

说明：`model` 字段会被服务端 `config.json` 的 `upstream_model` 覆盖，随便填非空即可。
流式：`"stream": true`，返回 SSE（`data: {...}\n\n`，以 `data: [DONE]` 结束）。

### openai Python SDK

```python
from openai import OpenAI

client = OpenAI(
    base_url="http://127.0.0.1:8321/v1",
    api_key="ke-demo-0001",   # 本服务API Key；SDK 走 Authorization: Bearer，服务端同样认可
)

resp = client.chat.completions.create(
    model="any",              # 占位即可，服务端以下游配置为准
    messages=[{"role": "user", "content": "你好，介绍一下你能做什么"}],
    stream=True,              # 流式
)
for chunk in resp:
    delta = chunk.choices[0].delta.content if chunk.choices else ""
    if delta:
        print(delta, end="", flush=True)
```

### 知识注入规则

服务自动把 `knowledge/` 两份文件注入对话，调用方无感知：

- 请求**没有** system 消息：知识作为 system 消息前置；
- 请求**有** system 消息：保留调用方的 system，知识作为额外 system 消息追加在其后
  （顺序：用户system → 知识system → 对话消息）。

## API Key 管理

`keys.json` 格式（数组，可放多个）：

```json
[
  {"key": "ke-demo-0001", "name": "示例Key", "created": "2026-01-01"}
]
```

**加 Key / 换 Key / 删 Key**：直接编辑 `keys.json` 保存即可——服务按文件 mtime 热加载，
**无需重启**，下一次请求立即生效。建议命名 `ke-<项目名拼音缩写>-<8位随机>`（Python `secrets.token_hex(4)` 可生成随机段），
`name` 写用途（如「主Key」「客户试用Key」），便于日志与轮换。

示例里的 `ke-demo-0001` 仅用于演示，交付前请替换并删除。

## 知识文件修改即生效

`knowledge/system_prompt.md`、`knowledge/facts.md`（以及目录内其他 `.md`）保存后，服务按
mtime 检测自动重载，**下一次请求即用新知识，无需重启**——FDE 迭代知识文件不用碰服务。

保护机制：`knowledge/` 目录所有 `.md` 合计超过 **200KB** 时，注入内容会被截断并在服务日志告警
（`/healthz` 的 `knowledge.truncated` 也会置 true），请控制知识篇幅或精简后拆分场景。

## 接口一览

| 方法 | 路径 | 鉴权 | 说明 |
|---|---|---|---|
| GET | `/healthz` | 无 | 服务名、模型、知识文件加载状态 |
| GET | `/v1/models` | 需要 | OpenAI 兼容模型列表（返回上游配置的模型） |
| POST | `/v1/chat/completions` | 需要 | OpenAI 兼容对话；支持流式/非流式 |

其他行为：请求体缺 `messages` 返回 400（仿 OpenAI 错误体）；无 Key/Key 错误返回 401；
上游错误原样透传状态码与错误体；上游连不上返回 502、读超时返回 504（连接 10s / 读取 180s）；
流式请求中客户端断开会自动取消上游请求。

## 停止服务

前台运行直接 `Ctrl+C`。后台/无终端运行：

```bash
# Linux / macOS
kill $(pgrep -f "python server.py")

# Windows (PowerShell)
Stop-Process -Name python -Force   # 或按 PID：Stop-Process -Id <pid> -Force
```

## 常见问题

**1. 端口被占用（`Address already in use` / `Only one usage of each socket address`）**
改 `config.json` 的 `port`（如 8322）重启；或找到占用者：
Windows `netstat -ano | findstr 8321` → `tasklist /fi "PID eq <pid>"`；
Linux `lsof -i:8321`。

**2. 调用返回 401**
三查：① 请求头是否带了 `X-API-Key` 或 `Authorization: Bearer`（二选一即可）；
② Key 是否在 `keys.json` 里（编辑保存即生效，注意 JSON 语法）；
③ Key 是否有多余空格或被代理网关改写。

**3. 上游超时（504）**
读超时 180s / 连接 10s。先查 `UPSTREAM_API_KEY` 是否填了、`upstream_base_url` 是否含 `/v1`、
本机能否直连上游（`curl <upstream_base_url>/models` 带上游Key试一把）；大模型推理慢属正常，
180s 内未完成才报 504。

**4. 上游 502（upstream_unreachable）**
地址写错、DNS 不通、网络策略拦截。用浏览器或 curl 验证 `upstream_base_url` 可达性。

**5. 返回 500 `upstream_not_configured`**
`config.json` 里 `upstream_base_url` 或 `upstream_model` 还没填。

**6. 上游 404 / 模型不存在**
`upstream_model` 名字与上游控制台不一致，按上游模型列表修正后重启（config.json 不热加载）。

**7. 流式输出整段蹦出来（不逐字）**
中间反代缓冲所致（如 Nginx）。确认保留响应头 `X-Accel-Buffering: no`（服务已带）或给代理关 `proxy_buffering`。

## 已知限制

- 单文件单进程实现：无用量配额、无限流、无请求持久化；生产网关侧自行叠加。
- `keys.json` 为明文 JSON，请控制服务机访问权限；泄露时删条目即失效（热加载立即生效）。
- `config.json`（端口/上游地址/模型）不热加载，修改后需重启；知识与调用方 Key 热加载。
- 请求中的 `model` 字段会被服务端配置覆盖，多模型路由不在本模板职责内。
