#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
知识工程场景知识渲染脚本（纯 Python 标准库，无第三方依赖）。

用法:
    python render_scenario.py --data scenario-data.json --out 场景知识-人读.html
    python render_scenario.py --data scenario-data.json --template 其他模板.html --out 场景知识-人读.html

功能:
    1. 读取并校验 scenario-data.json（契约见 docs/knowledge-ontology/specs/scenario-data.md）：
       scenario.name 非空字符串、capabilities 非空数组，缺失或不合法时报错并以非零退出码结束；
    2. 门禁辅助告警（不阻断，供环节3门禁处置）：步骤 refs 为空（孤儿步骤）、
       refs 引用未登记对象、走查 path 指向不存在的步骤；
    3. 读取 HTML 模板，把数据块 <script type="application/json" id="ke-scenario-data">
       内的占位符 __KE_SCENARIO_DATA__（全模板必须恰好出现1次，0次或多次均报错）替换为紧凑 JSON；
    4. 防注入：嵌入前把 "</" 替换为 "<\\/"（JSON 中 \\/ 是合法转义，解析后仍是 "/"），
       并把 "<!--" 替换为 "\\u003c!--"，避免载荷提前闭合 script 标签；
    5. 写出单文件离线 HTML，成功后打印输出文件绝对路径与大小。
"""

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

# 模板中的数据占位符（与 assets/deliverables/scenario-pack/template.html 约定一致，全模板恰好出现一次）
PLACEHOLDER = "__KE_SCENARIO_DATA__"

# 默认模板路径：本脚本同目录的 ../assets/deliverables/scenario-pack/template.html
DEFAULT_TEMPLATE = Path(__file__).resolve().parent.parent / "assets" / "deliverables" / "scenario-pack" / "template.html"


def fail(message):
    """打印明确错误信息并以非零退出码结束（2 = 用法/数据校验类错误）。"""
    print(f"[render_scenario] 错误：{message}", file=sys.stderr)
    sys.exit(2)


def load_data(data_path):
    """读取并校验 scenario-data.json，返回解析后的字典。"""
    if not data_path.is_file():
        fail(f"数据文件不存在：{data_path}")
    # utf-8-sig 兼容带 BOM 的文件，无 BOM 时行为与 utf-8 一致
    try:
        raw = data_path.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError as exc:
        fail(f"数据文件不是有效的 UTF-8 编码：{data_path}（{exc}）")
    except OSError as exc:
        fail(f"数据文件读取失败：{data_path}（{exc}）")
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        fail(f"scenario-data.json 不是合法 JSON：第 {exc.lineno} 行第 {exc.colno} 列附近（{exc.msg}）")
    if not isinstance(data, dict):
        fail("scenario-data.json 顶层必须是 JSON 对象（{...}）")
    # 必填校验一：scenario 对象且 name 非空字符串
    scenario = data.get("scenario")
    if not isinstance(scenario, dict):
        fail("缺少必填字段 scenario（应为对象，至少包含 name）")
    name = scenario.get("name")
    if not isinstance(name, str) or not name.strip():
        fail("缺少必填字段 scenario.name（应为非空字符串）")
    # 必填校验二：capabilities 非空数组
    caps = data.get("capabilities")
    if not isinstance(caps, list) or not caps:
        fail("缺少必填字段 capabilities（应为非空数组）")
    return data


def collect_warnings(data):
    """门禁辅助告警：孤儿步骤 / 未登记引用 / 走查路径不可解析。只提示不阻断。"""
    warns = []
    registry = data.get("knowledge_registry") or data.get("knowledge") or []
    reg_ids = {k.get("id") for k in registry if isinstance(k, dict)}
    step_index = set()
    for cap in data.get("capabilities") or []:
        if not isinstance(cap, dict):
            continue
        cid = cap.get("id")
        for st in cap.get("steps") or []:
            if not isinstance(st, dict):
                continue
            step_index.add(f"{cid}-{st.get('no')}")
            refs = st.get("refs", st.get("basis")) or []
            label = f"{cid} 步骤{st.get('no')}"
            if not refs:
                warns.append(f"{label}：refs 为空（孤儿步骤，门禁不过）")
            for ref in refs:
                if ref not in reg_ids:
                    warns.append(f"{label}：refs 引用未登记对象 {ref}")
    for i, wk in enumerate(data.get("walkthroughs") or [], 1):
        for p in (wk or {}).get("path") or []:
            key = p if isinstance(p, str) else f"{(p or {}).get('cap')}-{(p or {}).get('step')}"
            if key not in step_index:
                warns.append(f"走查例{i}：path 指向不存在的步骤 {key}")
    return warns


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


def main():
    parser = argparse.ArgumentParser(
        description="把 scenario-data.json 渲染为自包含离线 HTML 场景知识人读版（纯标准库实现）",
        epilog="示例：python render_scenario.py --data scenario-data.json --out 玖维场景知识-人读-v1.html",
    )
    parser.add_argument("--data", required=True, help="scenario-data.json 路径（必填）")
    parser.add_argument(
        "--template",
        default=str(DEFAULT_TEMPLATE),
        help="HTML 模板路径（默认取脚本同目录 ../assets/deliverables/scenario-pack/template.html）",
    )
    parser.add_argument("--out", required=True, help="输出 HTML 路径（必填）")
    args = parser.parse_args()

    # 1. 读取并校验数据，打印门禁辅助告警
    data = load_data(Path(args.data))
    for line in collect_warnings(data):
        print(f"[render_scenario] 告警（不阻断）：{line}")

    # 2. 读取模板并校验占位符恰好出现1次
    template_path = Path(args.template)
    if not template_path.is_file():
        fail(f"模板文件不存在：{template_path}")
    try:
        template = template_path.read_text(encoding="utf-8-sig")  # 去除可能存在的 BOM，避免进入输出 HTML
    except UnicodeDecodeError as exc:
        fail(f"模板文件不是有效的 UTF-8 编码：{template_path}（{exc}）")
    except OSError as exc:
        fail(f"模板文件读取失败：{template_path}（{exc}）")
    count = template.count(PLACEHOLDER)
    if count == 0:
        fail(f"模板中未找到占位符 {PLACEHOLDER}，请确认使用配套的 scenario-pack 模板（assets/deliverables/scenario-pack/template.html）")
    if count > 1:
        fail(f"模板中占位符 {PLACEHOLDER} 出现 {count} 次（契约要求恰好1次）")

    # 3. 替换占位符并写出
    html = template.replace(PLACEHOLDER, build_payload(data))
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
