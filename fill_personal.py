# -*- coding: utf-8 -*-
"""回填报告个人信息：姓名、学号、班级，并另存为正式命名文件。"""
from pathlib import Path
from docx import Document
from docx.shared import Pt
from docx.oxml.ns import qn

ROOT = Path(r"C:\Users\DELL\DoubaoWork\chats\2026-12-15\new-chat-1")
SRC = ROOT / "鸿蒙高级应用开发工程师认证-学号-姓名-期末大作业报告.docx"
OUT = ROOT / "鸿蒙高级应用开发工程师认证-20230313135-崔安琦-期末大作业报告.docx"

NAME = "崔安琦"
SID = "20230313135"
CLASS = "23物联1"

doc = Document(SRC)


def set_cover(par, label, value):
    for r in list(par.runs):
        r._element.getparent().remove(r._element)
    run = par.add_run(f"     {label}：{value}")
    run.font.size = Pt(15)
    run.font.name = "Times New Roman"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")


for par in doc.paragraphs[:16]:
    t = par.text
    if "班    级：" in t:
        for r in list(par.runs):
            r._element.getparent().remove(r._element)
        run = par.add_run(f"     班    级：         __{CLASS}__       ")
        run.font.size = Pt(15)
    elif "学生姓名：" in t:
        set_cover(par, "学生姓名", NAME)
    elif "学    号：" in t:
        set_cover(par, "学    号", SID)

# 表1.1 姓名（学号）
for row in doc.tables[4].rows:
    if row.cells[0].text.strip() == "姓名（学号）":
        cell = row.cells[1]
        cell.text = ""
        p = cell.paragraphs[0]
        run = p.add_run(f"{NAME}（{SID}）")
        run.font.name = "宋体"
        run.font.size = Pt(10)
        run._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")

doc.save(OUT)
print("saved:", OUT)
