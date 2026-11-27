# knowledge-engineering · 场景知识数据契约 v1（scenario-data.json）

本契约约定环节3 `scenario-data.json` 的对象模型：切片、字段、枚举与挂靠引用语法。它是场景知识的**唯一权威源**——人读HTML是它的渲染，facts.md / system_prompt.md / scenario.json 是它的转写。渲染链路：

```
scenario-data.json + assets/deliverables/scenario-pack/template.html
        │
        ▼  scripts/render_scenario.py（纯标准库）
   单文件离线 HTML（<客户名>场景知识-人读-vN.html，内网可直接双击打开）
```

渲染器行为约定：

- **强制校验**：`scenario.name`（非空字符串）与 `capabilities`（非空数组），缺失或类型不符时报错并以非零退出码结束；
- **门禁辅助告警（不阻断）**：步骤 refs 为空（孤儿步骤）、refs 引用未登记 id、走查 path 指向不存在步骤——打印告警清单，由环节门禁（scenario-guide §6）处置；
- **防御式渲染**：其余任何切片/字段缺失或为空时对应块显示空态，单块失败只降级该块并显示错误条，不拖垮整页；
- **防注入**：JSON 嵌入模板前 `</` 转义为 `<\/`、`<!--` 转义为 `\u003c!--`；
- **占位符**：模板中数据占位符 `__KE_SCENARIO_DATA__` 必须恰好出现1次，出现0次或多次渲染器报错退出；
- **兼容**：渲染器兼容演示稿旧字段名（`knowledge`/`basis`/`exception`/`q`/`capName`、path 对象、中文材料状态），新项目一律按本契约产出。

## 1. 切片总览（顶层结构）

| 切片 | 装什么 | 人读版呈现 |
|---|---|---|
| `meta` | 元信息（企业/标题/版本/日期） | 页眉信息头 |
| `scenario` | 场景卡：名称/模式/目标/用户/成功标准/价值对齐痛点 | 模块1 场景要素卡 |
| `knowledge_registry` | 挂靠对象注册表（环节2知识的场景级登记） | 模块1 注册表 |
| `capabilities[]` | 能力与任务流（steps 五要素） | 模块2 能力任务流 |
| `walkthroughs[]` | 走查例子（问答对话+执行路径） | 模块3 走查例子 |
| `boundaries[]` | 边界三组 | 模块4 边界与禁区 |
| `materials[]` | 需要客户提供的材料清单 | 模块5 材料清单表 |
| `footer` | 页脚生成信息（可选） | 页脚 |

## 2. meta —— 元信息

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `company` | string | 建议 | 企业名（页眉主标题，强烈建议填） |
| `reportType` | string | 建议 | 眉头小字，默认"场景知识 · 人读版" |
| `title` / `subtitle` | string | 建议 | 标题 / 副标题一句话 |
| `version` | string | 建议 | `v1` 递增 |
| `date` | string | 建议 | `YYYY-MM-DD` |
| `generator` | string | 建议 | 固定填 `"knowledge-engineering"` |

## 3. scenario —— 场景卡

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `name` | string | ✅ 强制 | 场景名（渲染硬校验） |
| `mode` | string | ✅ | 四枚举：`qa` / `analysis` / `report` / `guide`（主模式，能力可组合多模式） |
| `goal` | string | ✅ | 一句话目标（给谁、什么情况、解决什么） |
| `users` | string[] | ✅ | 用户岗位数组 |
| `success` | string | ✅ | 成功标准（可量化） |
| `painRefs[]` | object[] | 建议 | 价值对齐痛点引用：`{id, cat, desc}`；id 沿用环节2痛点 P 编号，cat 用六分类（效率/质量/成本/协同/数据/管理） |

## 4. knowledge_registry —— 挂靠对象注册表

场景任务流挂靠的知识对象登记表，`type` 九枚举：

| type | 含义 | source 写法示例（指向环节2对象） |
|---|---|---|
| `metric` | 指标口径/基线 | `02-业务知识/data.json 指标基线 M1` |
| `rule` | 规则卡 | `02-业务知识/data.json 域7 rules R1` |
| `case` | 案例卡 | `02-业务知识/data.json 域7 cases C1` |
| `coverage` | 数据覆盖 | `02-业务知识/data.json 覆盖矩阵（测试机数据）` |
| `param` | 参数窗口 | `02-业务知识/data.json 域2 参数窗口（烧结温度）` |
| `standard` | 判定标准 | `02-业务知识/data.json 域1 判定标准（IQC v3.2）` |
| `pain` | 痛点 | `02-业务知识/data.json 域5 pains P1` |
| `hypothesis` | 根因假设 | `02-业务知识/data.json 域5 hypotheses H1` |
| `doc` | 文档资产 | `02-业务知识/data.json 域7 docs` |

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `id` | string | ✅ | 全表唯一；沿用环节2编号（R1/M1/P1/H1…），**避免与能力编号 C\* 重名**（案例卡建议加"案例"前缀） |
| `type` | string | ✅ | 九枚举之一 |
| `name` | string | ✅ | 对象名 |
| `summary` | string | ✅ | 内容摘要（人读版点击挂靠胶囊展开显示的就是它） |
| `source` | string | ✅ | 环节2落点，格式 `02-业务知识/data.json <域/切片+编号>`——**知识挂靠的锚点** |
| `status` | string | 可选 | coverage 类可带 `auto` / `manual`（注册表"采集现状"列） |

## 5. capabilities[] → steps[] —— 分解树

能力对象：

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `id` | string | ✅ | `C1…Cn`，唯一连续 |
| `name` | string | ✅ | 能力名 |
| `mode` | string | ✅ | 四枚举之一（同 scenario.mode） |
| `value_refs` | string[] | 建议 | 价值对齐：引用环节2 P*/D* 编号 |
| `summary` / `trigger` | string | 建议 | 一句话说明 / 触发方式 |
| `steps[]` | array | ✅ 非空 | 任务流步骤（骨架见 scenario-guide §2） |

步骤对象（**五要素，缺一不可**）：

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `no` | number | ✅ | 从1连续 |
| `name` | string | ✅ | 步骤名 |
| `input` | string[] | ✅ | 输入（上一步输出或用户输入，可承接） |
| `action` | string | ✅ | 动作（具体到可执行，见 §10） |
| `refs` | string[] | ✅ 非空 | knowledge_registry 的 id 数组——**空=孤儿步骤=门禁不过** |
| `output` | string | ✅ | 输出（下一步可承接） |
| `fallback` | string | ✅ | 异常分支：知识/数据缺失、口径冲突时怎么办 |

## 6. walkthroughs[] —— 走查例子

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `title` | string | ✅ | 走查例标题 |
| `question` | string | ✅ | 用户问题原话 |
| `answer` | string[] | ✅ | 助手回答（分段；证据引用带 registry 编号） |
| `path` | string[] | ✅ | 执行路径：**步骤id链**，id 格式 `<能力id>-<步骤号>`（如 `"C1-3"`）；点击跳到对应步骤卡并闪烁高亮 |

## 7. boundaries[] —— 边界三组

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `group` | string | ✅ | `refuse`（不答什么）/ `fallback`（无依据怎么答）/ `human`（需人工确认）——三组各一条，缺一不过门禁 |
| `items` | string[] | ✅ | 条目（话术可直接写死） |
| `title` / `icon` / `tone` | string | 可选 | 覆盖默认展示（默认由 group 推导） |

## 8. materials[] —— 材料清单

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `name` | string | ✅ | 材料名 |
| `purpose` | string | ✅ | 用途（挂靠哪些能力，呼应 refs） |
| `status` | string | ✅ | `collected`（已收集）/ `photographed`（已拍照）/ `pending`（待收集） |
| `detail` / `priority` | string | 可选 | 补充说明 / 高·中·低 |

## 9. 引用语法（知识挂靠的落点）

- 步骤 `refs` 存 knowledge_registry 的 id（如 `"refs": ["M1", "R1"]`）；
- registry 的 `source` 标注环节2来源（如 `"02-业务知识/data.json 覆盖矩阵"`）；
- 由此形成双跳转链：步骤 → registry id → 环节2 data.json 对象；registry 只是场景级引用层（一句话摘要+指针），不复制环节2知识全文；
- 挂靠不到（环节2没有该知识）= 信息缺口 → 登记项目档案回调研，禁止编造注册表条目。

## 10. LLM 填写规范（硬性要求）

1. **action 具体到可执行**：聚合方式（按什么维度/周期聚合）、对比阈值（偏离多少判异常）、归因顺序（按规则 R1→R4 逐条排查）写清；不写"处理数据/分析数据"式空话；
2. **fallback 必填**：每步都要写知识缺失/数据缺失/口径冲突时的行为（明示缺口、降级模式、转人工）；
3. **refs 禁止空**——空=孤儿步骤=门禁不过；内置能力步（如意图识别）也须挂靠承载其判定口径的对象（如输出规范/判定标准）；
4. **registry.source 必须指向环节2真实对象**，不得为凑数编造注册表条目；
5. 口径与数值照抄环节2 data.json，不改写、不换算、不臆造数字。

## 11. 生成后自检清单（10项）

- [ ] meta.company 与 scenario.name 齐全；mode 在四枚举内
- [ ] capabilities 5–8 个且每能力 steps 非空；编号 C1…Cn 唯一连续
- [ ] 每步五要素齐全（input/action/refs/output/fallback），no 从1连续
- [ ] refs 全部非空且 id 均在 knowledge_registry 可解析（渲染器告警0条孤儿）
- [ ] knowledge_registry.source 全部指向环节2真实对象
- [ ] 走查例 path 的步骤id均可解析；answer 与任务流推演一致
- [ ] boundaries 三组齐（refuse/fallback/human）且各有条目
- [ ] materials 每条 name/purpose/status 齐全，status 在三枚举内
- [ ] 渲染 exit 0、无占位符残留、输出可被 HTMLParser 校验0错误
- [ ] 全文无真实人名（岗位化脱敏）；口径数值与环节2一致

## 12. 渲染命令

```bash
python scripts/render_scenario.py --data <项目>/03-场景知识/scenario-data.json --out <项目>/03-场景知识/<客户名>场景知识-人读-v1.html
# --template 可省略，默认取 ../assets/deliverables/scenario-pack/template.html
```

## 13. 与环节2契约的关系

- 本契约的知识本体来自 `docs/knowledge-ontology/specs/knowledge-report.md`（data.json v3 八域）：registry.type 与八域对象的映射见 §4 表；
- 环节2知识修订后，场景侧只需核对 registry.summary 与各步 refs 是否仍成立（挂靠失效=信息缺口回调研）；
- scenario.painRefs 与 capabilities[].value_refs 引用的 P*/D* 编号必须真实存在于环节2 data.json。

## 14. 呈现规范

人读HTML呈现（等线全文/1680版宽/长文本策略/表格滚动容器/导航工具）对齐 `docs/knowledge-ontology/specs/knowledge-report.md` §17；改呈现先改该节，再同步 `assets/deliverables/scenario-pack/template.html`，两处不一致视为契约违规。
