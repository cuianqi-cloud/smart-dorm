# -*- coding: utf-8 -*-
"""以官方模板为底稿，保留其样式/评分表/封面格式，回填报告内容并生成最终 docx。"""
import shutil
from pathlib import Path

from docx import Document
from docx.shared import Pt, RGBColor
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.text.paragraph import Paragraph

ROOT = Path(r"C:\Users\DELL\DoubaoWork\chats\2026-12-15\new-chat-1")
TEMPLATE = Path(r"C:\Users\DELL\Desktop\鸿蒙高级应用开发工程师认证_期末大作业个人报告模板.docx")
OUT = ROOT / "鸿蒙高级应用开发工程师认证-学号-姓名-期末大作业报告.docx"

BODY_STYLE = "学生正文规范"
CODE_FONT = "Consolas"


def clear_paragraph(par):
    for r in list(par.runs):
        r._element.getparent().remove(r._element)


def add_body_run(par, text, size=10.5):
    run = par.add_run(text)
    run.font.name = "宋体"
    run.font.size = Pt(size)
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    return run


def insert_paragraph_after(paragraph, text="", style=BODY_STYLE, code=False):
    new_p = OxmlElement("w:p")
    paragraph._p.addnext(new_p)
    np = Paragraph(new_p, paragraph._parent)
    if style:
        np.style = doc.styles[style]
    if code:
        r = np.add_run(text if text else " ")
        r.font.name = CODE_FONT
        r.font.size = Pt(9)
        r._element.rPr.rFonts.set(qn("w:eastAsia"), CODE_FONT)
        shade = OxmlElement("w:shd")
        shade.set(qn("w:val"), "clear")
        shade.set(qn("w:fill"), "F7F7F7")
        np._p.get_or_add_pPr().append(shade)
    elif text:
        add_body_run(np, text)
    return np


def replace_with_lines(par, lines, code=False):
    """把提示段落替换为正文；lines 为字符串列表，每项一段。"""
    clear_paragraph(par)
    par.style = doc.styles[BODY_STYLE]
    prev = par
    for idx, line in enumerate(lines):
        if idx == 0:
            if code:
                prev = insert_paragraph_after(par, line, style=BODY_STYLE, code=True)
                # 清空原提示段（首个代码段挂在其后）
                clear_paragraph(par)
            else:
                add_body_run(par, line)
                prev = par
        else:
            prev = insert_paragraph_after(prev, line, code=code)
    return prev


def set_cell(cell, text, bold=False):
    cell.text = ""
    p = cell.paragraphs[0]
    p.style = doc.styles["图表内容"] if "图表内容" in [s.name for s in doc.styles] else doc.styles["Normal"]
    run = p.add_run(text)
    run.font.name = "宋体"
    run.font.size = Pt(10)
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    run.font.bold = bold


def fill_table(table, rows):
    """rows: 二维列表；模板已有占位行，不足时追加。"""
    while len(table.rows) < len(rows):
        table.add_row()
    for ri, row in enumerate(rows):
        cells = table.rows[ri].cells
        for ci, val in enumerate(row):
            if ci < len(cells):
                set_cell(cells[ci], val)


# ---------- 正文内容 ----------
INTRO = [
    "本应用面向宿舍、公寓住户与管理人员，在本地模拟环境中编排“满足条件即执行设备动作”的自动联动规则并检验规则效果，不连接真实硬件与云平台。用户通过调整温度、湿度、光照三项模拟环境，选择场景预设，点击“运行联动”，由规则引擎判定并驱动照明灯、空调、窗帘、风扇四类设备响应；在规则编排页查看规则启停与优先级，在执行日志页查看触发记录与设备前后变化。作品的核心价值是把规则条件、设备动作、优先级冲突与执行过程可视化，帮助理解智能家居自动化的判定流程。",
]

REQUIRE = [
    "1. 四类可控设备：照明灯、空调、窗帘、风扇，展示开关状态与等级；规则触发后记录动作前后的设备变化。已实现。",
    "2. 三项环境数据：温度 10–35℃、湿度 20–90%、光照 0–100，滑块可调并裁剪到合法范围。已实现。",
    "3. 四条内置规则：R1 高温降温、R2 昏暗潮湿（双条件 AND）、R3 干燥除湿、R4 低温保暖；支持启停、优先级升降、删除与追加示例规则。已实现。",
    "4. 规则引擎按当前实际环境判定，支持 AND/OR 逻辑；冲突时高优先级规则生效，低优先级动作标记为被抑制，并记录执行顺序。已实现。",
    "5. 两组场景预设：白天居家、夜晚睡眠，可一键载入后运行联动。已实现。",
    "6. 数据持久化：设备、规则、日志与当前环境写入 Preferences，退出进程后重启可恢复。已实现。",
    "尚未完成：规则条件阈值与动作的完整可视化编辑表单，新建规则目前沿用内置示例。",
]

ARCH = [
    "应用分为界面展示层、规则引擎层、持久化层、数据模型层。界面层（pages/Index.ets）提供环境设备、规则编排、执行日志三页签；引擎层（engine/RuleEngine.ets）负责条件判定、优先级排序、冲突抑制与日志生成；持久化层（store/AppStore.ets）基于 Preferences 读写并在启动时恢复；模型层（model/）定义设备、环境、规则、日志类型与默认数据。",
    "典型操作“运行联动”的数据传递：界面把当前环境、设备列表、规则列表交给引擎 evaluate；引擎返回更新后的设备与日志，界面刷新设备卡片与日志列表，随后调用持久化层写回本地。架构关系见图 2.1。",
]

MODULE_SYNC = [
    "以一次联动为例，模型层提供 Rule、DeviceState、EnvState 等类型；界面层收集状态后调用引擎层 evaluate；引擎层不持有界面与存储状态，返回纯数据结果；持久化层在数据变更后落盘。各层通过明确的数据对象传递，引擎可脱离界面单独进行单元测试。",
]

RESP = [
    "本项目为独立完成，本人承担全部模块：需求分析与《软件需求说明书》、数据建模、规则引擎、冲突处理、Preferences 持久化、ArkUI 界面与自动化测试。",
    "关键设计决定：规则引擎实现为纯函数，输入相同则输出相同，便于单元测试；读取与写入两层均做异常兜底，脏数据回退默认值；在 ArkTS 严格模式下以显式接口和分支取值函数替代对象索引访问。对应源码位于 model/、engine/、store/、pages/ 与 ohosTest/ 目录。",
]

FLOW = [
    "核心业务“运行联动”的流程：用户载入场景或拖动滑块修改环境，点击“运行联动”，Index.runEngine 调用 evaluate(env, devices, rules)；引擎先过滤禁用规则，再按优先级升序排列；逐条用当前环境校验条件（AND 要求全部满足，OR 任一满足）；命中规则后执行动作，已被高优先级规则控制的设备不再覆盖，并标记 superseded；最后生成带执行顺序号的日志，界面刷新设备卡片与日志并持久化。",
    "边界与异常：条件阈值为 NaN 时判定为不满足；空规则、空设备时安全返回空结果；动作指向不存在设备时安全跳过并记录。业务流程见图 3.1。",
]

INTERFACE_SYNC = [
    "evaluate 在“运行联动”时被调用，接收当前环境、设备与规则，返回更新后的设备列表与日志；loadAll 在应用启动 aboutToAppear 时调用，恢复设备、规则、日志与环境；各 save 方法在数据变更后调用落盘。输入不符合预期时，引擎与存储均做兜底处理，不抛出导致界面崩溃的异常。",
]

CORE_CODE = [
    "条件判定（engine/RuleEngine.ets，matchCondition）：按字段名取出环境实际值，与阈值按运算符比较，阈值非法时安全返回 false。",
]

CODE_MATCH = [
    "function matchCondition(env: EnvState, condition: Condition): boolean {",
    "  const actual = envNumber(env, condition.envKey);",
    "  if (Number.isNaN(condition.value)) { return false; }",
    "  switch (condition.op) {",
    "    case '>': return actual > condition.value;",
    "    case '<': return actual < condition.value;",
    "    case '=': return actual === condition.value;",
    "    default: return false;",
    "  }",
    "}",
]

CORE_CODE_2 = [
    "优先级与冲突处理（evaluate 内）：规则按优先级升序执行，controlled 记录已被高优先级控制的设备，低优先级动作不再覆盖，并在日志中标记被抑制。",
]

CODE_CONFLICT = [
    "const active = rules.filter(r => r.enabled)",
    "  .sort((a, b) => a.priority - b.priority);",
    "const controlled: DeviceType[] = [];",
    "const alreadyControlled = controlled.indexOf(act.device) >= 0;",
    "if (!alreadyControlled) {",
    "  target.on = act.on; target.level = act.level;",
    "  controlled.push(act.device);",
    "}",
]

CORE_CODE_3 = [
    "持久化读写（store/AppStore.ets）：以 JSON 字符串存入 Preferences，读取取值与解析两层均兜底，写入失败不阻断界面流程。",
]

CODE_STORE = [
    "private readJson<T>(key: string, fallback: T): T {",
    "  if (this.pref === null) return fallback;",
    "  let raw = '';",
    "  try { raw = this.pref.getSync(key, '') as string; }",
    "  catch (error) { return fallback; }",
    "  if (raw === '') return fallback;",
    "  try { return JSON.parse(raw) as T; }",
    "  catch (error) { return fallback; }",
    "}",
]

TECH = [
    "界面采用 ArkUI 声明式开发：@State 持有设备、规则、日志、环境等状态，数据变化后界面自动刷新；Tabs 组织三页签，ForEach 渲染设备与规则卡片，Slider 调节环境，Toggle 切换规则启停。",
    "引擎与界面分离，纯函数可在不启动界面的情况下直接单元测试；Preferences 用于保存规则配置、设备状态、近期日志这类小规模结构化数据。ArkTS 严格模式限制对象索引访问与未类型化对象字面量，因此显式定义接口、用分支函数 envNumber 取值；部分界面组件行为以模拟器实测为准。",
]

MOCK_DESIGN = [
    "测试围绕规则引擎纯逻辑设计，目标是验证条件判定、AND/OR 逻辑、优先级排序与冲突处理是否符合预期。输入选取四类：正常输入（明显满足条件）、边界输入（恰等于阈值、场景边界、规则被禁用）、异常输入（空规则、空设备）以及冲突场景（两条规则控制同一设备）。",
    "测试直接构造 EnvState、DeviceState、Rule 数组调用 evaluate，不依赖界面与存储，使用 @ohos/hypium 的 expect 断言设备开关、档位与日志规则编号，共 7 条用例。",
]

TEST_RESULT_NOTE = [
    "断言覆盖设备开关状态、档位与日志中的规则编号；冲突用例额外断言被抑制动作的 superseded 标记为 true。各用例实际通过/失败情况，待在 DevEco 中执行 Run Test 后回填，并附测试日志截图。",
]

PROBLEM = [
    "开发中遇到 ArkTS 严格模式编译报错，包括对象按索引访问字段、未类型化对象字面量、页面缺少 @Entry 装饰器等十余项。定位方式是以 hvigor 构建日志中的文件名与错误码为准逐条修复：索引访问改为分支取值函数 envNumber；对象字面量抽取为显式接口；页面补上 @Entry 装饰器。",
    "另一问题是测试依赖 @ohos/hypium 原先放在根目录，IDE 按模块解析不到，导致工程同步失败；将依赖归位到 entry 模块的 devDependencies 并重新安装后恢复。删除旧构建缓存后重新冷构建，主应用与测试包均 BUILD SUCCESSFUL。",
]

RUN_EFFECT = [
    "打开应用进入“环境设备”页，可看到环境滑块、两组场景按钮与四类设备卡片；载入“白天居家”或拖动滑块调整温度、湿度、光照，点击“运行联动”，引擎按当前环境判定，设备卡片更新开关与等级；切换到“规则编排”查看规则启停与优先级；切换到“执行日志”查看触发规则、条件取值、设备前后变化与执行顺序。运行界面见图 6.1。",
]

RECOVERY = [
    "以环境数据为例：用户拖动滑块或载入场景后，updateEnv 将数值裁剪到合法范围并调用 saveEnv 写入 Preferences；规则启停、设备变化、日志追加后分别落盘。退出应用进程重新打开，aboutToAppear 调用 loadAll 读取设备、规则、日志、环境，恢复到退出前状态。恢复前后对比见图 6.2。",
]

SUMMARY = [
    "开发中主要的技术疑问是 ArkTS 严格模式对对象索引访问和未类型化字面量的限制，以及 Preferences 的适用边界。查阅 HarmonyOS 官方文档（ArkTS 语言规范、ArkUI 状态管理、Preferences 数据管理、Hypium 测试框架），并在 DevEco 模拟器中实测组件行为：Preferences 适合规则配置、设备状态、近期日志这类小规模键值数据，不适合大数据量与复杂查询；纯逻辑与界面分离后可独立单测。",
    "后续学习计划：学习 @Observed/@ObjectLink 跨层级状态管理；使用 RDB 关系型数据库支持规则与日志的结构化查询与历史回溯；补全条件与动作的可视化编辑表单。资料查证以官方文档目录与 SDK 声明为准，结合示例工程与技术社区专栏交叉核对。",
]


def main():
    shutil.copy(TEMPLATE, OUT)
    global doc
    doc = Document(OUT)

    # 封面：姓名 / 学号占位
    for par in doc.paragraphs:
        if par.text.strip().startswith("学生姓名："):
            clear_paragraph(par)
            r = par.add_run("     学生姓名：【姓名】")
            r.font.size = Pt(15)
        elif par.text.strip().startswith("学    号："):
            clear_paragraph(par)
            r = par.add_run("     学    号：【学号】")
            r.font.size = Pt(15)

    # 表格回填（按模板中的表格顺序）
    tables = doc.tables
    # 表1.1 基本信息
    fill_table(tables[4], [
        ["项目要素", "填写内容"],
        ["作品名称", "智能宿舍联动实验室（SmartDorm Link Lab）"],
        ["指定主题", "联动实验室"],
        ["姓名（学号）", "【姓名（学号）】"],
        ["GitHub账号", "【本人GitHub账号】"],
        ["GitHub仓库链接", "【完整URL，与学习通答案处一致】"],
        ["小组成员", "无（独立完成）"],
        ["开发环境", "DevEco Studio，HarmonyOS，compatibleSdk 5.0.0(12)，targetSdk 26.0.1（API 26）"],
    ])
    # 表2.1 模块划分
    fill_table(tables[5], [
        ["模块名称", "主要职责", "输入/输出", "负责人"],
        ["界面展示层", "环境设备、规则编排、执行日志三页签的交互与展示", "输入：环境滑块、场景选择、规则启停/优先级/增删；输出：界面状态刷新", "【姓名】"],
        ["规则引擎层", "条件判定、AND/OR、优先级排序、冲突抑制、日志生成", "输入：env、devices、rules；输出：更新后的 devices 与 logs", "【姓名】"],
        ["持久化层", "Preferences 序列化读写、启动恢复、异常兜底", "输入：设备/规则/日志/环境；输出：持久化数据", "【姓名】"],
        ["数据模型层", "设备/环境/规则/日志类型定义与默认实例", "输入：—；输出：类型与默认数据", "【姓名】"],
    ])
    # 表3.1 数据模型
    fill_table(tables[6], [
        ["类/数据对象", "关键字段与类型", "业务含义", "存储与读取方式"],
        ["DeviceState", "type:DeviceType, on:boolean, level:number", "设备类型、开关与等级", "Preferences 以 JSON 序列化保存"],
        ["EnvState", "temperature/humidity/brightness:number", "温度、湿度、光照三项环境数据", "Preferences 保存"],
        ["Rule", "id,name,logic,conditions[],actions[],enabled,priority", "联动规则的条件、动作与优先级", "Preferences 保存"],
        ["LogRecord", "timestamp,ruleId,ruleName,actual,changes[],order", "触发规则、条件取值、设备前后变化与顺序", "Preferences 保存"],
    ])
    # 表3.2 接口
    fill_table(tables[7], [
        ["接口/方法", "输入参数", "返回值", "异常/边界处理"],
        ["evaluate", "env:EnvState, devices:DeviceState[], rules:Rule[]", "EngineResult{devices, logs}", "空输入返回空结果；禁用规则过滤；不存在设备安全跳过并记录"],
        ["loadAll", "无", "PersistedData{devices,rules,logs,env}", "取值/解析失败回退默认数据"],
        ["saveDevices/saveRules/saveLogs/saveEnv", "对应数组或环境对象", "void", "写入失败捕获异常，不阻断界面"],
    ])
    # 表4.1 Git 提交记录
    fill_table(tables[8], [
        ["Commit短哈希", "提交说明", "涉及文件/功能"],
        ["【哈希1】", "feat: 初始化工程与设备/环境/规则/日志模型", "entry/src/main/ets/model/"],
        ["【哈希2】", "feat: 实现规则引擎、优先级与冲突抑制", "entry/src/main/ets/engine/RuleEngine.ets"],
        ["【哈希3】", "feat: 接入 Preferences 持久化与单元测试", "store/AppStore.ets、ohosTest/"],
    ])
    # 表5.1 测试记录
    fill_table(tables[9], [
        ["类别", "Mock输入 / 前置条件", "预期结果", "实际结果与截图/日志"],
        ["正常", "温度30/湿度50/光照50，默认规则", "空调开3档、风扇开2档，记录 R1 日志", "【Run Test 后填写】"],
        ["正常", "温度26/湿度70/光照15", "灯开、窗帘关，记录 R2 日志", "【】"],
        ["边界", "场景B：22/60/10", "无规则误触发，不产生日志", "【】"],
        ["边界", "温度恰为28，其余常规", "R1 不触发，空调保持关闭", "【】"],
        ["边界", "禁用 R1，温度30", "R1 不参与判定、不进日志", "【】"],
        ["异常", "空规则数组、空设备数组", "安全返回空设备与空日志，不崩溃", "【】"],
        ["冲突", "两条规则均控制空调，优先级1/2", "高优先级生效，低优先级动作被抑制", "【】"],
    ])

    # 提示段落按小节标题替换
    section_map = {
        "项目简介": INTRO,
        "需求完成情况": REQUIRE,
        "整体架构": ARCH,
        "模块划分": MODULE_SYNC,
        "本人职责": RESP,
        "功能设计": FLOW,
        "接口设计": INTERFACE_SYNC,
        "核心代码": CORE_CODE,
        "技术应用": TECH,
        "Mock测试设计": MOCK_DESIGN,
        "测试结果": TEST_RESULT_NOTE,
        "问题与修复": PROBLEM,
        "运行效果": RUN_EFFECT,
        "数据恢复与集成": RECOVERY,
        "个人总结": SUMMARY,
    }

    current_h2 = None
    core_code_done = False
    for par in list(doc.paragraphs):
        if par.style.name == "Heading 2":
            current_h2 = par.text.strip()
            continue
        if par.style.name == "填写提示蓝色":
            lines = section_map.get(current_h2)
            if lines is None:
                continue
            last = replace_with_lines(par, lines)
            # 核心代码小节：在正文后追加代码块
            if current_h2 == "核心代码" and not core_code_done:
                core_code_done = True
                anchor = last
                anchor = insert_paragraph_after(anchor, "")
                for t in CODE_MATCH:
                    anchor = insert_paragraph_after(anchor, t, code=True)
                anchor = insert_paragraph_after(anchor, CORE_CODE_2[0])
                for t in CODE_CONFLICT:
                    anchor = insert_paragraph_after(anchor, t, code=True)
                anchor = insert_paragraph_after(anchor, CORE_CODE_3[0])
                for t in CODE_STORE:
                    anchor = insert_paragraph_after(anchor, t, code=True)

    doc.save(OUT)
    print("saved:", OUT)


if __name__ == "__main__":
    main()
