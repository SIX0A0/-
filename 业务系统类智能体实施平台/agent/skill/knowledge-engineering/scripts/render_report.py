#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
知识工程调研报告渲染脚本（纯 Python 标准库，无第三方依赖）。

用法:
    python render_report.py --data data.json --out 报告.html
    python render_report.py --data data.json --template 其他模板.html --out 报告.html
    python render_report.py --data data.json --style compact --out 报告.html

功能:
    1. 读取并校验 data.json（meta.project / meta.company 必填，校验失败非零退出）；
    2. 读取 HTML 模板，把数据块 <script type="application/json" id="ke-report-data">
       内的占位符 __KE_REPORT_DATA__ 替换为紧凑 JSON；
    3. 防注入：嵌入前把 "</" 替换为 "<\\/"（JSON 中 \\/ 是合法转义），
       避免 JSON 内容提前闭合 script 标签；
    4. v1 兼容：数据含旧版八类实体字段（profile/roles 等）且无八域新切片时，
       打印兼容提示后正常渲染（新域在页面上显示空态，不报错）；
       本脚本对 data.json 纯透传，域集合（含可选 meta.domains[]）由模板
       buildDomains() 数据驱动解析——缺省回落内置工业八域，此处不感知；
    5. 多样式（--style，默认 default）：default 即模板内置样式，不注入任何东西；
       其他样式读取 assets/deliverables/knowledge-report/styles/<名称>.css，
       以 <style data-ke-style="<名称>">…</style> 插入模板 </head> 前，
       产物仍是单文件自包含；样式文件不存在时报错退出并列出可用样式；
    6. 写出单文件离线 HTML，成功后打印输出文件绝对路径与大小。
"""

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

# 模板中的数据占位符（与 assets/deliverables/knowledge-report/template.html 约定一致，全模板仅出现一次）
PLACEHOLDER = "__KE_REPORT_DATA__"

# 交付物单元根目录：本脚本同目录的 ../assets/deliverables/knowledge-report/
REPORT_UNIT = Path(__file__).resolve().parent.parent / "assets" / "deliverables" / "knowledge-report"

# 默认模板路径：../assets/deliverables/knowledge-report/template.html
DEFAULT_TEMPLATE = REPORT_UNIT / "template.html"

# 非默认样式目录：../assets/deliverables/knowledge-report/styles/<style>.css
STYLES_DIR = REPORT_UNIT / "styles"

# v1 旧格式（八类实体）特征字段与 v3 八域切片特征字段：
# 两者对比用于识别"旧格式数据"，仅提示兼容渲染，不阻断。
V1_FIELDS = ("profile", "roles", "processes", "insights")
V3_FIELDS = (
    "findings", "overviewExtra", "products", "lanes", "processParams",
    "devices", "materials", "systems", "dataflows", "coverage",
    "hypotheses", "metricTable", "rules", "cases", "docs", "domainDocs",
)


def fail(message):
    """打印明确错误信息并以非零退出码结束（2 = 用法/数据校验类错误）。"""
    print(f"[render_report] 错误：{message}", file=sys.stderr)
    sys.exit(2)


def load_data(data_path):
    """读取并校验 data.json，返回解析后的字典。"""
    if not data_path.is_file():
        fail(f"数据文件不存在：{data_path}")
    # utf-8-sig 兼容带 BOM 的文件（Windows 记事本常产生 BOM），无 BOM 时行为与 utf-8 一致
    try:
        raw = data_path.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError as exc:
        fail(f"数据文件不是有效的 UTF-8 编码：{data_path}（{exc}）")
    except OSError as exc:
        fail(f"数据文件读取失败：{data_path}（{exc}）")
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        fail(f"data.json 不是合法 JSON：第 {exc.lineno} 行第 {exc.colno} 列附近（{exc.msg}）")
    if not isinstance(data, dict):
        fail("data.json 顶层必须是 JSON 对象（{...}）")
    # 必填校验：meta 对象，且其中 project / company 为非空字符串
    meta = data.get("meta")
    if not isinstance(meta, dict):
        fail("缺少必填字段 meta（应为对象，至少包含 project 与 company）")
    for key in ("project", "company"):
        value = meta.get(key)
        if not isinstance(value, str) or not value.strip():
            fail(f"缺少必填字段 meta.{key}（应为非空字符串）")
    return data


def build_payload(data):
    """序列化为紧凑 JSON 并做防注入转义。"""
    # ensure_ascii=False 保留中文原文；紧凑分隔符减小文件体积
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    # 防注入一："</" → "<\/"。JSON 字符串里 "\/" 是合法转义，
    # 浏览器 JSON.parse 后仍是 "/"，但可避免载荷提前闭合 script 标签。
    payload = payload.replace("</", "<\\/")
    # 防注入二：载荷里的注释起始符会让 HTML 解析器进入脚本转义状态，
    # 与 script 起始符组合可能吞掉结尾标签；用 \u003c（"<" 的合法 JSON 转义）消除该风险。
    payload = payload.replace("<!--", "\\u003c!--")
    return payload


def apply_style(html, style_name):
    """按 --style 注入额外样式，返回（处理后的 HTML）。

    default：模板内置样式即默认样式，不注入任何东西；
    其他值：读取 styles/<style>.css，作为 <style data-ke-style="…">…</style>
    插入模板 </head> 前（即最后一个 </style> 之后），产物仍为单文件自包含。
    样式文件不存在时报错退出并列出 styles/ 目录下全部可用样式。
    """
    name = (style_name or "").strip()
    if not name or name == "default":
        return html
    style_path = STYLES_DIR / f"{name}.css"
    if not style_path.is_file():
        if STYLES_DIR.is_dir():
            available = sorted(p.stem for p in STYLES_DIR.glob("*.css"))
        else:
            available = []
        hint = "、".join(available) if available else "（styles 目录下无任何 .css）"
        fail(f"样式文件不存在：{style_path}；可用样式：{hint}")
    try:
        css = style_path.read_text(encoding="utf-8-sig")  # 去除可能存在的 BOM
    except UnicodeDecodeError as exc:
        fail(f"样式文件不是有效的 UTF-8 编码：{style_path}（{exc}）")
    except OSError as exc:
        fail(f"样式文件读取失败：{style_path}（{exc}）")
    head_end = html.rfind("</head>")
    if head_end == -1:
        fail("模板中未找到 </head>，无法注入样式")
    inject = f'<style data-ke-style="{name}">\n{css}\n</style>\n'
    return html[:head_end] + inject + html[head_end:]


def main():
    parser = argparse.ArgumentParser(
        description="把 data.json 渲染为自包含离线 HTML 调研报告（纯标准库实现）",
        epilog="示例：python render_report.py --data data.json --out 报告.html",
    )
    parser.add_argument("--data", required=True, help="data.json 路径（必填）")
    parser.add_argument(
        "--template",
        default=str(DEFAULT_TEMPLATE),
        help="HTML 模板路径（默认取脚本同目录 ../assets/deliverables/knowledge-report/template.html）",
    )
    parser.add_argument(
        "--style",
        default="default",
        help="样式名（默认 default=模板内置样式，不注入；其他值读取 deliverables/knowledge-report/styles/<名称>.css 注入）",
    )
    parser.add_argument("--out", required=True, help="输出 HTML 路径（必填）")
    args = parser.parse_args()

    # 1. 读取并校验数据
    data = load_data(Path(args.data))

    # 1.5 v1 兼容检测：含旧八类实体字段且无八域新切片 → 打印提示后正常渲染
    has_v1 = any(key in data for key in V1_FIELDS)
    has_v3 = any(key in data for key in V3_FIELDS)
    if has_v1 and not has_v3:
        print("[render_report] 检测到v1格式，将按兼容模式渲染（新域显示空态）")

    # 2. 读取模板并确认占位符存在
    template_path = Path(args.template)
    if not template_path.is_file():
        fail(f"模板文件不存在：{template_path}")
    try:
        template = template_path.read_text(encoding="utf-8-sig")  # 去除可能存在的 BOM，避免进入输出 HTML
    except UnicodeDecodeError as exc:
        fail(f"模板文件不是有效的 UTF-8 编码：{template_path}（{exc}）")
    except OSError as exc:
        fail(f"模板文件读取失败：{template_path}（{exc}）")
    if PLACEHOLDER not in template:
        fail(f"模板中未找到占位符 {PLACEHOLDER}，请确认使用配套的 knowledge-report 模板（assets/deliverables/knowledge-report/template.html）")

    # 3. 替换占位符；非默认样式在 </head> 前注入（default 不注入任何东西）
    html = template.replace(PLACEHOLDER, build_payload(data))
    html = apply_style(html, args.style)
    out_path = Path(args.out)
    try:
        out_path.parent.mkdir(parents=True, exist_ok=True)  # 输出目录不存在则创建
        out_path.write_text(html, encoding="utf-8")
    except OSError as exc:
        fail(f"输出文件写入失败：{out_path}（{exc}）")

    # 4. 成功后报告输出位置与大小
    size = out_path.stat().st_size
    print(f"渲染成功：{out_path.resolve()}")
    print(f"文件大小：{size} 字节")
    print(f"完成时间：{datetime.now():%Y-%m-%d %H:%M:%S}")


if __name__ == "__main__":
    main()
