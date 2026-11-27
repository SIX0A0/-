# 规则知识汇编（rules）

> 定位：知识本体库的**规则知识**集中盘点。规则权威源仍在其所属方法文件（本文件是索引+横切规则收编，不复制方法文件的判定细节，避免双源）。
> 引用方：全部环节。修订：横切规则直接改本文件并登记；环节内规则改对应方法文件后在§2索引行核对。

## §1 横切规则（全文收编，唯一权威源=本文件）

### 1.1 交付材料命名
- 人读交付材料：`<客户名><材料名>-vN.<ext>`（如 `玖维调研计划-v2.docx`、`玖维知识报告-v1.html`）
- 机读契约文件固定名（渲染器/运行时依赖）：`data.json`、`scenario-data.json`、`system_prompt.md`、`facts.md`、`scenario.json`、`config.json`、`keys.json`

### 1.2 密钥红线
- 上游Key只进部署机 `.env`；调用方Key只进 `keys.json`；README示例用占位；任何代码/文档/对话输出零密钥

### 1.3 标准引用
- 调研计划不引用标准作方法论背书；行业预研包"标准速览"仅从 survey-method §7 已核实清单取用；表外标准必须 web_search 核实后补入清单，查不到写"待核实"，禁止编造

### 1.4 规则外溢协商
- FDE 要求超出规范/规则时：主控起草偏差方案（改什么/为什么/影响）→ ask_user_question 确认 → 按方案执行本次交付 → 交付后询问是否沉淀为规范（沉淀走 D/B/A 类变更）

### 1.5 渲染器行为约定
- 数据注入占位符恰好1次；`</` 转义防注入；防御式渲染单块降级；产物单文件零外部依赖；v1 旧格式兼容模式

## §2 环节规则索引（权威源=方法文件）

| 规则 | 环节 | 权威源位置 |
|---|---|---|
| 痛点六分类（效率/质量/成本/协同/数据/管理）与等级判定 | 2 | methods/deconstruct-guide.md §2.0（通用规则3/4条）、methods/survey-method.md §3 |
| 数据覆盖三态判定（auto/manual/none） | 2 | specs/knowledge-report.md |
| 编号体系 P*/D*/H*/R*/C* | 2 | specs/knowledge-report.md §12 |
| 步骤五要素（input/action/refs/output/fallback）与知识挂靠（refs非空+registry可解析） | 3 | methods/scenario-guide.md §1、specs/scenario-data.md |
| 四模式任务流骨架与动词表 | 3 | methods/scenario-guide.md §2 |
| facts 转写一致门禁（步骤数=scenario-data） | 3 | methods/scenario-guide.md §4 |
| 冒烟三项（healthz 200/无Key 401/带Key 200） | 4 | specs/agent-service.md §3 |
| 每访谈对象≥3专属问题 | 1 | SKILL.md 环节表门禁 |
| 纪要自动提炼直通解构（不设确认节点，环节2唯一确认=知识报告HTML审阅） | 2 | methods/summary-guide.md §5、SKILL.md 环节2行门禁 |
| 评测集门禁（≥20条四类用例；应答类全过/对抗类0劫持；结果记档案） | 4 | specs/agent-service.md §3第8步、methods/generate-guide.md §7.4、SKILL.md 环节4行门禁 |

## §3 变更通道

- 横切规则（§1）变更：直接改本文件+登记修订表（C类措辞/B类规则内容）
- 环节规则（§2）变更：改对应方法文件（B类），本文件索引行随动
- 规则升格为流程门禁：A类（回 docs/01）

## 修订记录

| 日期 | 版本 | 说明 |
|---|---|---|
| 2026-11-24 | v1.0 | 初版：横切规则收编5项+环节规则索引9项（本体与引擎分离，docs/01 v1.8） |
