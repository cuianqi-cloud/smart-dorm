# -*- coding: utf-8 -*-
"""回填报告中不依赖网络/设备即可补的占位：表2.1 负责人姓名、表4.1 末条 Git 提交。"""
import copy
import docx

DOC = r'C:\Users\DELL\DoubaoWork\chats\2026-12-15\new-chat-1\鸿蒙高级应用开发工程师认证-20230313135-崔安琦-期末大作业报告.docx'
NAME = '崔安琦'

d = docx.Document(DOC)

# 表2.1 负责人列：【姓名】 -> 崔安琦（保留 run 格式）
t5 = d.tables[5]
name_filled = 0
for ri in range(1, len(t5.rows)):
    cell = t5.rows[ri].cells[3]
    for par in cell.paragraphs:
        for run in par.runs:
            if run.text == '【姓名】':
                run.text = NAME
                name_filled += 1
print('负责人姓名回填单元格数:', name_filled)

# 表4.1 Git 记录表：补末条提交 9cda66d
t8 = d.tables[8]
existing = [t8.rows[i].cells[0].text.strip() for i in range(1, len(t8.rows))]
new_row = ['9cda66d', 'docs: 报告 Git 记录表补充末条提交', '报告 docx、回填脚本']
if '9cda66d' not in existing:
    ref_row = t8.rows[-1]
    row = t8.add_row()
    for ci, text in enumerate(new_row):
        ref_cell = ref_row.cells[ci]
        new_cell = row.cells[ci]
        # 清空新单元格默认段落
        par = new_cell.paragraphs[0]
        ref_par = ref_cell.paragraphs[0]
        # 复制参考 run 格式后写文本
        ref_run = ref_par.runs[0] if ref_par.runs else None
        run = par.add_run(text)
        if ref_run is not None:
            run.font.name = ref_run.font.name
            run.font.size = ref_run.font.size
            run.font.bold = ref_run.font.bold
            if ref_run._element.rPr is not None:
                rfonts = ref_run._element.rPr.find(
                    '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}rFonts')
                if rfonts is not None:
                    run._element.rPr.append(copy.deepcopy(rfonts))
    print('已补 Git 末条提交: 9cda66d')
else:
    print('9cda66d 已存在，跳过')

d.save(DOC)
print('保存完成')
