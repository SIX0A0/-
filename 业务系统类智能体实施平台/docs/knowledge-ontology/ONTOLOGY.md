# ONTOLOGY · 知识本体库索引（层1）

> 本文件是知识工程实施Agent**知识本体库**的权威索引。本体库 = 赋予实施Agent"会做知识工程"能力的**业务知识**（方法/规则/规范三类，纯md，用户可编辑），**与技能引擎分离**：只改本体库即完成Agent能力更新，技能不动。
> 位置：`docs/knowledge-ontology/`（平台工作区内；技能按此路径调用，工作区缺失本体库时技能会提示回平台）。
> **不在本体库的**：Agent底层逻辑（自我迭代SOP ke-iteration、编队协议 crew-guide、施工规范 docs/03、渲染器、模板资产）= 平台层，管理员维护，FDE与客户不可见。
> 权威定义：docs/01 §2 三层知识架构。一致性：本文件 ↔ docs/01 §2 ↔ 实际文件，不一致以实际文件为准回改。

## §1 知识类型学（三类业务知识）

| 类型 | 回答什么问题 | 位置 | 修订通道 |
|---|---|---|---|
| **方法知识** | 怎么干活（流程、框架、步骤） | methods/ | B类（docs/03） |
| **规则知识** | 怎么算对（判定标准、编号体系、门禁、红线） | rules/rules.md（横切收编）+方法文件内规则节 | 横切直接改本库；环节内B类，升门禁A类 |
| **规范知识** | 产物长什么样（结构、排版、样式、数据契约） | specs/ | D类（快速通道） |

模板/样式/runtime 等非md资产在技能 `assets/deliverables/<单元>/`，由对应 spec.md 规范约束（改资产=D类）。

## §2 本体清单（类型 × 环节 × 文件）

### 方法知识（methods/）

| 文件 | 环节 | 内容要点 |
|---|---|---|
| survey-method.md | 1 | 调研前准备、§1.1A两层推导框架（通用方法论层X/Y/IOCT+行业上下文层查survey-contexts注册表）、痛点分类法、访谈对象矩阵、现场技巧、报告骨架九节按所选域模型实例化（§6）、§7标准速览（工业专属内容母本登记至survey-contexts/） |
| survey-questions.md | 1 | 分行业题库（离散/流程）、系统痛点速查、30分钟快速筛选15问 |
| survey-contexts/ | 1 | 行业调研上下文包注册目录（环节1可插拔叠加：\_registry.md 为索引，industrial-manufacturing.md 工业包=4M1E六层推导/预研清单/题库/术语指针），通用方法论层见 survey-method.md §1.1A |
| summary-guide.md | 2 | 纪要先行：五问提炼归位R1-R5、三态标记、矛盾/缺口清单、两档输入形态 |
| deconstruct-guide.md | 2 | 解构流程操作：纪要接线、通用横切规则（证据溯源/编号体系/脱敏）、渲染命令、门禁、审阅迭代；八域定义与逐域抽取规则指针→knowledge-models/ |
| knowledge-models/ | 2 | 行业知识解构标准体系：域划分标准+域内解读标准两层（domain-standards-index.md 行业索引；industrial-manufacturing/domain-model.md 域划分标准；domain-interpretation/ 八件域内解读标准），工业制造业首发 |
| scenario-guide.md | 3 | 场景分解树（能力→任务流→步骤五要素）、知识挂靠规则、四模式任务流骨架、facts转写规则 |
| generate-guide.md | 4 | 生成步骤、编队派单、交付与验收清单、迭代入口 |

### 规则知识（rules/rules.md）

| 收编项 | 内容 |
|---|---|
| 横切规则×5 | 命名规则/密钥红线/标准引用/规则外溢协商/渲染器行为约定（全文收编，唯一权威源） |
| 环节规则索引×10 | 痛点六分类/覆盖三态/编号体系/步骤五要素与挂靠/四模式骨架/facts一致门禁/冒烟三项/每对象≥3问/纪要自动提炼直通解构（无确认门，唯一确认=知识报告HTML；权威源=docs/01 环节2 v1.7）/评测集门禁（≥20条四类用例） |

### 规范知识（specs/）

| 文件 | 环节 | 约束的交付物 |
|---|---|---|
| survey-plan.md | 1 | 调研计划-vN.docx（七章结构+全文等线排版） |
| industry-brief.md | 1 | 行业预研-vN.md（七节+来源标注） |
| survey-minutes.md | 2 | 调研纪要-vN.md（五问归位+三态） |
| knowledge-report.md | 2 | data.json（v3八域契约）+ 知识报告-vN.html（八域+呈现规范§17） |
| scenario-data.md | 3 | scenario-data.json 数据契约（切片/五要素/挂靠语法/渲染器行为） |
| scenario-pack.md | 3 | 场景知识人读HTML + facts + system_prompt + scenario.json |
| agent-service.md | 4 | agent-service/ 服务包 + prompt-pack/（结构/密钥红线/冒烟验收） |
| capability-patterns/ | 3/4 | 方向规范注册目录（可插拔）：\_registry.md 为唯一注册索引，已注册方向以该表为准 |

### 资产模板（技能内，由上表spec规范约束）

| 文件 | 环节 | 用途 |
|---|---|---|
| assets/deliverables/knowledge-report/template.html + styles/*.css | 2 | 知识报告模板与多套样式（--style） |
| assets/deliverables/scenario-pack/template.html | 3 | 场景知识人读版模板 |
| assets/deliverables/survey-minutes/template.md | 2 | 调研纪要模板 |
| assets/deliverables/agent-service/runtime/ | 4 | FastAPI运行时模板（9件，含evals/golden-set.md评测集骨架） |
| assets/_preview-*.html | — | 效果演示稿（非模板，保留作视觉基准） |

## §3 演化机制

1. 新知识产生（项目复盘/规则沉淀/新样式/新模板）→ 按§1类型归位 → 对应修订通道 → **必须同步登记本文件§2行**。
2. 类型变更 → 本文件行迁移 + 对应文档同步。
3. 本文件自身修订走 B 类（它不定义流程，只盘点知识）。
4. 一致性：docs/01 §2 ↔ 本文件 ↔ 实际文件，不一致以实际文件为准回改。

## 修订记录

| 日期 | 版本 | 说明 |
|---|---|---|
| 2026-11-24 | v1.0 | 初版：六类型学、四环节×类型矩阵、演化机制（docs/01 v1.7 三层知识架构） |
| 2026-11-24 | v2.0 | 本体与引擎分离：本体库迁 docs/knowledge-ontology/（methods/rules/specs 纯md）；类型学收敛三类业务知识（协议知识归平台层）；契约知识并入规范类（scenario-data独立成specs/scenario-data.md）；rules.md 横切规则收编（docs/01 v1.8） |
| 2026-11-25 | v2.1 | 方法知识节登记 knowledge-models/（行业知识解构标准体系：域划分标准+域内解读标准，工业制造业首发，docs/01 v1.9）；deconstruct-guide 指针化，行描述同步 |
