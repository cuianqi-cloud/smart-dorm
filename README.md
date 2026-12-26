# 智能宿舍联动实验室（SmartDorm Link Lab）

HarmonyOS 综合应用开发期末大作业 · 主题三：联动实验室——智能宿舍自动化规则编排 App。

## 一、功能概述

面向智能宿舍管理场景，用户可编排"满足条件时执行设备动作"的联动规则，并在本地模拟环境中检验规则效果，不连接真实硬件与云平台。

- **4 类可控设备**：照明灯、空调、窗帘、风扇（开关 + 等级）。
- **3 项可调环境数据**：温度、湿度、光照。
- **4 条内置规则**（含 1 条双条件 AND 规则）：支持新增、启停、优先级调整、删除。
- **规则引擎**：按当前实际环境判定是否触发；多条规则冲突时按优先级高者生效，低优先级动作标记"被抑制"；记录触发条件、设备变化与执行顺序。
- **2 组场景预设**：白天居家、夜晚睡眠，可一键载入后运行联动。
- **数据持久化**：设备设置、规则、执行记录、当前环境通过 Preferences 保存，关闭进程后重启可恢复。

## 二、开发环境

| 项目 | 版本 / 说明 |
|---|---|
| IDE | DevEco Studio（Windows/macOS 版） |
| 语言 / 框架 | ArkTS + ArkUI（Stage 模型） |
| 目标系统 | HarmonyOS（phone） |
| 持久化 | HarmonyOS Preferences（@kit.ArkData） |
| 测试框架 | @ohos/hypium（Local Unit Test） |

## 三、工程结构

```
.
├── AppScope/
│   ├── app.json5
│   └── resources/base/media/app_icon.png
├── entry/
│   ├── build-profile.json5
│   ├── oh-package.json5
│   └── src/
│       ├── main/
│       │   ├── module.json5
│       │   ├── resources/
│       │   └── ets/
│       │       ├── entryability/EntryAbility.ets   # 入口 Ability
│       │       ├── model/                          # 数据模型
│       │       │   ├── Device.ets
│       │       │   ├── Environment.ets
│       │       │   ├── Rule.ets
│       │       │   └── LogRecord.ets
│       │       ├── engine/RuleEngine.ets          # 规则引擎（纯逻辑）
│       │       ├── store/AppStore.ets             # Preferences 持久化
│       │       └── pages/Index.ets                # 主页面（三个页签）
│       └── ohosTest/ets/test/
│           ├── List.test.ets
│           └── RuleEngine.test.ets               # 单元测试（7 条）
├── build-profile.json5
├── oh-package.json5
├── hvigorfile.ts
└── hvigor/hvigor-config.json5
└── 软件需求说明书.md / 个人报告.md
```

## 四、运行方法

1. 打开 DevEco Studio，选择 **Open** 导入本工程根目录（含 `build-profile.json5`）。
2. 等待 SDK 同步与依赖安装完成（首次会自动下载/校验 ohpm 依赖）。
3. 选择模拟器或真机，点击 **Run** 编译运行。
4. 进入应用后：
   - 在「环境设备」页载入场景或拖动滑块调整环境，点击 **运行联动**；
   - 在「规则编排」页查看、启停、调整优先级、删除或新增规则；
   - 在「执行日志」页查看本次触发的规则、设备变化、执行顺序与冲突抑制标记。

## 五、自动化测试

测试位于 `entry/src/ohosTest/ets/test/RuleEngine.test.ets`，针对规则引擎纯逻辑，共 7 条，覆盖正常、边界、异常三类：

| 编号 | 类型 | 场景 | 预期 |
|---|---|---|---|
| T1 | 正常 | 温度 30 触发 R1 高温降温 | 空调开 3 档、风扇开 2 档，记录 R1 日志 |
| T2 | 正常 | 光照 15、湿度 70 满足 R2 双条件 AND | 灯开、窗帘关，记录 R2 日志 |
| T3 | 边界 | 场景 B（22℃/60%/光照10） | 无规则误触发 |
| T4 | 边界 | 温度恰为 28，不满足 >28 | R1 不触发 |
| T5 | 边界 | 规则被禁用 | 不参与判定，不进日志 |
| T6 | 异常 | 空规则、空设备 | 引擎安全返回，不崩溃 |
| T7 | 冲突 | 两条规则同时控制空调 | 高优先级生效，低优先级动作被抑制 |

运行：DevEco Studio 中右键测试文件 → **Run Test**，或在 ohosTest 构建目标下执行单元测试。

## 六、持久化与恢复验证

- 调整环境、启停规则、运行联动后退出应用进程；
- 重新打开，设备状态、规则列表、执行记录与当前环境应与退出前一致。

## 七、截图与录屏

> 截图目录：`docs/screenshots/`（环境、规则、日志、联动后与重启恢复截图）
> 运行录屏：`docs/demo.mp4`（三页签浏览、高温联动、重启后数据恢复）

## 八、Git 提交说明

- 每个功能模块一次提交，保留真实提交历史；
- 提交信息示例：`feat: 初始化工程与数据模型`、`feat: 实现规则引擎与冲突处理`、`feat: 接入 Preferences 持久化`、`test: 补充规则引擎单元测试`。
