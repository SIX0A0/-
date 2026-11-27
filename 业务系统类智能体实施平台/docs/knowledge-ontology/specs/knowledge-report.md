# knowledge-engineering · 知识报告数据契约 v3（八域知识模型 · data.json）

| 头部项 | 内容 |
|---|---|
| 所属交付物 | 环节2交付物：`02-业务知识/data.json`（八域知识模型）+ 渲染产物 `<客户名>知识报告-vN.html`（单文件离线报告）；模板与样式见同目录 template.html 与 styles/ |
| 引用方 | 环节2流程方法论 methods/deconstruct-guide.md（业务知识解构按本契约产出 data.json）；渲染器 scripts/render_report.py 按本契约实现校验与渲染 |
| 说明 | 本规范自 assets/report-data-schema.md 全文迁入独立（交付物规范解耦，方案 docs/01 §6.5）；除头部/修订表/失效路径同步/§17 节名外内容逐字保留 |

## 修订表

| 日期 | 版本 | 说明 |
|---|---|---|
| — | v3 | 八域知识模型契约确立（原 assets/report-data-schema.md，原文件无修订记录） |
| 2026-11-24 | v3.1 | 交付物规范解耦：全文迁入 references/specs/knowledge-report.md；模板随迁为同目录 template.html，样式基准 styles/default.css，渲染器新增 --style 多样式注入 |
| 2026-11-27 | v1.4 | 领域适配：本表标注为工业制造业域模型的契约实例，域集合权威源改指 methods/knowledge-models/domain-standards-index.md；新增 meta.domains 可选字段（渲染器数据驱动域集合，缺省回落工业八域）；模板 DOMAINS 数据驱动化（buildDomains） |

---

本契约约定环节2 `data.json` 的八域对象模型：每域的数据切片名、对象字段、枚举与编号体系。渲染链路：

```
data.json（v3 八域） + assets/deliverables/knowledge-report/template.html
        │
        ▼  scripts/render_report.py（纯标准库）
   单文件离线 HTML 报告（八域分章，内网可直接双击打开）
```

渲染器行为约定：

- **强制校验**：仅 `meta.project` 与 `meta.company`（非空字符串），缺失时报错并以非零退出；
- **防御式渲染**：其余任何切片/字段缺失、为空或类型不符时，对应章节显示"暂无数据"空态提示，页面不报 JS 错误（分块渲染，单块失败只降级该块并显示错误条，不拖垮整页）；
- **v1 兼容**：数据含旧版八类实体字段（`profile`/`roles` 等）而无八域切片时，渲染器打印兼容提示并正常渲染，新域显示空态（映射见 §13）；
- **防注入**：JSON 嵌入模板前 `</` 转义为 `<\/`、`<!--` 转义为 `\u003c!--`，避免载荷提前闭合 script 标签。

---

## 1. 八域总览（顶层结构）

> **领域适配说明（v1.4）**：本表为**工业制造业域模型的契约实例**；域集合权威源 = methods/knowledge-models/domain-standards-index.md（查行业→选域模型）。通用骨架（全景/价值对象/价值创造/生产要素/支撑/诊断/度量/沉淀）跨行业不变，非工业行业按其域模型映射切片，切片名可不同但结构角色一致。`meta.domains[]`（新增可选字段，见 §2）用于渲染器数据驱动域集合，缺省回落工业八域。

数据按知识本体分八个域，一个域对应知识报告一个章节；切片名即 `data.json` 顶层键名。

| 域 | 章节 | 装什么 | data.json 切片 |
|---|---|---|---|
| 0 全景 | PANORAMA | 关键发现 / 痛点热力 / 核心指标卡 / 企业画像 | `findings` `categories` `pains` `metrics` `overviewExtra` |
| 1 产品 | PRODUCT | 产品卡：规格档 / 质量特性 / 客户 / 判定标准 / 关联文档 | `products` |
| 2 工艺 | PROCESS | 工序泳道 / 参数窗口 / 关键控制点 | `lanes` `processParams` `processNote` `processNotes` |
| 3 资产 | ASSET | 设备台账 / 人员角色 / 物料管理 | `devices` `roles` `materials` |
| 4 业务系统与数据 | SYSTEM | 系统卡 / 接口与数据流 / 数据覆盖矩阵 | `systems` `dataflows` `interfaceNote` `coverage` |
| 5 问题与机会 | ISSUES | 痛点→需求连线 / 根因假设 / 两清单 | `pains` `demands` `hypotheses` `hypoNote` |
| 6 指标基线 | METRICS | 口径 / 现状 / 基线 / 目标 / 责任人 / 趋势 | `metricTable` `metricNote` |
| 7 经验与知识资产 | KNOWLEDGE | 规则卡 / 案例卡 / 文档资产登记 | `rules` `ruleNote` `cases` `caseNote` `docs` `docNote` |
| 横切 | 各域章末 | 各域"关联文档"引用位 | `domainDocs`（键为域号字符串 `"0"`–`"7"`） |
| 横切 | 页脚 | 生成信息 / 资料来源 | `footer` |

> 必填性分两档：**渲染器强制**（`meta.project`/`meta.company`，不过则渲染失败）与**报告合格线**（缺失只显示空态，但报告价值大打折扣）。给 FDE 生成 `data.json` 时按八域全部填写；某域确无内容就省略切片，渲染为空态。

## 2. meta —— 元信息

| 字段 | 类型 | 必填 | 规范 |
|---|---|---|---|
| `project` | string | ✅ 强制 | 项目名，如"华东区工业数字化知识工程调研" |
| `company` | string | ✅ 强制 | 企业全称，页面主标题与标签页标题 |
| `title` | string | 建议 | 报告名，默认"知识报告"，如"业务知识盘点报告" |
| `subtitle` | string | 建议 | 副标题一句话 |
| `reportType` | string | 建议 | 眉头小字，默认"业务知识盘点" |
| `industry` | string | 建议 | 行业，如"汽车零部件制造" |
| `version` | string | 建议 | `v1`、`v1.2` 递增 |
| `date` | string | 建议 | `YYYY-MM-DD` |
| `scale` | string | 建议 | 规模一句话，如"2 条产线 · 约 280 人" |
| `generator` | string | 建议 | 固定填 `"knowledge-engineering"` |
| `domains` | array | 可选 | 域集合（数据驱动章节结构）：元素 `{no, name, idx, sub}`——`no` 域号、`name` 域名（章节标题）、`idx` 域标识、`sub` 章节副题；id 由模板自动生成 `dom-<idx小写>`。缺省时渲染器用内置工业八域（见 §1） |

## 3. 域0 全景

**`findings[]`** —— 关键发现（3–6 条结构性结论，放归纳不放事实复述）：

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `level` | string | ✅ | `高` / `中` / `低`，圆点着色 |
| `title` | string | ✅ | ≤20 字结论式标题 |
| `desc` | string | ✅ | 一到两句展开，注明依据（如"痛点清单分布 + 收成率台账"） |

**`categories[]`** —— 可省略（模板按六分类默认着色）：

| 字段 | 类型 | 说明 |
|---|---|---|
| `key` | string | 六分类之一（效率/质量/成本/协同/数据/管理） |
| `color` | string | `blue`/`green`/`orange`/`purple`/`cyan`/`gray` |

**`metrics[]`** —— 核心指标卡（企业最关心的 3–4 个顶层指标）：

| 字段 | 类型 | 说明 |
|---|---|---|
| `name` | string | 指标名 |
| `value` | string | 当前值文本 |
| `unit` | string | 单位，紧跟数值小字 |
| `delta` | string | 变化徽标文本，如"↓ 6pp"；`deltaTone`=`bad` 时红底 |
| `deltaTone` | string | `bad` / 其他（中性） |
| `series` | number[] | 近期序列（≥2 个数字渲染趋势线），如近 12 期月度值 |
| `baseline` / `target` | string | 基线 / 目标，注明口径期限 |
| `desc` | string | 口径说明一句 |

**`overviewExtra[]`** —— 背景折叠块（企业画像、洞察依据等）：`title`（块名）、`count`（右上徽标）、`blocks[]`（`type` 取 `p`段落(text) / `h`小标题(text) / `list`(items[]) / `kv`(rows[[k,v]]) / `table`(head[],rows[][])）。

## 4. 域1 产品 —— `products[]`

| 字段 | 类型 | 说明 |
|---|---|---|
| `name` | string | 产品/产品线名 |
| `code` | string | 型号/系列代号徽标 |
| `status` | string | 状态文本，如"量产"/"认证在审" |
| `statusTone` | string | `ok`/`info`/`warn`/`bad`/`na` |
| `tiers[]` | object | 规格档：`tol`（档位，如"±1%"）+ `basis`（编码依据，如"E96"） |
| `qualities[]` | string[] | 质量特性（范围/限值/判定依据） |
| `customers[]` | string[] | 客户群 |
| `standards` | string | 判定标准（标准号或文件名） |
| `docs[]` | object | 关联文档：`name` + `status`（现状四档见 §11） |
| `notes` | string | 产能/占比等备注 |

## 5. 域2 工艺

**`lanes[]`** —— 工序泳道（渲染流程-痛点泳道图）：

| 字段 | 类型 | 说明 |
|---|---|---|
| `name` | string | 工序名，一道工序一条泳道 |
| `steps[]` | object | 3–8 步：`name` 步骤名、`actor` 执行角色（写岗位）、`system` 承载系统、`pains[]` 关联 P 编号数组 |

> `system` 线下环节如实写 `纸质单据` / `线下作业` / `口头确认` / `机台面板`，不硬造系统名。

**`processParams[]`** —— 工序参数窗口表：

| 字段 | 类型 | 说明 |
|---|---|---|
| `lane` | string | 所属工序 |
| `param` | string | 参数项（含测量手段，如"浆料粘度（3# 转子）"） |
| `window` | string | 正常窗口，如"280–320 Pa·s" |
| `record` | string | **记录方式（如实）**，与域4覆盖矩阵互为印证 |
| `pain` | string | 关联的单个 P 编号 |

**`processNote`**（参数表上方说明一句）、**`processNotes`**（关键控制点：`title` + `items[]`）。

## 6. 域3 资产

**`devices[]`** —— 设备台账：

| 字段 | 类型 | 说明 |
|---|---|---|
| `name` / `spec` | string | 设备名 / 规格台数 |
| `iface` | string | 数据接口能力，分级：可导出 ＞ 本机存储 ＞ 无接口 |
| `tone` | string | `ok`（可导出）/ `info`（本机存储）/ `bad`（无接口） |
| `note` | string | 现状与影响，可带 P 编号 |

**`roles[]`** —— 人员角色：`role`（岗位，不写人名）、`qty`（人数）、`star`（boolean，核心经验持有者标 true，域7规则卡优先来源）、`note`。

**`materials[]`** —— 物料管理：`name`、`mgmt`（批次/寿命等管理方式）、`pains[]`、`note`。

## 7. 域4 业务系统与数据

**`systems[]`** —— 系统卡：`name`、`tag`（在用/无/规划中）、`tone`（`ok`/`info`/`warn`/`bad`/`na`）、`scope`（覆盖业务）、`capability`（接口能力一句）、`note`。

**`dataflows[]`** —— 接口与数据流清单：

| 字段 | 类型 | 说明 |
|---|---|---|
| `flow` | string | 源 → 目标，如"测试机数据库 → 质量月报" |
| `items` | string | 流动的数据项 |
| `way` | string | 搬运方式，如"U 盘导出 CSV → Excel 人工汇总" |
| `freq` | string | 频率 |
| `kind` | string | `自动` / `手工` |

**`interfaceNote`** —— **接口文档现状说明位**（固定渲染在接口表上方），如实写"尚未建立/已有但过期"等。

**`coverage`** —— 数据覆盖矩阵：

| 字段 | 类型 | 说明 |
|---|---|---|
| `note` | string | 表上方说明一句 |
| `rows[].lane` | string | 工序 |
| `rows[].param` | string | 参数项 |
| `rows[].method` | string | 当前方式（如实描述） |
| `rows[].status` | string | **三态枚举**：`auto` / `manual` / `none`（判定标准见 §14） |
| `rows[].meaning` | string | 对智能体的含义：auto→直接分析；manual→补录后可分析；none→经验规则起步 |

## 8. 域5 问题与机会

**`pains[]`** —— 痛点清单（核心切片，域0热力与域2泳道共用）：

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `id` | string | ✅ | `P`+数字，唯一连续 |
| `title` | string | ✅ | ≤20 字结论式标题 |
| `category` | string | ✅ | 六分类单选（枚举见 §10） |
| `level` | string | ✅ | `高` / `中` / `低` |
| `lane` | string | 建议 | 所属工序，与 `lanes[].name` 对齐 |
| `related[]` | string[] | 建议 | 关联载体/系统名 |
| `desc` | string | 建议 | 客观描述现状、频率、影响 |
| `evidence` | string | 强烈建议 | **调研原话或出处**（规范见 §14） |

**`demands[]`** —— 需求清单：`id`（D+数字）、`title`（动宾结构）、`from`（**P 编号数组**，如 `["P1","P4"]`；必须引用真实存在的痛点）、`priority`（`P0`/`P1`/`P2`）、`desc`。

**`hypotheses[]`** —— 根因假设卡：

| 字段 | 类型 | 说明 |
|---|---|---|
| `id` | string | `H`+数字 |
| `title` | string | 假设一句话（X 导致 Y） |
| `pains[]` | string[] | 关联 P 编号 |
| `verify` | string | **验证路径**：可执行的求证步骤（对比试验/交叉复测/数据分析） |
| `status` | string | `待验证` / `已验证` / `已排除`（验证进行中可写过渡态 `验证中`） |

**`hypoNote`**：卡组上方说明一句。

## 9. 域6 指标基线 —— `metricTable[]`

| 字段 | 类型 | 说明 |
|---|---|---|
| `name` | string | 指标名 |
| `def` | string | **口径**（分子/分母/统计范围写清） |
| `value` | string | 当前值 |
| `baseline` | string | 基线（注明口径/时间） |
| `target` | string | 目标（注明期限） |
| `cycle` | string | 统计周期 |
| `owner` | string | 责任部门/岗位 |
| `series` | number[] | 可选趋势序列（≥2 渲染迷你折线） |

**`metricNote`**：表上方口径来源说明。量化优先：材料中的数字必须进来，无数字的指标不硬造。

## 10. 域7 经验与知识资产

**`rules[]`** —— 规则卡（三段式 信号→推断→动作）：

| 字段 | 类型 | 说明 |
|---|---|---|
| `id` | string | `R`+数字 |
| `pains[]` | string[] | 关联 P 编号 |
| `signal` | string | **信号**：什么现象/数值触发（可观测、可判定） |
| `infer` | string | **推断**：意味着什么 |
| `action` | string | **动作**：该做什么（具体到可执行） |
| `source` | string | 来源岗位+访谈编号，如"资深工艺员 · 访谈 I-02" |

**`cases[]`** —— 案例卡（五元组 现象→怀疑→验证→根因→处置）：`id`（C+数字）、`title`、`when`（时间+出处，如"2026-08 · 工单 QX-2608-17"）、`steps`（**五对数组** `["现象","…"],["怀疑","…"],["验证","…"],["根因","…"],["处置","…"]`，根因/处置可带 P 编号）。

**`docs[]`** —— 文档资产登记表（全部调研材料，一份不落）：

| 字段 | 类型 | 说明 |
|---|---|---|
| `name` | string | 文档名 |
| `type` | string | 类型，建议取：制度文档 / 记录表单 / 技术文档 / 标准文献 / 质量档案 / 统计报表 / 台账 / 其他 |
| `domain` | string | 所属域（0全景–7经验与知识资产中文名） |
| `status` | string | 现状四档：`已收集` / `已拍照` / `待收集` / `待建立`（另有 `缺失待建` 表示确认缺失需新建） |

**`ruleNote` / `caseNote` / `docNote`**：各卡组上方说明一句。

## 11. 枚举汇总

| 枚举 | 取值 |
|---|---|
| 痛点六分类 `category` | `效率` / `质量` / `成本` / `协同` / `数据` / `管理`（单选，跨类拆条） |
| 等级 `level` | `高`（影响交付/合规/安全，或高频无绕行）/ `中`（有绕行但代价明显）/ `低`（偶发或局部） |
| 覆盖三态 `coverage.rows[].status` | `auto`（系统直采）/ `manual`（人工记录）/ `none`（无记录） |
| 假设状态 `hypotheses[].status` | `待验证` / `已验证` / `已排除`（过渡态 `验证中`） |
| 优先级 `priority` | `P0` / `P1` / `P2` |
| 数据流性质 `kind` | `自动` / `手工` |
| 语义色 `tone`/`statusTone`/`deltaTone` | `ok` / `info` / `warn` / `bad` / `na`（delta 用 `bad`/中性） |
| 文档现状 `docs[].status` | `已收集` / `已拍照` / `待收集` / `待建立` / `缺失待建` |
| 文档类型 `docs[].type` | 建议值：制度文档 / 记录表单 / 技术文档 / 标准文献 / 质量档案 / 统计报表 / 台账 / 其他 |

## 12. 编号体系与横切引用

| 前缀 | 对象 | 规则 |
|---|---|---|
| `P1…Pn` | 痛点 | 全报告唯一、连续；域0热力/域2泳道/域5连线/域7卡组均以编号回溯 |
| `D1…Dn` | 需求 | 唯一、连续；`from` 必须引用存在的 P 编号 |
| `H1…Hn` | 根因假设 | 唯一、连续；已验证的转入域7沉淀为规则卡/案例卡 |
| `R1…Rn` | 规则卡 | 唯一、连续；`pains` 关联 P 编号 |
| `C1…Cn` | 案例卡 | 唯一、连续；根因/处置步骤可带 P 编号 |

**`domainDocs`** —— 各域"关联文档"引用位（横切）：对象键为域号字符串 `"0"`–`"7"`，值为 `{name, status?}[]`；渲染在各域章末"关联文档"卡片。示例：

```json
"domainDocs": {
  "1": [{ "name": "判定标准 GB/T 5729", "status": "已收集" }],
  "4": [{ "name": "系统接口文档", "status": "缺失待建" }]
}
```

**`footer`**：`generatedBy`（生成信息）、`sources`（资料来源）、`fine`（模板说明，可省略走默认）。

## 13. v1 旧格式兼容（八类实体 → 八域映射）

data.json 仅含 v1 字段（`profile`/`roles`/`processes`/`pains`/`demands`/`metrics`/`insights`）时，渲染器打印兼容提示并**正常渲染**；缺新切片的域显示空态，不报错。

| v1 字段 | 去向（v3 域） | 兼容行为 |
|---|---|---|
| `profile` | 域0 `overviewExtra` / 域4 `systems` | 结构不同，不自动映射 → 空态 |
| `roles` | 域3 `roles` | 字段不同（v1 为 name/duty/pains）→ 空态 |
| `processes` | 域2 `lanes` | 结构不同（steps 无 pains 数组）→ 空态 |
| `pains` | 域5 `pains` | **直接渲染**；缺 `lane` 显示"—" |
| `demands` | 域5 `demands` | **直接渲染**；`from` 旧字符串格式（"痛点P1与痛点P5"）自动提取 P 编号 |
| `metrics` | 域0 核心指标卡 | **直接渲染**；缺 `series` 只显示文本 |
| `insights` | 域0 `findings` | 不自动映射 → 空态 |

> 兼容模式仅为过渡：新项目一律按 v3 八域产出；升级旧项目时按上表人工搬移并补齐新字段。

## 14. LLM 填写规范（硬性要求）

1. **evidence 保留原话**：优先访谈原话加引号并注明岗位与访谈编号（`"……"—— 印刷班组长 · 访谈 I-03`）；无原话时写可查出处（会议纪要/报表截图+日期）；**禁止虚构、禁止改写语气、禁止把推断写进 evidence**（推断放 findings/hypotheses）。
2. **coverage 三态判定标准**：`auto`=系统直采（传感器/设备数据库/系统接口自动落库，全程无人参与）；`manual`=人工录入（人工抄表、录电子表格、纸质单据等有载体但靠人）；`none`=无记录（既无系统采集也无人工载体，口头或凭习惯）。判定依据写进 `method`，对智能体的含义写进 `meaning`。
3. **文档登记规则**：每份调研材料在域7 `docs` 登记一条（名称/类型/所属域/现状）；现状判定——已收集=原件归档 02-业务知识；已拍照=仅影像件；待收集=已知存在未取得；待建立/缺失待建=企业没有需新建（如接口文档）。各域关键对象用 `domainDocs` 引用，与 `docs` 名称一致。

## 15. 生成后自检清单

- [ ] `meta.project`、`meta.company` 存在且非空（渲染硬校验）
- [ ] 八域逐域检查：有内容或确认留空（渲染空态），无静默跳过
- [ ] `P*`/`D*`/`H*`/`R*`/`C*` 编号各自连续且唯一；跨章节引用的编号都真实存在
- [ ] `pains[].category` 全在六分类内；`level` 全在 高/中/低
- [ ] `demands[].from` 为 P 编号数组且引用存在；`hypotheses[].pains`、`rules[].pains` 同
- [ ] `coverage.rows[].status` 三态判定有依据，与 `processParams[].record` 互证无矛盾
- [ ] 调研材料在 `docs` 全量登记；`domainDocs` 引用与 `docs` 名称一致
- [ ] 每条高等级痛点有 evidence 原话；H* 有验证路径与状态；R* 三段齐全；C* 五元组齐全
- [ ] `metricTable` 口径/基线/目标/责任人齐全；无数字不硬造
- [ ] 全文无真实人名（岗位化脱敏）

## 16. 渲染命令

```bash
python scripts/render_report.py --data <项目>/02-业务知识/data.json --out <项目>/02-业务知识/<客户名>知识报告-v1.html
# --template 可省略，默认取 assets/deliverables/knowledge-report/template.html（八域正式模板）
# --style 可省略，默认 default（即模板内置样式）；非 default 读取同单元 styles/<名称>.css 以覆盖规则注入
```

## 17. 呈现规范

> 模板的呈现细节以本节为准。**改呈现必先改本节，再改 `assets/deliverables/knowledge-report/template.html`**，保持契约与模板一致。

### 17.1 字体

- 全局唯一字体栈：`"等线","DengXian","Microsoft YaHei","PingFang SC",sans-serif`，定义在 body，所有元素继承（模板内不允许出现其他 font-family，SVG 文本用 `inherit`）；
- 等线自带拉丁字形，中英文统一等线，不引入等宽/衬线字体；标题只加粗不换字体。

### 17.2 版宽与自适应

- 内容容器 `.ke-wrap`：`max-width:1680px; margin:0 auto; padding-inline:clamp(16px,3vw,48px)`——全屏时留白明显减少但保留呼吸边距；
- 断点四级：**≥1600 宽版**（网格多列，版宽封顶 1680px）/ **1024–1600 标准** / **<1024 单栏堆叠**（主卡片网格单列，目录收起为抽屉）/ **<720 移动简化**（边距收紧、标题与数值字号下调、回顶部按钮贴近右下角）；
- 卡片网格统一 `repeat(auto-fit, minmax(280px, 1fr))` 自适应列数（痛点热力格保持六分类 3×2 例外）；
- 所有表格包在 `.ke-scroll` 横向滚动容器（`overflow-x:auto`）内，表格 `min-width`（通用 640px / 键值表 420px），窄容器内滑动，不再挤爆容器。

### 17.3 长文本策略

- 标签/胶囊（状态 chips、痛点标签、规格档、文档胶囊等）：`white-space:nowrap; overflow:hidden; text-overflow:ellipsis` + `max-width` 限宽，超长文本由渲染器挂 `title`，悬停看全文；
- 表格长文本单元格（`.ke-td-strong` / `.ke-td-mean`）：max-width + ellipsis + `title`；**重要证据（evidence）例外**——引用块完整换行展示，永不截断；
- 正文全局 `overflow-wrap:anywhere; word-break:break-word`，长串编号/URL 强制断行；
- 泳道图/连线图 SVG 保持域内横向滚动（`.ke-scroll`），容器宽度跟随内容区。

### 17.4 导航工具

- **左侧固定目录树**：桌面端（≥1024）`position:fixed` 常驻左侧约 220px，内容区相应右移；两级结构——八域章节 + 域内小节锚点；滚动时 IntersectionObserver 高亮当前域（加粗 + 主题色 + 左侧指示条，其余淡化）；点击平滑滚动到锚点；
- **顶部阅读进度条**：页面顶部 fixed 3px 高，宽度 = 滚动百分比，主题色；
- **回顶部按钮**：右下角浮动圆钮，滚动超过一屏才出现；
- **窄屏（<1024）**：目录默认收起，左上角"目录"按钮开合（抽屉式 + 半透明遮罩），点击目录项后自动收起；进度条保留；
- **降级安全**：目录本体是纯锚点列表；高亮/进度条/回顶部/抽屉各自独立初始化，任一失败只失去对应交互；JS 关闭或 JS 失败时目录/进度条/回顶部整体不出现；IntersectionObserver 缺失时仅滚动高亮降级，目录/进度条/回顶部仍正常出现，不阻塞正文渲染；
- **打印**：目录/目录按钮/进度条/回顶部/遮罩全部隐藏，折叠展开，正文全宽。

### 17.5 维护说明

修改呈现（字体/版宽/断点/长文本/导航）时，**必须先更新本节，再同步修改 `assets/deliverables/knowledge-report/template.html`**；两处不一致视为契约违规。

---

> 本文件即知识报告交付物的唯一规范；多套样式见 styles/。
