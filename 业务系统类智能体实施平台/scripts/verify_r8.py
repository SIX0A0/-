# -*- coding: utf-8 -*-
"""R8迁移后双渲染器真跑验证"""
import sys, subprocess, json, pathlib, tempfile, shutil
sys.stdout.reconfigure(encoding="utf-8")

ws = pathlib.Path(r"D:\桌面文件\系统智能体产品组\业务系统类智能体实施平台")
sk = ws / "agent" / "skill" / "knowledge-engineering"
py = sys.executable
tmp = pathlib.Path(tempfile.mkdtemp())
ok = True

data = {"meta": {"project": "R8验证", "company": "样例企业", "version": "v1", "date": "2026-11-24"},
        "pains": [{"id": "P1", "title": "t", "category": "质量", "level": "高", "desc": "d", "evidence": "原话"}]}
f = tmp / "d.json"; f.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")

r = subprocess.run([py, str(sk / "scripts" / "render_report.py"), "--data", str(f), "--out", str(tmp / "o1.html")],
                   capture_output=True, text=True, encoding="utf-8", errors="replace")
c1 = (tmp / "o1.html").read_text(encoding="utf-8") if (tmp / "o1.html").exists() else ""
p1 = r.returncode == 0 and "__KE_REPORT_DATA__" not in c1
print("[1] report default:", r.returncode, p1); ok &= p1

r = subprocess.run([py, str(sk / "scripts" / "render_report.py"), "--data", str(f), "--style", "compact", "--out", str(tmp / "o2.html")],
                   capture_output=True, text=True, encoding="utf-8", errors="replace")
c2 = (tmp / "o2.html").read_text(encoding="utf-8") if (tmp / "o2.html").exists() else ""
p2 = r.returncode == 0 and 'data-ke-style="compact"' in c2
print("[2] report --style compact:", r.returncode, p2); ok &= p2

sdata = {"meta": {"company": "样例", "title": "助手", "version": "v1", "date": "2026-11-24"},
         "scenario": {"name": "助手", "mode": "qa", "goal": "g", "user": "u", "success": "s"},
         "capabilities": [{"name": "问答", "steps": [{"name": "n1", "input": "i", "action": "a", "basis": "b", "output": "o"}]}],
         "boundaries": {"refuse": ["r"], "uncertain": ["u"], "escape": ["e"]}}
sf = tmp / "s.json"; sf.write_text(json.dumps(sdata, ensure_ascii=False), encoding="utf-8")
r = subprocess.run([py, str(sk / "scripts" / "render_scenario.py"), "--data", str(sf), "--out", str(tmp / "o3.html")],
                   capture_output=True, text=True, encoding="utf-8", errors="replace")
c3 = (tmp / "o3.html").read_text(encoding="utf-8") if (tmp / "o3.html").exists() else ""
p3 = r.returncode == 0 and "__KE_SCENARIO_DATA__" not in c3
print("[3] scenario render:", r.returncode, p3); ok &= p3

shutil.rmtree(tmp, ignore_errors=True)
print("ALL PASS" if ok else "HAS FAIL")
