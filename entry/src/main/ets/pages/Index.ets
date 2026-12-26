import { DeviceState, DeviceType, deviceName } from '../model/Device';
import { EnvState, ENV_RANGE, clampEnv, envNumber, ScenePreset, defaultScenes } from '../model/Environment';
import { Rule, Condition, Action } from '../model/Rule';
import { LogRecord, DeviceChange } from '../model/LogRecord';
import { evaluate } from '../engine/RuleEngine';
import { appStore } from '../store/AppStore';

@Entry
@Component
struct Index {
  @State devices: DeviceState[] = [];
  @State rules: Rule[] = [];
  @State logs: LogRecord[] = [];
  @State env: EnvState = { temperature: 26, humidity: 55, brightness: 80 };
  @State scenes: ScenePreset[] = defaultScenes();
  @State currentTab: number = 0;

  aboutToAppear(): void {
    const data = appStore.loadAll();
    this.devices = data.devices;
    this.rules = data.rules;
    this.logs = data.logs;
    this.env = data.env;
  }

  private persistDevices(): void {
    appStore.saveDevices(this.devices);
  }

  private persistRules(): void {
    appStore.saveRules(this.rules);
  }

  private persistLogs(): void {
    appStore.saveLogs(this.logs);
  }

  private persistEnv(): void {
    appStore.saveEnv(this.env);
  }

  /** 运行规则引擎，刷新设备状态并把新日志追加到顶部。 */
  private runEngine(): void {
    const result = evaluate(this.env, this.devices, this.rules);
    this.devices = result.devices;
    this.logs = result.logs.concat(this.logs);
    this.persistDevices();
    this.persistLogs();
  }

  private loadScene(index: number): void {
    const preset = this.scenes[index];
    this.env = {
      temperature: preset.env.temperature,
      humidity: preset.env.humidity,
      brightness: preset.env.brightness
    };
    this.persistEnv();
  }

  private updateEnv(key: keyof EnvState, value: number): void {
    const next: EnvState = {
      temperature: this.env.temperature,
      humidity: this.env.humidity,
      brightness: this.env.brightness
    };
    if (key === 'temperature') {
      next.temperature = value;
    } else if (key === 'humidity') {
      next.humidity = value;
    } else {
      next.brightness = value;
    }
    this.env = clampEnv(next);
    this.persistEnv();
  }

  private toggleRule(ruleId: string): void {
    this.rules = this.rules.map((r: Rule): Rule => {
      if (r.id !== ruleId) {
        return r;
      }
      return {
        id: r.id,
        name: r.name,
        logic: r.logic,
        conditions: r.conditions,
        actions: r.actions,
        enabled: !r.enabled,
        priority: r.priority
      };
    });
    this.persistRules();
  }

  private changePriority(ruleId: string, delta: number): void {
    this.rules = this.rules.map((r: Rule): Rule => {
      if (r.id !== ruleId) {
        return r;
      }
      const nextPriority = Math.max(1, r.priority + delta);
      return {
        id: r.id,
        name: r.name,
        logic: r.logic,
        conditions: r.conditions,
        actions: r.actions,
        enabled: r.enabled,
        priority: nextPriority
      };
    });
    this.persistRules();
  }

  private removeRule(ruleId: string): void {
    this.rules = this.rules.filter((r: Rule) => r.id !== ruleId);
    this.persistRules();
  }

  /** 追加一条示例规则，演示规则新增能力。 */
  private addSampleRule(): void {
    const rule: Rule = {
      id: 'R_NEW_' + Date.now(),
      name: '光照充足遮阳',
      logic: 'AND',
      conditions: [{ envKey: 'brightness', op: '>', value: 60 }],
      actions: [{ device: DeviceType.CURTAIN, on: false, level: 20 }],
      enabled: true,
      priority: this.rules.length + 1
    };
    this.rules = this.rules.concat([rule]);
    this.persistRules();
  }

  private clearLogs(): void {
    this.logs = [];
    this.persistLogs();
  }

  private condText(c: Condition): string {
    const keyText = c.envKey === 'temperature' ? '温度' : c.envKey === 'humidity' ? '湿度' : '光照';
    const opText = c.op === '>' ? '>' : c.op === '<' ? '<' : '=';
    return `${keyText} ${opText} ${c.value}`;
  }

  private actText(a: Action): string {
    return `${deviceName(a.device)} ${a.on ? '开' : '关'}(${a.level})`;
  }

  build() {
    Column() {
      // 顶部标题
      Row() {
        Text('智能宿舍联动实验室')
          .fontSize(20)
          .fontWeight(FontWeight.Bold)
      }
      .width('100%')
      .padding({ top: 16, bottom: 12 })

      Tabs({ index: this.currentTab }) {
        // 页签一：环境与设备
        TabContent() {
          Scroll() {
            Column({ space: 12 }) {
              // 场景预设
              Row({ space: 12 }) {
                ForEach(this.scenes, (scene: ScenePreset, index: number) => {
                  Button(scene.name)
                    .layoutWeight(1)
                    .onClick(() => this.loadScene(index))
                })
              }

              // 环境调节
              this.EnvCard('温度', 'temperature', '℃')
              this.EnvCard('湿度', 'humidity', '%')
              this.EnvCard('光照', 'brightness', '')

              Button('运行联动')
                .width('100%')
                .onClick(() => this.runEngine())

              // 设备列表
              ForEach(this.devices, (device: DeviceState) => {
                this.DeviceCard(device)
              })
            }
            .padding(12)
          }
        }
        .tabBar('环境设备')

        // 页签二：规则编排
        TabContent() {
          Column({ space: 12 }) {
            Row() {
              Text('规则列表')
                .fontSize(16)
                .fontWeight(FontWeight.Bold)
              Blank()
              Button('新增规则')
                .onClick(() => this.addSampleRule())
            }
            .width('100%')
            .padding({ left: 12, right: 12 })

            Scroll() {
              Column({ space: 12 }) {
                ForEach(this.rules, (rule: Rule) => {
                  this.RuleCard(rule)
                })
              }
              .padding(12)
            }
          }
          .layoutWeight(1)
        }
        .tabBar('规则编排')

        // 页签三：执行日志
        TabContent() {
          Column({ space: 12 }) {
            Row() {
              Text('执行日志')
                .fontSize(16)
                .fontWeight(FontWeight.Bold)
              Blank()
              Button('清空日志')
                .onClick(() => this.clearLogs())
            }
            .width('100%')
            .padding({ left: 12, right: 12 })

            Scroll() {
              Column({ space: 12 }) {
                if (this.logs.length === 0) {
                  Text('暂无执行记录，请到「环境设备」页运行联动。')
                    .fontColor('#888888')
                    .padding(20)
                }
                ForEach(this.logs, (log: LogRecord) => {
                  this.LogCard(log)
                })
              }
              .padding(12)
            }
          }
          .layoutWeight(1)
        }
        .tabBar('执行日志')
      }
      .onChange((index: number) => {
        this.currentTab = index;
      })
      .layoutWeight(1)
    }
    .width('100%')
    .height('100%')
  }

  private cardMin(key: keyof EnvState): number {
    if (key === 'temperature') {
      return ENV_RANGE.temperature.min;
    }
    if (key === 'humidity') {
      return ENV_RANGE.humidity.min;
    }
    return ENV_RANGE.brightness.min;
  }

  private cardMax(key: keyof EnvState): number {
    if (key === 'temperature') {
      return ENV_RANGE.temperature.max;
    }
    if (key === 'humidity') {
      return ENV_RANGE.humidity.max;
    }
    return ENV_RANGE.brightness.max;
  }

  @Builder
  EnvCard(label: string, key: keyof EnvState, unit: string) {
    Column({ space: 6 }) {
      Row() {
        Text(label).fontSize(15)
        Blank()
        Text(`${envNumber(this.env, key)} ${unit}`).fontSize(15).fontColor('#333333')
      }
      Slider({
        min: this.cardMin(key),
        max: this.cardMax(key),
        value: envNumber(this.env, key)
      })
        .onChange((value: number) => this.updateEnv(key, value))
    }
    .width('100%')
    .padding(12)
    .backgroundColor('#F5F6F8')
    .borderRadius(12)
  }

  @Builder
  DeviceCard(device: DeviceState) {
    Row() {
      Column({ space: 4 }) {
        Text(deviceName(device.type)).fontSize(16).fontWeight(FontWeight.Medium)
        Text(device.on ? `已开启 · 等级 ${device.level}` : '已关闭')
          .fontSize(13)
          .fontColor('#666666')
      }
      Blank()
      Text(device.on ? 'ON' : 'OFF')
        .fontSize(14)
        .fontColor(device.on ? '#2E7D32' : '#999999')
    }
    .width('100%')
    .padding(12)
    .backgroundColor('#FFFFFF')
    .borderRadius(12)
    .border({ width: 1, color: '#EEEEEE' })
  }

  @Builder
  RuleCard(rule: Rule) {
    Column({ space: 8 }) {
      Row() {
        Text(rule.name).fontSize(16).fontWeight(FontWeight.Medium)
        Blank()
        Text(`优先级 ${rule.priority}`).fontSize(13).fontColor('#666666')
      }
      Row({ space: 8 }) {
        ForEach(rule.conditions, (c: Condition) => {
          Text(this.condText(c))
            .fontSize(13)
            .padding({ left: 8, right: 8, top: 4, bottom: 4 })
            .backgroundColor('#E8F0FE')
            .borderRadius(8)
        })
      }
      Row({ space: 8 }) {
        ForEach(rule.actions, (a: Action) => {
          Text(this.actText(a))
            .fontSize(13)
            .padding({ left: 8, right: 8, top: 4, bottom: 4 })
            .backgroundColor('#FDECEA')
            .borderRadius(8)
        })
      }
      Row({ space: 12 }) {
        Text(rule.enabled ? '启用中' : '已停用')
          .fontSize(13)
          .fontColor(rule.enabled ? '#2E7D32' : '#999999')
        Blank()
        Button('升序')
          .fontSize(12)
          .onClick(() => this.changePriority(rule.id, -1))
        Button('降序')
          .fontSize(12)
          .onClick(() => this.changePriority(rule.id, 1))
        Toggle({ type: ToggleType.Switch, isOn: rule.enabled })
          .onChange(() => this.toggleRule(rule.id))
        Button('删除')
          .fontSize(12)
          .backgroundColor('#F5F5F5')
          .onClick(() => this.removeRule(rule.id))
      }
    }
    .width('100%')
    .padding(12)
    .backgroundColor('#FFFFFF')
    .borderRadius(12)
    .border({ width: 1, color: '#EEEEEE' })
  }

  @Builder
  LogCard(log: LogRecord) {
    Column({ space: 6 }) {
      Row() {
        Text(`#${log.order} ${log.ruleName}`).fontSize(15).fontWeight(FontWeight.Medium)
        Blank()
        Text(new Date(log.timestamp).toLocaleTimeString()).fontSize(12).fontColor('#888888')
      }
      ForEach(log.changes, (change: DeviceChange) => {
        Row() {
          Text(`${deviceName(change.device)}：${change.fromOn ? '开' : '关'}(${change.fromLevel}) → ${change.toOn ? '开' : '关'}(${change.toLevel})`)
            .fontSize(13)
          if (change.superseded) {
            Text('被高优先级抑制')
              .fontSize(12)
              .fontColor('#E65100')
              .margin({ left: 8 })
          }
        }
      })
    }
    .width('100%')
    .padding(12)
    .backgroundColor('#FFFFFF')
    .borderRadius(12)
    .border({ width: 1, color: '#EEEEEE' })
  }
}
