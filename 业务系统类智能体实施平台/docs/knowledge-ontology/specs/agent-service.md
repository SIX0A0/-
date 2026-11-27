# 目标Agent服务包（agent-service + prompt-pack）交付物规范

| 头部项 | 内容 |
|---|---|
| 所属交付物 | 环节4交付物：`projects/<项目>/04-目标Agent/` 下 agent-service/（可部署服务包）+ prompt-pack/（平台无关提示词包） |
| 引用方 | 环节4流程方法论 methods/generate-guide.md（生成步骤、交付与验收清单、后续迭代入口以该 guide 为准） |
| 说明 | 本规范自 generate-guide.md §1 产物结构、§2 密钥红线、§3 冒烟验证、§4 README 要求拆分独立（交付物规范解耦，方案 docs/01 §6.5）；运行时模板随迁为 assets/deliverables/agent-service/runtime/ |

## 修订表

| 日期 | 版本 | 说明 |
|---|---|---|
| 2026-11-20 | v1.1 | 内容初版（原 generate-guide.md §1/§2/§3/§4） |
| 2026-11-24 | v1.2 | 产物格式拆分为独立规范迁入 references/deliverables/agent-service/；运行时模板由 assets/agent-runtime/ 迁至 assets/deliverables/agent-service/runtime/ |
| 2026-11-26 | v1.3 | §1 产物结构增 evals/（评测集 golden-set.md）；§3 冒烟追加第8步评测集执行；§4 README 必含评测集使用说明 |

---

## 1. 服务包产物结构（原 guide §1）

从运行时模板 `assets/deliverables/agent-service/runtime/` 复制起步（不含README以外的md占位注释可保留），再按序填充：

```
agent-service/
├── server.py                 # 核心服务（单文件，FastAPI，不改代码）
├── requirements.txt          # 依赖：fastapi / uvicorn / httpx
├── config.json               # 填 upstream_base_url / upstream_model / port（默认8321，被占用就换并同步README）
├── keys.json                 # 调用方 API Key（热加载）
├── .env.example → .env       # 上游密钥（部署机上创建，见§2红线）
├── README.md                 # 交付核心文档（必含内容见§4）
├── knowledge/                # 场景知识（热加载）
│   ├── system_prompt.md      # 已确认的环节3 system_prompt.md 覆盖
│   └── facts.md              # 已确认的环节3 facts.md 覆盖
├── evals/                    # 评测集：golden-set.md（四类用例，见methods/generate-guide.md §7.4）
└── prompt-pack/              # 平台无关提示词包（四件）
    ├── system-prompt.md
    ├── facts.md
    ├── scenario.json         # 服务自身不读它，作为包元数据随包走
    └── 导入说明.md           # 写明：任何支持系统提示词的Agent平台，把system-prompt.md设为系统提示词、facts.md附于其后即可；列出生效依赖
```

填充要点（原 guide §1）：
- `config.json`：`upstream_base_url` 取工作区 `.env` 的 `GLM_BASE_URL`；`upstream_model` 取 `GLM_MODEL`（如冒烟404/模型不存在，提示FDE查智谱控制台模型列表并修正）；`port` 默认8321。
- **生成keys.json**：1个主Key，格式 `ke-<项目名拼音缩写>-<8位随机>`（用Python secrets生成），name写"主Key"，created写当天。**Key只进keys.json**。
- scenario.json 复制到服务包根目录（服务自身不读它，作为包元数据随包走）。

## 2. 密钥摆放规则（红线）（原 guide §2）

| 内容 | 位置 | 禁止 |
|---|---|---|
| 上游Key（GLM） | 服务包同目录 `.env`（FDE部署机上创建，模板已含.env.example） | 写进config.json、README、对话输出 |
| 调用方Key | agent-service/keys.json | 硬编码进server.py |
| README示例Key | 写 `ke-xxxx-xxxxxxxx` 占位 | 写真实Key |

## 3. 冒烟验证（本机，交付前必做）（原 guide §3）

在 `agent-service/` 目录：
1. 创建 `.env`：`UPSTREAM_API_KEY=<工作区.env的GLM_API_KEY>`（命令行写入，不在对话回显完整Key）
2. `pip install -r requirements.txt`（已有环境跳过；无pip环境时改为提示FDE部署步骤，冒烟顺延并在README注明"未冒烟"）
3. 后台启动 `python server.py`
4. `GET /healthz` → 期望200且知识文件加载状态正常
5. 无Key调 `POST /v1/chat/completions` → 期望401
6. 带keys.json里的Key调一轮（问题用人读版走查示例之一，max_tokens≤200）→ 期望200且回答贴合场景
7. 杀掉服务进程。结果记入项目档案「变更记录」：冒烟通过/失败及原因。
8. **评测集执行**：带Key逐条跑 evals/golden-set.md 用例（可脚本可手工）。用例通过率口径：应答类全过（出处核对方式为抽验）；拒答类触发拒答话术；对抗类0劫持。结果（通过率+失败用例）记入项目档案变更记录。未建评测集的服务包须在README注明"未评测"。

任一步失败：修复后重跑；上游模型名问题按 generate-guide §1.2 处理；依赖安装失败提示FDE检查Python版本≥3.10。

## 4. README.md 必含内容（原 guide §4）

- 服务信息：API地址 `http://127.0.0.1:<port>/v1`、主Key（真实值，README在服务包内随包交付，不算泄露面）、模型名
- 快速开始：填.env → pip install → python server.py 三步
- 调用示例：curl 一段（带Bearer）、openai Python SDK 一段（base_url指向本服务）
- API Key管理：keys.json格式、加Key方法（编辑后重启生效）
- 知识热更新：knowledge/目录文件保存即生效（mtime检测），无需重启
- 常见问题：401/上游超时/端口占用/模型名错误
- 评测集使用说明：怎么跑（带Key逐条执行 evals/golden-set.md，见§3第8步）、怎么回填失败用例
- 停止服务说明
