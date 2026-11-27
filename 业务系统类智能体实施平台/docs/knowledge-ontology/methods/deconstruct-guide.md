# 环节2 · 业务知识解构规范（流程操作 · 八域规则指针化）

环节2为两段式：**第一段纪要总结**（按 summary-guide.md 五问R1-R5提炼归位，自动产出《调研纪要》）→ **第二段按所选域模型解构**（本规范，以纪要为唯一基准；工业=八域，其他行业按 domain-standards-index 所选域模型）。纪要由上一段自动产出。

> **v2.4 起本指南只承载流程操作**：八域定义、域划分依据、各域抽取规则的权威内容已迁至 `knowledge-models/`（行业知识解构标准体系），本指南以指针引用，无双源。

## 修订记录

| 日期 | 版本 | 说明 |
|---|---|---|
| 2026-11-19 | v1.0 | 初版（八类实体） |
| 2026-11-20 | v2.0 | 八域知识模型重构（A类变更）：知识报告按域分章（0全景–7经验与知识资产），data.json 契约升级 v3，新增覆盖映射与文档资产登记门禁 |
| 2026-11-20 | v2.1 | §2 编队提示：大报告由主控派解构员子Agent执行（crew-guide） |
| 2026-11-24 | v2.2 | 契约与模板指向解耦至 deliverables/knowledge-report/（spec/template/styles）；补D类变更说明 |
| 2026-11-24 | v2.3 | 两段式接线（docs/01 环节2 v1.6）：第一段纪要总结按 summary-guide，解构基准=纪要定稿；evidence改双源（纪要原话优先+原始材料核对）；门禁加纪要定稿首项 |
| 2026-11-25 | v2.4 | 指针化改造（A类变更 docs/01 v1.9）：八域定义迁 knowledge-models/industrial-manufacturing/domain-model.md，各域抽取规则迁 domain-interpretation/ 八件解读标准；本指南保留流程操作与门禁 |

## 1. 知识模型：八域（指针）

- **域划分权威源**：`knowledge-models/domain-standards-index.md`（查行业→选该行业域模型，如工业=`industrial-manufacturing/domain-model.md`；未建行业按索引 §2 通用骨架裁剪）。
- **行业索引**：`knowledge-models/domain-standards-index.md`（行业类型→域模型映射，新行业在此登记）。
- **data切片名权威源**：`specs/knowledge-report.md` §1 八域总览（v3契约），本指南不重复切片清单。

流程规则（留本指南执行）：解构把调研材料归入八个域，一个域对应知识报告一个章节；允许某域暂无内容，但必须在交付说明中显式标注"未获取"，不得静默跳过。横切规则（各域对象带关联文档引用、第7域汇总登记全部调研材料）见 domain-model.md §3 域7。

## 2. 各域抽取规则（指针表）

> 编队提示：调研报告较大（约>10页）时，主控按 crew-guide 派解构员子Agent执行本环节（工单含报告路径+本指南+schema），交互留主控。

### 2.0 通用规则（先读，流程横切，留本指南）

1. **忠于原文**：事实与原话进对象字段（`evidence`/`record`/`method`），你的归纳只进 `findings`/`hypotheses`，两者不得混淆。**evidence双源**：纪要原话优先，原始材料补充核对；⚠️/❌项如实进信息缺口，不强行解构。
2. **编号体系**：痛点P1…Pn、需求D1…Dn、根因假设H1…Hn、规则卡R1…Rn、案例卡C1…Cn，全报告唯一且连续；跨域引用一律用编号（模板渲染为跳转标签）。
3. **痛点六分类与等级判定**：判定树与细则权威源=`knowledge-models/industrial-manufacturing/domain-interpretation/06-issues.md` §2（六分类单选、跨类拆条；高/中/低判定依据写进desc）。
4. **脱敏**：写岗位不写人名。

### 2.1 域内抽取规则（每域权威源）

| 域 | 抽取规则（解读标准·§2 解读模板） |
|---|---|
| 0 全景 | `knowledge-models/industrial-manufacturing/domain-interpretation/01-overview.md` |
| 1 产品 | `…/domain-interpretation/02-product.md` |
| 2 工艺 | `…/domain-interpretation/03-process.md` |
| 3 资产 | `…/domain-interpretation/04-assets.md` |
| 4 业务系统与数据 | `…/domain-interpretation/05-system-data.md` |
| 5 问题与机会 | `…/domain-interpretation/06-issues.md` |
| 6 指标基线 | `…/domain-interpretation/07-metrics.md` |
| 7 经验与知识资产 | `…/domain-interpretation/08-experience.md` |

各解读标准含三节：§1 解读依据标准（ISO 30401/ISA-95/BPMN/DCMM 等，已核实）、§2 解读模板（对象类型+字段+填写规范）、§3 质量判定（含与 knowledge-report 契约一致性要求）。字段结构一律以 specs/knowledge-report.md 为准。

## 3. data.json契约

字段规范见 specs/knowledge-report.md（v3 八域契约；渲染器与页面按此实现，不另造字段）。多份材料时合并去重，`evidence` 保留材料名+原话。旧 v1 八类实体格式可被兼容渲染（渲染器会打印提示），但新项目一律按 v3 产出。

## 4. 渲染

```powershell
python <技能base>/scripts/render_report.py --data <项目>/02-业务知识/data.json --out <项目>/02-业务知识/<客户名>知识报告-v1.html
```

模板路径：assets/deliverables/knowledge-report/template.html（默认模板）。渲染器会校验meta必填；含v1旧字段时打印兼容提示但正常渲染；失败先修data再渲染。输出文件名 `<客户名>知识报告-vN.html`（命名规则见 docs/01 §3）。改呈现/格式属D类变更，只动 deliverables/knowledge-report/ 内文件（多套样式加styles/<name>.css，渲染器--style选择）。

## 5. 门禁自检清单（通过才交FDE审阅）

> 各域合格细则（三态判定/口径四件套/三段式五元组等）见 domain-interpretation/ 各文件 §3，此处为流程门禁项。

- [ ] **纪要自动提炼完成（项目档案变更记录留痕）**
- [ ] 渲染器校验通过，HTML正常生成（八域分章）
- [ ] 八域完整性：逐域检查有内容或显式"未获取"
- [ ] 覆盖映射三态：coverage 每行 status（auto/manual/none）判定有依据，与 processParams 记录方式互证（判定标准见 05-system-data.md §2）
- [ ] 文档资产登记：调研材料在域7 docs 全量登记；各域 domainDocs 引用对应一致（规则见 08-experience.md §2）
- [ ] 每条痛点：有分类、等级、evidence原话（六分类判定见 06-issues.md §2）
- [ ] 每条需求：from 溯源到P编号
- [ ] H* 有验证路径与状态；R* 三段齐全；C* 五元组齐全（写法见 06-issues.md / 08-experience.md §2）
- [ ] 指标有口径与基线；无编造数字（口径四件套见 07-metrics.md §2）
- [ ] 信息缺口清单已写入项目档案
- [ ] 原始材料已归档到02-业务知识/；项目档案环节状态与变更记录已更新

## 6. 审阅迭代

present HTML后明确请FDE：核对事实性错误、补充遗漏、调整分类与域归属。收到修订意见→改data.json→版本号+1重渲染→项目档案记变更。三轮以上仍频繁返工时，提示FDE可能是调研材料本身缺口，建议回到环节1补充调研。
