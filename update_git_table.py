# -*- coding: utf-8 -*-
"""回填报告表4.1 Git 提交记录：Commit 短哈希、说明、涉及文件。"""
from pathlib import Path
from docx import Document
from docx.shared import Pt
from docx.oxml.ns import qn

ROOT = Path(r"C:\Users\DELL\DoubaoWork\chats\2026-12-15\new-chat-1")
DOC = ROOT / "鸿蒙高级应用开发工程师认证-20230313135-崔安琦-期末大作业报告.docx"

ROWS = [
    ["484cac0", "feat: 初始化工程与设备/环境/规则/日志数据模型", "工程配置、AppScope、model/"],
    ["a653d88", "feat: 规则引擎、优先级冲突、Preferences 持久化与三页签界面", "engine/、store/、pages/、entryability/"],
    ["4ed34c4", "test: 规则引擎单元测试；需求说明、README 与个人报告", "ohosTest/、docs/、*.md、报告 docx"],
]

doc = Document(DOC)
table = doc.tables[8]

for ri, row in enumerate(ROWS, start=1):
    cells = table.rows[ri].cells
    for ci, val in enumerate(row):
        cell = cells[ci]
        cell.text = ""
        p = cell.paragraphs[0]
        run = p.add_run(val)
        run.font.name = "宋体"
        run.font.size = Pt(10)
        run._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")

doc.save(DOC)
print("saved:", DOC)
