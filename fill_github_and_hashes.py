# -*- coding: utf-8 -*-
"""回填 GitHub 账号/仓库链接，并把报告 Git 记录里的旧哈希替换为 rebase 后的新哈希。"""
import copy
import docx

DOC = r'C:\Users\DELL\DoubaoWork\chats\2026-12-15\new-chat-1\鸿蒙高级应用开发工程师认证-20230313135-崔安琦-期末大作业报告.docx'
ACCOUNT = 'cuianqi-cloud'
REPO_URL = 'https://github.com/cuianqi-cloud/smart-dorm'

# 旧哈希 -> 新哈希（按提交说明一一对应）
HASH_MAP = {
    '484cac0': 'dd0dc68',
    'a653d88': '5db5a20',
    '4ed34c4': '9b67c66',
    'e428bcb': '52a0c93',
    '9cda66d': 'a26eec8',
}
NEW_ROW = ['214a554', 'docs: 回填模块负责人姓名并补全 Git 提交记录表', '报告 docx、回填脚本']

d = docx.Document(DOC)

def replace_cell_text(cell, old, new):
    for par in cell.paragraphs:
        for run in par.runs:
            if run.text == old:
                run.text = new
                return True
    return False

# 表1.1：账号与链接
t4 = d.tables[4]
assert replace_cell_text(t4.rows[4].cells[1], '【本人GitHub账号】', ACCOUNT), '账号占位未匹配'
assert replace_cell_text(t4.rows[5].cells[1], '【完整URL，与学习通答案处一致】', REPO_URL), '链接占位未匹配'
print('账号/链接已回填')

# 表4.1：哈希替换
t8 = d.tables[8]
for row in t8.rows[1:]:
    cell = row.cells[0]
    for par in cell.paragraphs:
        for run in par.runs:
            if run.text in HASH_MAP:
                run.text = HASH_MAP[run.text]
print('旧哈希已替换为新哈希')

# 补末条提交（若不存在）
existing = [t8.rows[i].cells[0].text.strip() for i in range(1, len(t8.rows))]
if NEW_ROW[0] not in existing:
    ref_row = t8.rows[-1]
    row = t8.add_row()
    for ci, text in enumerate(NEW_ROW):
        ref_cell = ref_row.cells[ci]
        new_cell = row.cells[ci]
        par = new_cell.paragraphs[0]
        ref_par = ref_cell.paragraphs[0]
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
    print('已补末条提交', NEW_ROW[0])

d.save(DOC)
print('保存完成')
