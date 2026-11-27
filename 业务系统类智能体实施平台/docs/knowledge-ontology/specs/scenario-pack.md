# 场景知识包（人读版 + 机读三件套）交付物规范

| 头部项 | 内容 |
|---|---|
| 所属交付物 | 环节3交付物五件：`03-场景知识/` 下 scenario-data.json（唯一权威源）、人读版 HTML（render_scenario.py 渲染）、facts.md、system_prompt.md、scenario.json |
| 引用方 | 环节3流程方法论 methods/scenario-guide.md（分解树/知识挂靠/四模式骨架/衔接/审阅确定均以该 guide 为准，guide 保留不迁，本 spec 只收产物格式） |
| 说明 | 本规范自 scenario-guide.md §0 产物链、§4/§5 机读三件套规则、§6 门禁拆分独立（交付物规范解耦，方案 docs/01 §6.5）；内容逐字保留 |

## 修订表

| 日期 | 版本 | 说明 |
|---|---|---|
| 2026-11-20 | v2.0 | 内容初版（原 scenario-guide.md §0/§4/§5/§6，随 guide v2.0 场景分解树+知识挂靠改版） |
| 2026-11-24 | v2.1 | 产物格式拆分为独立规范迁入 references/deliverables/scenario-pack/ |

---

## 1. 人读版结构与权威源（原 guide §0）

产物链（顺序不可倒，产物五件）：

```
scenario-data.json（唯一权威源，契约 specs/scenario-data.md（本体库内路径））
  → python scripts/render_scenario.py --data … --out <客户名>场景知识-人读-vN.html
  → 转写 facts.md → system_prompt.md → scenario.json（供环节4）
```

人读HTML=机读数据的渲染（同源生成，不存在两版对不上的问题）：要改，改 scenario-data 后重渲染重转写并升版本。

## 2. 机读三件套（原 guide §4/§5）

### 2.1 facts.md 转写规则

从 scenario-data 逐步骤转指令化文本，**转写后步骤数必须与 scenario-data 一致（门禁项）**。facts 容器仍为六节：业务背景 / 标准作业步骤 / 判断规则 / 数据口径 / 边界与禁区 / 异常处理。

- `## 标准作业步骤` 下每能力一节（`### C1 批次质量对比分析`），节内逐步骤；
- 每步一句式：**「输入X后，执行Y，依据Z，输出W，异常时V」**——X/Y/Z/W/V 取步骤五要素原文压缩，不改写口径与数值；
- registry 对象摘要按性质归入 `## 判断规则` / `## 数据口径`（保留环节2编号便于追溯）；
- boundaries 三组转 `## 边界与禁区`（refuse）与 `## 异常处理`（fallback/human）。

### 2.2 system_prompt.md 规则

骨架不变：角色/使命/用户/行为规则（编号列表）/输出规范/边界。硬性要求：
- 行为规则逐条可判定（不带"尽量/酌情"），每条能在 facts 找到支撑；
- 拒答话术写死（引用 boundaries 的 refuse 组原文）；
- 无依据兜底话术写死（fallback 组），需人工确认项写明（human 组）；
- 不出现模糊表述与未登记的知识来源。

### 2.3 scenario.json

`{"name","mode","version","agent_name","capabilities[]","boundaries[]","sources":["03-场景知识/scenario-data.json vN"],"owner_fde","confirmed_at"}`，capabilities 与 scenario-data 一致。

## 3. 门禁自检清单（全过才进审阅）（原 guide §6）

- [ ] 每能力有任务流（steps 非空），步骤五要素齐全，no 连续
- [ ] refs 全部非空且 id 在 knowledge_registry 可解析（渲染器孤儿告警0条）
- [ ] knowledge_registry.source 全部指向环节2真实对象；挂靠失败项已列信息缺口
- [ ] 渲染 exit 0；facts 步骤数与 scenario-data 一致；走查 path 全部可解析
- [ ] 边界三组（refuse/fallback/human）齐且有条目；材料清单每条 name/purpose/status 齐
- [ ] system_prompt 无模糊表述，边界与 scenario-data 逐条一致
