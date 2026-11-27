# 环节3 · 场景知识构建规范（v2.0：场景分解树+知识挂靠）

把环节2的八域业务知识收敛为"某个具体智能体场景"的可执行知识。**scenario-data.json 是唯一权威源**：人读HTML是它的渲染，facts/system_prompt/scenario.json 是它的转写——改知识只改 scenario-data，重渲染重转写，天然一致。

## 修订记录

| 日期 | 版本 | 说明 |
|---|---|---|
| 2026-11-19 | v1.0 | 初版 |
| 2026-11-20 | v2.0 | 场景分解树+知识挂靠（docs/01 v1.5）：scenario-data.json 权威源、人读版改HTML（render_scenario.py）、四模式任务流骨架、facts 转写句式、门禁重写 |
| 2026-11-24 | v2.1 | §4/§5 格式容器细节改指 deliverables/scenario-pack 契约（交付物解耦，消除双源）；契约路径更新 |

## §0 产物与权威源

产物链（顺序不可倒，产物五件）：

```
scenario-data.json（唯一权威源，契约 specs/scenario-data.md（本体库内路径））
  → python scripts/render_scenario.py --data … --out <客户名>场景知识-人读-vN.html
  → 转写 facts.md → system_prompt.md → scenario.json（供环节4）
```

人读HTML=机读数据的渲染（同源生成，不存在两版对不上的问题）：要改，改 scenario-data 后重渲染重转写并升版本。

## §1 分解树与知识挂靠

先与FDE一次问清四件事（不挤牙膏）：①场景名称与一句话目标 ②首要用户岗位+典型问题3例 ③成功标准 ④明确不做什么（边界）。

场景分解树：**场景 → 能力（5-8个，编号C1…Cn）→ 任务流（每个能力必须展开成步骤）→ 步骤五要素**：

```
工艺质量分析助手
├─ C1 批次质量对比分析（analysis）
│   └─ 1取数聚合[refs:C-测试,M1] → 2基线对比[M1] → 3规则归因[R1-R4] → …
├─ C2 根因假设验证引导（analysis） …
└─ C4 质检标准问答（qa） …
```

| 要素 | 字段 | 要求 |
|---|---|---|
| 输入 | input | 上一步输出或用户输入，可承接 |
| 动作 | action | 具体到可执行（§2动词表），不写"处理数据"式空话 |
| 知识依据 | refs | **knowledge_registry 的 id 数组，禁止空** |
| 输出 | output | 下一步可承接的产物名 |
| 异常分支 | fallback | 知识/数据缺失时怎么办，必填 |

知识挂靠规则（强制）：
1. refs 必须非空，且每个 id 必须存在于 knowledge_registry——空=孤儿步骤=门禁不过；内置能力步（如意图识别）也挂靠承载其判定口径的对象（输出规范/判定标准）；
2. registry.source 必须指向环节2真实对象（如"02-业务知识/data.json 覆盖矩阵"）；挂靠不到=信息缺口，登记项目档案回调研，不得编造注册表条目；
3. registry id 沿用环节2编号（R1/M1/P1/H1…），避免与能力编号 C* 重名。

## §2 四模式任务流骨架

mode 四枚举：qa / analysis / report / guide。**骨架可裁剪（去掉不适用步）不可乱序（前后依赖固定）**；一个场景可含多模式能力，scenario.mode 填主模式。

| 模式 | 骨架 | 每步动作动词表 |
|---|---|---|
| 分析型 analysis | 取数→校验→计算→对比基线→归因→结论（6步） | 取数：查询/聚合/过滤/抽样；校验：核对口径/查完整性/去重；计算：统计/汇总/算差值/排序；对比基线：比阈值/标记异常/判临界；归因：按规则顺序排查/交叉核对/排除；结论：结构化输出/引用证据/给建议 |
| 问答型 qa | 意图识别→检索→带来源回答（3步） | 意图识别：分类/判范围/判超界；检索：按维度查知识条/列候选；回答：结论+原文引用+版本/拒答 |
| 报告型 report | 定范围→逐节取数→口径校验→输出（4步） | 定范围：圈章节/列取数清单；取数：按节查询/填模板；校验：对口径/对时间窗/标冲突；输出：生成文稿/标待签核项 |
| 操作引导型 guide | 识别任务→匹配步骤树→分步引导→异常兜底（4步） | 识别：判任务类型/问清上下文；匹配：对步骤树/选分支；引导：逐步下发/确认完成；兜底：转人工/记录卡点 |

## §3 与环节2的衔接

1. 读 `02-业务知识/data.json` 八域，列出场景可能用到的对象；
2. 为每能力挑支撑对象登记进 knowledge_registry（type 九枚举与八域映射见 schema §4：metric→域6、rule/case/doc→域7、coverage→域4、param→域2、standard→域1、pain/hypothesis→域5）；
3. 写步骤时把对象 id 填进 refs。挂靠不上=信息缺口：登记项目档案，回调研补齐后再写该步。

## §4 facts.md 转写规则

从 scenario-data 逐步骤转指令化文本，**转写后步骤数必须与 scenario-data 一致（门禁项）**。facts 容器仍为六节：业务背景 / 标准作业步骤 / 判断规则 / 数据口径 / 边界与禁区 / 异常处理（容器结构契约见 specs/scenario-data.md）。

- `## 标准作业步骤` 下每能力一节（`### C1 批次质量对比分析`），节内逐步骤；
- 每步一句式：**「输入X后，执行Y，依据Z，输出W，异常时V」**——X/Y/Z/W/V 取步骤五要素原文压缩，不改写口径与数值；
- registry 对象摘要按性质归入 `## 判断规则` / `## 数据口径`（保留环节2编号便于追溯）；
- boundaries 三组转 `## 边界与禁区`（refuse）与 `## 异常处理`（fallback/human）。

## §5 system_prompt.md 规则

骨架不变：角色/使命/用户/行为规则（编号列表）/输出规范/边界。硬性要求：
- 行为规则逐条可判定（不带"尽量/酌情"），每条能在 facts 找到支撑；
- 拒答话术写死（引用 boundaries 的 refuse 组原文）；
- 无依据兜底话术写死（fallback 组），需人工确认项写明（human 组）；
- 不出现模糊表述与未登记的知识来源。

scenario.json 字段清单见 specs/scenario-data.md，capabilities 与 scenario-data 一致。

## §6 门禁自检清单（全过才进审阅）

- [ ] 每能力有任务流（steps 非空），步骤五要素齐全，no 连续
- [ ] refs 全部非空且 id 在 knowledge_registry 可解析（渲染器孤儿告警0条）
- [ ] knowledge_registry.source 全部指向环节2真实对象；挂靠失败项已列信息缺口
- [ ] 渲染 exit 0；facts 步骤数与 scenario-data 一致；走查 path 全部可解析
- [ ] 边界三组（refuse/fallback/human）齐且有条目；材料清单每条 name/purpose/status 齐
- [ ] system_prompt 无模糊表述，边界与 scenario-data 逐条一致

## §7 审阅与确定

present 人读版HTML给FDE**逐能力核对任务流与挂靠**；懂研发的用户可加审 scenario-data.json / facts.md。FDE确认后版本定稿，项目档案「决策记录」登记"场景知识vN已确认"。确认后再改任何一份：改 scenario-data → 重渲染重转写 → 版本+1 → 重新确认。
