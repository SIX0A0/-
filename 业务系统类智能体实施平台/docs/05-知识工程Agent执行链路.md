# 05 · 知识工程Agent执行链路

> 用途：把实施Agent的完整执行链路具象化为节点对照表。**每次迭代后按 §5 自检清单逐节点核对**：链路是检测基准，Agent行为是受检对象。行为与链路不一致 = 回归缺陷。
> 对应关系：本文件描述"应该怎样"，SKILL.md 与 references 定义"怎样做"，docs/01 定义"为什么这样做"。三者冲突时以 docs/01 为准修订前两者。
> 版本：v1.5（2026-11-24，十问增第⑪条全库一致性四步、N3落点改deliverables路径；此前 v1.4 环节2两段式纪要先行 N2.1–N2.9，v1.3 环节3分解树链路，v1.2 动态编队层，v1.1 N2八域节点）。

## 1. 入口层

| 节点 | 行为 | 行为定义落点 |
|---|---|---|
| E1 预设入口 | 用户以预设「知识工程实施」新建会话 → persona 前缀注入（角色+指向技能）→ 模型按前缀加载技能 knowledge-engineering | bundle/cordis.patch.yml（persona.prefix） |
| E2 技能入口 | 任意会话中用户点名或需求匹配 → skill 工具加载 SKILL.md | ~/.dsh/skills/knowledge-engineering/SKILL.md |
| E3 启动序列 | 确定项目名（`<客户名-项目名>`）→ 读/建 `projects/<项目>/00-项目档案.md` → 按档案「当前环节」定位环节 → 加载该环节 reference → 进入环节 | SKILL.md 启动节 |
| E3.5 本体预读 | 环节执行前按 docs/knowledge-ontology/ONTOLOGY.md §2 矩阵预读本环节对应知识（方法+规则+规范+契约），本体库即层1能力来源 | ONTOLOGY.md |

## 1.5 编队层（动态）

| 节点 | 行为 | 落点 |
|---|---|---|
| C1 派单判据 | 重上下文/独立核对/可并行/机械批量，任一满足才派；否则主控亲自做（权威枚举 crew-guide §1） | references/crew-guide.md §1 |
| C2 工单下发 | 七件套工单（角色由工单定义），子Agent黑板作业 | crew-guide §2 |
| C3 验收回收 | 落盘检查→格式校验→抽样核对；重派≤2次 | crew-guide §3 |
| C4 交互边界 | 一切用户交互在主控；子Agent禁交互 | crew-guide §5 |

## 2. 主链路：四环节流水线

### 环节1 · 调研引导（两步交付）

| 节点 | 行为 | 落点 |
|---|---|---|
| N1.1 触发 | FDE 给出业务目标/调研目标 | survey-method §1.1 |
| N1.2 预读 | docs/knowledge-ontology/methods/survey-method.md + docs/knowledge-ontology/specs/survey-plan.md + docs/knowledge-ontology/specs/industry-brief.md | SKILL.md 环节表 |
| N1.3 方向推导 | 按 §1.1A 两层框架推导：通用层（X轴用户群体×Y轴流程×IOCT交叉矩阵+数据可得性/知识位置）；行业上下文层查 methods/survey-contexts/_registry.md，已注册叠加行业专属维度，未注册通用层先行并提示沉淀 | survey-method §1.1A + survey-contexts/_registry.md |
| N1.4 方向呈现 | 对话回复中给出方向要点（精简表格或列表） | survey-method §1.1A |
| N1.5 工具提问 | **同回合**调用 ask_user_question 弹问题卡片（3-6问，可带选项+description），不得写在文本末尾等待 | survey-method §1.1A |
| N1.6 回答合并 | 要点合并进方向卡静默存档 `01-调研计划/<客户名>调研方向-vN.md`；关键项未覆盖可再追问一轮（最多两轮） | survey-method §1.1A |
| N1.7 方向确定 | 用户明确肯定（"可以/就按这个来"）=确定；档案「决策记录」登记 | survey-method §1.1A |
| N1.8 双产物 | ①`<客户名>行业预研-vN.md`（web_search 搜集+逐条来源+未查到显式标注）②`<客户名>调研计划-vN.docx`（office-docx 生成，全文等线，七章结构） | docs/knowledge-ontology/specs/industry-brief.md + docs/knowledge-ontology/specs/survey-plan.md |
| N1.9 门禁自检 | 方向已确定；计划覆盖全部方向行；每对象≥3专属问题；行业包无编造 | SKILL.md 环节表 |
| N1.10 交付留痕 | present 两产物 + 档案环节状态/变更记录更新 | SKILL.md 通用规则 |

### 环节2 · 业务知识解构（两段式：纪要先行）

| 节点 | 行为 | 落点 |
|---|---|---|
| N2.1 提交调研记录 | FDE 提交调研记录（任意形态：语音转写稿/对话纪要/现场速记/已成文报告；md/docx/pdf/txt/xlsx） | deconstruct-guide |
| N2.2 预读 | docs/knowledge-ontology/methods/summary-guide.md + docs/knowledge-ontology/methods/deconstruct-guide.md + docs/knowledge-ontology/methods/knowledge-models/industrial-manufacturing/domain-model.md + docs/knowledge-ontology/methods/knowledge-models/domain-standards-index.md + docs/knowledge-ontology/specs/survey-minutes.md + docs/knowledge-ontology/specs/knowledge-report.md；docx/pdf 先加载 office 技能 | SKILL.md 环节表 |
| N2.3 五问提炼归位 | 按五问R1-R5提炼归位写纪要草稿（完整纪要/成文报告走轻量核对档），条目带三态标记（✅/⚠️/❌）+说话人+原话+来源；附矛盾/缺口清单 | summary-guide §1-§4 + docs/knowledge-ontology/specs/survey-minutes.md |
| N2.4 纪要定稿 | present纪要 → FDE审核（回答⚠️项、处置❌项：补问更新或带缺口进解构）→ FDE明确"定稿" → 档案决策记录登记 | summary-guide §5 |
| N2.5 八域抽取 | 以定稿纪要为唯一基准八域抽取（0全景/1产品/2工艺/3资产/4业务系统与数据/5问题与机会/6指标基线/7经验与知识资产），忠于原文，evidence双源（纪要原话优先+原始材料核对） | deconstruct-guide §1§2 |
| N2.6 机读产物 | 写 `02-业务知识/data.json`（v3八域契约，固定名；仅含v1旧字段时打印兼容提示正常渲染） | docs/knowledge-ontology/specs/knowledge-report.md |
| N2.7 渲染 | `python scripts/render_report.py --data data.json --out <客户名>知识报告-vN.html`（八域分章） | deconstruct-guide §4 |
| N2.8 缺口+覆盖+文档登记核对 | 对照纪要缺口清单+环节1计划列信息缺口 → 项目档案；核对数据覆盖映射三态（auto/manual/none）齐全且有依据；核对文档资产登记覆盖已归档全部材料 | deconstruct-guide §5 |
| N2.9 门禁+交付 | 纪要生成留痕/渲染校验过/痛点有分类等级/需求有溯源/覆盖映射三态齐全/文档资产登记完整 → present HTML → 档案更新 | deconstruct-guide §5§6 |

### 环节3 · 场景知识构建

| 节点 | 行为 | 落点 |
|---|---|---|
| N3.1 触发与四问 | FDE 认可业务知识并定场景；Agent 一次问清四件事（场景名/用户/成功标准/边界） | scenario-guide §1 |
| N3.2 模式选择 | 四模式（qa/analysis/report/guide）选主模式；任务流骨架可裁剪不可乱序 | scenario-guide §2 |
| N3.3 建registry | 读环节2 data.json 八域，为每能力挑知识对象登记 knowledge_registry（source 指向环节2对象） | scenario-guide §3 + docs/knowledge-ontology/specs/scenario-data.md |
| N3.4 展开任务流 | 逐能力展开任务流写 scenario-data.json（权威源）：步骤五要素（输入/动作/refs/输出/fallback） | scenario-guide §1 + docs/knowledge-ontology/specs/scenario-data.md |
| N3.5 渲染人读HTML | `python scripts/render_scenario.py --data scenario-data.json --out <客户名>场景知识-人读-vN.html`；人读HTML=数据的渲染，天然一致 | docs/knowledge-ontology/specs/scenario-data.md §12 + spec.md |
| N3.6 转写 | facts.md（逐步骤句式：输入X后执行Y依据Z输出W异常时V）+ system_prompt.md + scenario.json | scenario-guide §4§5 |
| N3.7 门禁 | 步骤五要素齐/refs非空且registry可解析/facts步骤数与scenario-data一致/边界三组/材料清单 | scenario-guide §6 |
| N3.8 审阅确定 | present 人读版HTML → FDE逐能力核对 → 确认定稿 → 档案决策记录 | scenario-guide §7 |

### 环节4 · 目标Agent生成

| 节点 | 行为 | 落点 |
|---|---|---|
| N4.1 触发 | FDE 确认场景知识版本 | generate-guide |
| N4.2 复制模板 | assets/deliverables/agent-service/runtime/ → `04-目标Agent/agent-service/` | generate-guide §1 |
| N4.3 配置 | config.json（上游 base_url/model 来自工作区 .env；Key 不落盘） | generate-guide §1§2 |
| N4.4 知识写入 | 已确认的 system_prompt/facts 覆盖 knowledge/；scenario.json 随包 | generate-guide §1 |
| N4.5 密钥 | 生成 keys.json 主Key（secrets 生成）；上游Key只进 .env | generate-guide §2 |
| N4.6 提示词包 | prompt-pack/ 四件（平台无关） | generate-guide §1 |
| N4.7 冒烟 | 启动 → /healthz 200 → 无Key 401 → 带Key 200（结果记档案） | generate-guide §3 |
| N4.8 评测执行 | 构建 evals/golden-set.md（四类用例≥20条）→ 带Key逐条执行 → 通过率/失败用例记档案 | generate-guide §7.4 + specs/agent-service.md §3第8步 |
| N4.9 交付 | README（地址/Key/调用示例/评测集使用说明/停止方式）→ present → 档案置"已交付" | generate-guide §4§5 |

## 3. 支撑链路（各节点依赖的能力）

| 能力 | 提供方 | 使用节点 |
|---|---|---|
| 文件读写/搜索 | tool-fs、tool-fs-search | 全部 |
| 命令执行 | tool-pwsh（win）/tool-bash（非win） | N2.7 渲染、N4.7 冒烟、install |
| 行业资料搜集 | tool-web（web_search/web_fetch） | N1.8，来源强制标注 |
| Word 生成 | office-docx 技能 | N1.8 |
| Office 材料读取 | office 技能 | N2.2 |
| 渲染器 | scripts/render_report.py、scripts/render_scenario.py（内置Python） | N2.7、N3.5 |
| 结构化提问 | tool-ask-user | N1.5 |
| 交付呈现 | tool-present | 各环节末 |
| 上游 LLM | 工作区 .env（GLM）→ 服务包 config.json | N4.3 |
| 状态记录 | todo（会话内）+ 00-项目档案（跨会话持久） | 全部 |

## 4. 档案存档点（这些动作发生时必须更新 00-项目档案.md）

| 触发动作 | 档案更新 |
|---|---|
| 启动且档案不存在 | 全量建档 |
| N1.7 方向确定 | 决策记录 + 变更记录 |
| N2.4 纪要定稿 | 决策记录（纪要定稿→决策记录）+ 变更记录 |
| 任一产物新版本 | 变更记录 + 环节状态表版本列 |
| N2.8 缺口结论 | 信息缺口节 |
| N3.8/N1.7 用户确认 | 决策记录 |
| N4.7 冒烟结果 | 变更记录（通过/失败及原因） |
| N4.8 评测结果 | 变更记录（通过率/失败用例/修复动作） |
| N4.9 交付 | 环节状态置"已交付" |

## 5. 迭代自检用法（改完行为后走一遍）

1. **链路核对**：本次改动涉及哪些节点？逐节点检查 SKILL/references 的落点是否同步改齐（对照 §2 节点表右列）。
2. **存档点核对**：新增/修改的行为是否需要新档案存档点？§4 表是否要补行。
3. **术语核对**：新文案是否与 docs/01 术语一致（"确定"非"冻结"、`<客户名>`前缀命名、机读固定名）。
4. **支撑核对**：新行为依赖的工具/技能在预设里挂了吗（bundle/cordis.patch.yml）？
5. **流程合规**：本次迭代是否走了 docs/03 六阶段（分类→方案→计划登记→自检→验证→收尾）？
6. **回归验证**：跑 §2 覆盖该节点的最小验证（渲染真跑/冒烟三项/重装后新会话检查）。
7. **编队核对**：涉及子Agent派单的行为变更，核对 crew-guide 协议是否被遵守（工单七件套/白名单/返回格式）。

**十问快查**（每次发布前逐条答"是"）：
① 入口层两个入口行为一致？② 环节1同回合工具提问？③ 反问最多两轮？④ 行业包每条有来源？⑤ Word全文等线且七章齐？⑥ 材料名带客户名前缀、机读文件名未变（data.json 为 v3 八域契约、scenario-data.json 为场景权威源）？⑦ 门禁清单在对应环节真实存在（环节2含纪要生成留痕+覆盖映射三态+文档资产登记；环节3含步骤五要素+refs非空挂靠+facts一致）？⑧ 档案存档点全覆盖？⑨ 密钥零泄漏（grep .env 外无Key）？⑩ SKILL.md ≤8000字符？⑪ **全库一致性四步过**（旧术语grep/路径glob/四处对齐docs·00愿景·01架构图·04手册·05链路/台账路径验证）——凡涉及术语·流程·产物名·入口表述变更必答？