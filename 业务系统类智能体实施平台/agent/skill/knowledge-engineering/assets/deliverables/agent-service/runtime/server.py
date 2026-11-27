# -*- coding: utf-8 -*-
"""
知识工程实施 Agent · 环节4（生成目标Agent）—— Agent 运行时模板（单文件版）

把「场景知识」（knowledge/system_prompt.md + knowledge/facts.md）包装成一个
带 API Key 鉴权的 OpenAI 兼容服务：

    调用方 ──OpenAI协议 + 本地API Key──▶ 本服务 ──注入知识 + 上游真实密钥──▶ 上游大模型

与本文件同目录的约定文件：
    config.json                 运行配置（端口 / 上游地址 / 上游模型 / 文件路径）
    keys.json                   本地 API Key 列表（发给调用方的钥匙，热加载）
    knowledge/system_prompt.md  目标Agent人设与行为规则（热加载）
    knowledge/facts.md          场景知识：业务规则 / 步骤 / 边界（热加载）
    .env                        可选；上游真实密钥等敏感信息（勿提交仓库）

依赖：fastapi / uvicorn / httpx（Python 3.10+）
启动：python server.py    或    uvicorn server:app --host 0.0.0.0 --port 8321

安全约定：上游真实密钥只从环境变量 UPSTREAM_API_KEY（或 .env 文件）读取，
绝不写入 config.json，也绝不硬编码进本文件。
"""

from __future__ import annotations

import asyncio
import json
import logging
import os
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, AsyncIterator

import httpx
import uvicorn
from fastapi import Depends, FastAPI, Request
from fastapi.responses import JSONResponse, Response, StreamingResponse

# =============================================================================
# 一、常量与日志
# =============================================================================

BASE_DIR = Path(__file__).resolve().parent      # 本文件所在目录，所有相对路径的根
CONFIG_PATH = BASE_DIR / "config.json"          # 运行配置
ENV_PATH = BASE_DIR / ".env"                    # 可选的环境变量文件
SERVICE_NAME = "knowledge-agent-runtime"

# 知识注入大小上限：knowledge 目录所有 *.md 合计超过 200KB 时截断注入内容并告警
KNOWLEDGE_SIZE_LIMIT_BYTES = 200 * 1024

# 上游超时：连接 10s / 读取 180s；写入与连接池取宽松值
UPSTREAM_TIMEOUT = httpx.Timeout(connect=10.0, read=180.0, write=30.0, pool=10.0)

# 日志输出到 stdout，便于前台运行与容器采集
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s | %(message)s",
)
logger = logging.getLogger(SERVICE_NAME)

# Windows 下输出被重定向时，Python 默认按本地编码（如 GBK）写日志；
# 统一为 UTF-8，避免中文日志乱码（非 tty 场景不生效时报错则忽略）
for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        try:
            _stream.reconfigure(encoding="utf-8")
        except (OSError, ValueError):
            pass


# =============================================================================
# 二、.env 极简加载（标准库实现，不引 python-dotenv）
# =============================================================================

def load_dotenv(path: Path) -> None:
    """
    极简 .env 解析加载。

    规则：
      - 仅支持 KEY=VALUE 形式的行；跳过空行与 # 开头的注释行；
      - 值两端若带成对的单引号/双引号会被剥掉；
      - 使用 setdefault：真实环境变量优先级高于 .env 文件中的同名变量。
    """
    if not path.is_file():
        return
    try:
        # utf-8-sig：兼容带 BOM 的文件（Windows 记事本编辑常见），无 BOM 时行为同 utf-8
        lines = path.read_text(encoding="utf-8-sig").splitlines()
    except OSError as exc:
        logger.warning("读取 .env 失败，忽略该文件：%s", exc)
        return
    for raw in lines:
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
            value = value[1:-1]
        if key:
            os.environ.setdefault(key, value)
    logger.info("已加载 .env 文件：%s", path.name)


# =============================================================================
# 三、运行配置（config.json + 环境变量覆盖）
# =============================================================================

@dataclass
class RuntimeConfig:
    """运行配置的最终生效值（环境变量 > config.json）。"""

    port: int = 8321                     # 本服务监听端口
    host: str = "0.0.0.0"                # 本服务监听地址；0.0.0.0 允许局域网访问
    upstream_base_url: str = ""          # 上游 OpenAI 兼容地址（含 /v1）
    upstream_model: str = ""             # 上游模型名
    api_keys_file: str = "keys.json"     # 调用方 Key 列表文件（相对 BASE_DIR）
    knowledge_dir: str = "knowledge"     # 场景知识目录（相对 BASE_DIR）


def load_config() -> RuntimeConfig:
    """读取 config.json；UPSTREAM_BASE_URL / UPSTREAM_MODEL 环境变量优先级更高。"""
    raw: dict[str, Any] = {}
    if CONFIG_PATH.is_file():
        try:
            raw = json.loads(CONFIG_PATH.read_text(encoding="utf-8-sig"))
        except (OSError, json.JSONDecodeError) as exc:
            logger.error("config.json 解析失败，使用默认配置：%s", exc)
    cfg = RuntimeConfig(
        port=int(raw.get("port", 8321)),
        host=str(raw.get("host", "0.0.0.0")),
        api_keys_file=str(raw.get("api_keys_file", "keys.json")),
        knowledge_dir=str(raw.get("knowledge_dir", "knowledge")),
        # 优先级：环境变量 > config.json
        upstream_base_url=(os.environ.get("UPSTREAM_BASE_URL") or raw.get("upstream_base_url") or "").strip(),
        upstream_model=(os.environ.get("UPSTREAM_MODEL") or raw.get("upstream_model") or "").strip(),
    )
    if not cfg.upstream_base_url:
        logger.warning("upstream_base_url 未配置（config.json 或环境变量 UPSTREAM_BASE_URL），服务可启动但无法转发对话请求")
    if not cfg.upstream_model:
        logger.warning("upstream_model 未配置（config.json 或环境变量 UPSTREAM_MODEL），服务可启动但无法转发对话请求")
    return cfg


# =============================================================================
# 四、调用方 API Key 管理（keys.json，mtime 热加载）
# =============================================================================

class KeyStore:
    """
    本地 API Key 管理。

    keys.json 格式：[{"key": "ke-xxxx", "name": "试用Key", "created": "2026-01-01"}]
    热加载：每次校验前按文件 mtime 判断是否重新读取，
    编辑 keys.json 后无需重启服务即可生效。
    """

    def __init__(self, path: Path) -> None:
        self._path = path
        self._mtime: float | None = None
        self._keys: dict[str, dict[str, Any]] = {}

    def _reload_if_changed(self) -> None:
        """按 mtime 检查 keys.json 是否变化，变化则重新加载。"""
        try:
            mtime = self._path.stat().st_mtime
        except OSError:
            if self._mtime is not None:
                logger.warning("keys.json 已被删除，当前无任何可用 Key")
                self._mtime = None
                self._keys = {}
            return
        if mtime == self._mtime:
            return
        try:
            items = json.loads(self._path.read_text(encoding="utf-8-sig"))
            keys = {
                str(item["key"]): item
                for item in items
                if isinstance(item, dict) and item.get("key")
            }
        except (OSError, json.JSONDecodeError, KeyError, TypeError) as exc:
            logger.error("keys.json 解析失败，沿用上一次加载结果：%s", exc)
            return
        self._keys = keys
        self._mtime = mtime
        logger.info("已加载 %d 个 API Key（%s）", len(keys), self._path.name)

    def verify(self, key: str) -> dict[str, Any] | None:
        """校验调用方 Key；合法则返回该 Key 的元信息（用于日志），否则返回 None。"""
        self._reload_if_changed()
        return self._keys.get(key)

    def count(self) -> int:
        """当前已加载的 Key 数量（供 /healthz 展示）。"""
        self._reload_if_changed()
        return len(self._keys)


# =============================================================================
# 五、场景知识管理（knowledge 目录，mtime 热加载 + 200KB 截断保护）
# =============================================================================

class KnowledgeStore:
    """
    场景知识管理。

    - system_prompt.md：目标Agent人设与行为规则；
    - facts.md：场景知识（业务规则、步骤、边界）。
    热加载：记录目录内全部 *.md 的 mtime 签名，每次取用前检查，变化即整目录重载，
    FDE 修改知识文件后无需重启服务。
    大小保护：knowledge 目录所有 *.md 合计超过 200KB 时截断注入内容并记录告警日志。
    """

    SYSTEM_PROMPT_FILE = "system_prompt.md"
    FACTS_FILE = "facts.md"

    def __init__(self, knowledge_dir: Path) -> None:
        self._dir = knowledge_dir
        self._signature: tuple[tuple[str, float, int], ...] | None = None
        self._system_prompt = ""
        self._facts = ""
        self._combined = ""
        self._truncated = False
        self.reload(force=True)

    # ---------- 内部：目录签名与加载 ----------

    def _current_signature(self) -> tuple[tuple[str, float, int], ...]:
        """目录内全部 *.md 的 (文件名, mtime, 大小) 签名，用于判断是否需要重载。"""
        entries: list[tuple[str, float, int]] = []
        if self._dir.is_dir():
            for path in sorted(self._dir.glob("*.md")):
                try:
                    st = path.stat()
                    entries.append((path.name, st.st_mtime, st.st_size))
                except OSError:
                    continue
        return tuple(entries)

    def reload(self, force: bool = False) -> None:
        """按 mtime 签名检查并（可选强制）重载知识文件。"""
        sig = self._current_signature()
        if not force and sig == self._signature:
            return
        self._signature = sig
        self._system_prompt = self._read_md(self.SYSTEM_PROMPT_FILE)
        self._facts = self._read_md(self.FACTS_FILE)
        combined = "\n\n".join(p for p in (self._system_prompt.strip(), self._facts.strip()) if p)
        # 大小保护：目录内所有 md 合计字节数
        total_md_bytes = sum(size for _, _, size in sig)
        self._truncated = False
        if total_md_bytes > KNOWLEDGE_SIZE_LIMIT_BYTES:
            raw_bytes = combined.encode("utf-8")[:KNOWLEDGE_SIZE_LIMIT_BYTES]
            combined = raw_bytes.decode("utf-8", errors="ignore")
            combined += "\n\n<!-- [runtime] 知识内容超过 200KB 上限，已截断 -->"
            self._truncated = True
            logger.warning(
                "knowledge 目录 md 合计 %d 字节，超过 %d 字节上限，注入内容已截断",
                total_md_bytes,
                KNOWLEDGE_SIZE_LIMIT_BYTES,
            )
        self._combined = combined
        logger.info(
            "知识加载完成：system_prompt=%d字节 facts=%d字节 截断=%s",
            len(self._system_prompt.encode("utf-8")),
            len(self._facts.encode("utf-8")),
            self._truncated,
        )

    def _read_md(self, name: str) -> str:
        """读取单个知识文件；缺失/读失败时告警并返回空串（注入时跳过该部分）。"""
        path = self._dir / name
        if not path.is_file():
            logger.warning("知识文件缺失：%s（注入时将跳过该部分）", path)
            return ""
        try:
            return path.read_text(encoding="utf-8-sig", errors="replace")
        except OSError as exc:
            logger.error("知识文件读取失败 %s：%s", path, exc)
            return ""

    # ---------- 对外接口 ----------

    def get_injection_text(self) -> str:
        """每次请求前调用：先按 mtime 热加载检查，再返回注入用的知识文本（可能为空串）。"""
        self.reload()
        return self._combined

    def status(self) -> dict[str, Any]:
        """供 /healthz 展示的知识加载状态。"""
        self.reload()
        return {
            "dir": str(self._dir),
            "system_prompt_loaded": bool(self._system_prompt),
            "facts_loaded": bool(self._facts),
            "injection_bytes": len(self._combined.encode("utf-8")),
            "truncated": self._truncated,
            "md_files": [name for name, _, _ in (self._signature or ())],
        }


# =============================================================================
# 六、仿 OpenAI 错误体
# =============================================================================

class OpenAIError(Exception):
    """业务可控错误：以 OpenAI 风格错误体返回给调用方。"""

    def __init__(
        self,
        status_code: int,
        message: str,
        *,
        err_type: str = "invalid_request_error",
        code: str | None = None,
        param: str | None = None,
    ) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.message = message
        self.err_type = err_type
        self.code = code
        self.param = param


def openai_error_response(exc: OpenAIError) -> JSONResponse:
    """构造仿 OpenAI 的错误体：{"error": {"message", "type", "param", "code"}}。"""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {
                "message": exc.message,
                "type": exc.err_type,
                "param": exc.param,
                "code": exc.code,
            }
        },
    )


# =============================================================================
# 七、启动初始化（顺序：.env → config.json → 密钥库 → 知识库 → 上游密钥）
# =============================================================================

# 放在模块顶层，保证 `python server.py` 与 `uvicorn server:app` 两种启动方式行为一致
load_dotenv(ENV_PATH)
CFG = load_config()
KEY_STORE = KeyStore(BASE_DIR / CFG.api_keys_file)
KNOWLEDGE = KnowledgeStore(BASE_DIR / CFG.knowledge_dir)
UPSTREAM_API_KEY = os.environ.get("UPSTREAM_API_KEY", "").strip()
if not UPSTREAM_API_KEY:
    logger.warning("环境变量 UPSTREAM_API_KEY 为空：上游调用可能被上游拒绝（密钥不落盘，仅从环境/.env 读取）")
else:
    logger.info("已读取 UPSTREAM_API_KEY（不回显内容）")
logger.info(
    "配置加载完成：port=%d host=%s upstream_model=%s upstream_base_url=%s",
    CFG.port,
    CFG.host,
    CFG.upstream_model or "(未配置)",
    CFG.upstream_base_url or "(未配置)",
)


# =============================================================================
# 八、鉴权与知识注入
# =============================================================================

def extract_api_key(request: Request) -> str:
    """从请求头提取调用方 Key：优先 Authorization: Bearer <key>，其次 X-API-Key: <key>。"""
    auth = request.headers.get("authorization", "")
    if auth[:7].lower() == "bearer ":
        return auth[7:].strip()
    return (request.headers.get("x-api-key") or "").strip()


async def require_api_key(request: Request) -> dict[str, Any]:
    """鉴权依赖：校验失败抛 OpenAIError(401)，成功返回 Key 元信息（用于日志）。"""
    key = extract_api_key(request)
    if not key:
        raise OpenAIError(
            401,
            "未提供 API Key：请通过 'Authorization: Bearer <key>' 或 'X-API-Key: <key>' 请求头携带。",
            code="invalid_api_key",
        )
    info = KEY_STORE.verify(key)
    if info is None:
        raise OpenAIError(
            401,
            f"Incorrect API key provided: {key[:8]}***. 请使用 keys.json 中登记的 Key。",
            code="invalid_api_key",
        )
    return info


def inject_knowledge(messages: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """
    知识注入规则（不修改调用方原始消息，返回新列表）：

      - 请求无 system 消息：知识作为 system 前置（知识system → 对话消息）；
      - 请求有 system 消息：保留用户 system，知识追加其后
        （用户system → 知识system → 对话消息）。

    实现：定位开头连续 system 消息的末尾，把知识消息插入该位置。
    """
    knowledge_text = KNOWLEDGE.get_injection_text()
    if not knowledge_text:
        return list(messages)
    knowledge_msg: dict[str, Any] = {"role": "system", "content": knowledge_text}
    head = 0
    while head < len(messages) and isinstance(messages[head], dict) and messages[head].get("role") == "system":
        head += 1
    return messages[:head] + [knowledge_msg] + messages[head:]


# =============================================================================
# 九、上游转发（非流式 / SSE 流式）
# =============================================================================

def _upstream_headers() -> dict[str, str]:
    """构造上游请求头：携带上游真实密钥（仅服务端持有，不下发）。"""
    return {"Authorization": f"Bearer {UPSTREAM_API_KEY}"}


def _upstream_url() -> str:
    """上游对话端点：base_url 去尾斜杠后拼 /chat/completions。"""
    return CFG.upstream_base_url.rstrip("/") + "/chat/completions"


def _passthrough_response(resp: httpx.Response) -> Response:
    """把上游响应（含错误状态码与错误体）原样透传给调用方。"""
    return Response(
        content=resp.content,
        status_code=resp.status_code,
        media_type=resp.headers.get("content-type", "application/json"),
    )


async def forward_once(url: str, headers: dict[str, str], payload: dict[str, Any]) -> Response:
    """非流式转发：直接透传上游响应；连接失败/超时返回 502/504 仿 OpenAI 错误体。"""
    try:
        async with httpx.AsyncClient(timeout=UPSTREAM_TIMEOUT) as client:
            resp = await client.post(url, headers=headers, json=payload)
    except httpx.TimeoutException as exc:
        logger.error("上游超时：%s", exc.__class__.__name__)
        raise OpenAIError(
            504,
            f"上游服务超时：{exc.__class__.__name__}",
            err_type="upstream_error",
            code="upstream_timeout",
        ) from exc
    except httpx.HTTPError as exc:
        logger.error("上游不可达：%s", exc.__class__.__name__)
        raise OpenAIError(
            502,
            f"上游服务不可达：{exc.__class__.__name__}",
            err_type="upstream_error",
            code="upstream_unreachable",
        ) from exc
    logger.info("上游响应：status=%d bytes=%d", resp.status_code, len(resp.content))
    return _passthrough_response(resp)


async def forward_streaming(url: str, headers: dict[str, str], payload: dict[str, Any]) -> Response:
    """
    流式转发（SSE）：

      - 先建立上游流式连接；建连失败按 502/504 返回仿 OpenAI 错误体；
      - 上游正常后逐 chunk 透传 SSE 字节流（data: {...}\\n\\n），
        若上游未发送结束标记则补发 data: [DONE]；
      - 上游返回 4xx/5xx 时读取完整错误体后透传状态码，不进入 SSE；
      - 客户端断开时触发 asyncio.CancelledError，finally 中关闭上游连接 = 取消上游请求。
    """
    client = httpx.AsyncClient(timeout=UPSTREAM_TIMEOUT)
    try:
        req = client.build_request("POST", url, headers=headers, json=payload)
        resp = await client.send(req, stream=True)
    except httpx.TimeoutException as exc:
        await client.aclose()
        logger.error("上游超时（stream）：%s", exc.__class__.__name__)
        raise OpenAIError(
            504,
            f"上游服务超时：{exc.__class__.__name__}",
            err_type="upstream_error",
            code="upstream_timeout",
        ) from exc
    except httpx.HTTPError as exc:
        await client.aclose()
        logger.error("上游不可达（stream）：%s", exc.__class__.__name__)
        raise OpenAIError(
            502,
            f"上游服务不可达：{exc.__class__.__name__}",
            err_type="upstream_error",
            code="upstream_unreachable",
        ) from exc

    # 上游返回错误：读取完整错误体后透传，不进入 SSE 流
    if resp.status_code >= 400:
        body = await resp.aread()
        await resp.aclose()
        await client.aclose()
        logger.warning("上游错误透传（stream）：status=%d", resp.status_code)
        return Response(
            content=body,
            status_code=resp.status_code,
            media_type=resp.headers.get("content-type", "application/json"),
        )

    async def sse_relay() -> AsyncIterator[bytes]:
        """SSE 中继生成器：逐 chunk 透传上游字节流，并保证以 data: [DONE] 结束。"""
        try:
            done_seen = False
            async for chunk in resp.aiter_bytes():
                if b"[DONE]" in chunk:
                    done_seen = True
                yield chunk
            if not done_seen:
                yield b"data: [DONE]\n\n"
        except asyncio.CancelledError:
            # 客户端断开：关闭 httpx 响应即取消上游请求
            logger.info("客户端断开，已取消上游流式请求")
            raise
        finally:
            await resp.aclose()
            await client.aclose()

    return StreamingResponse(
        sse_relay(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


# =============================================================================
# 十、FastAPI 应用与端点
# =============================================================================

app = FastAPI(
    title=SERVICE_NAME,
    version="1.0.0",
    description="知识工程实施 · 环节4 目标Agent运行时模板：场景知识 + API Key 鉴权的 OpenAI 兼容服务",
)


@app.exception_handler(OpenAIError)
async def openai_error_handler(request: Request, exc: OpenAIError) -> JSONResponse:  # noqa: ARG001
    """把 OpenAIError 统一渲染成仿 OpenAI 错误体。"""
    return openai_error_response(exc)


@app.get("/")
async def root() -> dict[str, Any]:
    """服务根路径：简单指引（无鉴权）。"""
    return {
        "service": SERVICE_NAME,
        "health": "/healthz",
        "openai_api": ["/v1/models", "/v1/chat/completions"],
        "auth": "Authorization: Bearer <key> 或 X-API-Key: <key>",
    }


@app.get("/healthz")
async def healthz() -> dict[str, Any]:
    """健康检查：服务名 / 上游模型 / 知识文件加载状态（无鉴权）。"""
    return {
        "service": SERVICE_NAME,
        "status": "ok",
        "model": CFG.upstream_model,
        "upstream_configured": bool(CFG.upstream_base_url) and bool(CFG.upstream_model),
        "upstream_api_key_loaded": bool(UPSTREAM_API_KEY),
        "keys_loaded": KEY_STORE.count(),
        "knowledge": KNOWLEDGE.status(),
    }


@app.get("/v1/models")
async def list_models(_key_info: dict[str, Any] = Depends(require_api_key)) -> dict[str, Any]:
    """OpenAI 兼容：返回上游配置的模型列表（需鉴权）。"""
    return {
        "object": "list",
        "data": [
            {
                "id": CFG.upstream_model,
                "object": "model",
                "created": int(time.time()),
                "owned_by": "upstream",
            }
        ],
    }


@app.post("/v1/chat/completions")
async def chat_completions(request: Request, key_info: dict[str, Any] = Depends(require_api_key)) -> Response:
    """
    OpenAI 兼容对话接口（核心端点）：

      1. 校验请求体（messages 必填且为非空对象数组）；
      2. 注入场景知识（用户system → 知识system → 对话消息）；
      3. 以服务端配置的模型向上游转发（stream=true 走 SSE，否则直接转发）；
      4. 上游错误透传状态码与错误体；上游不可达/超时返回 502/504。
    """
    # ---- 1. 解析与校验请求体 ----
    try:
        body = await request.json()
    except Exception as exc:
        raise OpenAIError(400, "请求体不是合法 JSON。") from exc
    if not isinstance(body, dict):
        raise OpenAIError(400, "请求体必须是 JSON 对象。")
    messages = body.get("messages")
    if not isinstance(messages, list) or not messages:
        raise OpenAIError(400, "缺少必填字段 messages（非空数组）。", param="messages")
    if not all(isinstance(m, dict) and "role" in m for m in messages):
        raise OpenAIError(400, "messages 中每个元素必须是包含 role 字段的对象。", param="messages")
    if not CFG.upstream_base_url or not CFG.upstream_model:
        raise OpenAIError(
            500,
            "服务端未配置 upstream_base_url / upstream_model，无法转发对话请求。",
            err_type="server_config_error",
            code="upstream_not_configured",
        )

    # ---- 2. 组装上游请求体：注入知识 + 以服务端配置覆盖模型 ----
    payload = dict(body)
    payload["messages"] = inject_knowledge(messages)
    payload["model"] = CFG.upstream_model  # 以部署配置为准，不信任请求中的 model 字段
    stream = bool(body.get("stream"))

    logger.info(
        "chat请求：key=%s stream=%s messages=%d",
        key_info.get("name", "?"),
        stream,
        len(messages),
    )

    # ---- 3. 转发 ----
    if stream:
        return await forward_streaming(_upstream_url(), _upstream_headers(), payload)
    return await forward_once(_upstream_url(), _upstream_headers(), payload)


# =============================================================================
# 十一、入口
# =============================================================================

if __name__ == "__main__":
    # 直接 `python server.py` 启动；等价于 `uvicorn server:app --host 0.0.0.0 --port 8321`
    uvicorn.run(app, host=CFG.host, port=CFG.port, log_level="info")
