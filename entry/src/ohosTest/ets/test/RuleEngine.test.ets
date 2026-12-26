import { describe, it, expect } from '@ohos/hypium';
import { evaluate } from '../../../main/ets/engine/RuleEngine';
import { DeviceType, defaultDevices } from '../../../main/ets/model/Device';
import { EnvState } from '../../../main/ets/model/Environment';
import { Rule, defaultRules } from '../../../main/ets/model/Rule';

function makeEnv(temperature: number, humidity: number, brightness: number): EnvState {
  return { temperature, humidity, brightness };
}

export default function ruleEngineTest() {
  describe('RuleEngineTest', () => {
    // T1 正常：温度 30（>28）应触发 R1 高温降温。
    it('T1 正常：高温触发高温降温R1', 0, () => {
      const result = evaluate(makeEnv(30, 50, 50), defaultDevices(), defaultRules());
      const ac = result.devices.find(d => d.type === DeviceType.AIRCON);
      const fan = result.devices.find(d => d.type === DeviceType.FAN);
      expect(ac !== undefined).assertTrue();
      expect(ac !== undefined && ac.on).assertTrue();
      expect(ac !== undefined && ac.level === 3).assertTrue();
      expect(fan !== undefined && fan.on).assertTrue();
      expect(result.logs.some(l => l.ruleId === 'R1')).assertTrue();
    });

    // T2 正常：光照 15、湿度 70，满足 R2 双条件 AND。
    it('T2 正常：昏暗潮湿满足R2双条件AND', 0, () => {
      const result = evaluate(makeEnv(26, 70, 15), defaultDevices(), defaultRules());
      const light = result.devices.find(d => d.type === DeviceType.LIGHT);
      const curtain = result.devices.find(d => d.type === DeviceType.CURTAIN);
      expect(light !== undefined && light.on).assertTrue();
      expect(curtain !== undefined && !curtain.on).assertTrue();
      expect(result.logs.some(l => l.ruleId === 'R2')).assertTrue();
    });

    // T3 边界：场景 B（22℃/60%/光照10）不满足任何规则，不应误触发。
    it('T3 边界：场景B无规则误触发', 0, () => {
      const result = evaluate(makeEnv(22, 60, 10), defaultDevices(), defaultRules());
      expect(result.logs.length).assertEqual(0);
    });

    // T4 边界：温度恰为 28，不满足“>28”，R1 不触发。
    it('T4 边界：温度恰为28不满足大于28', 0, () => {
      const result = evaluate(makeEnv(28, 50, 50), defaultDevices(), defaultRules());
      const ac = result.devices.find(d => d.type === DeviceType.AIRCON);
      expect(ac !== undefined && !ac.on).assertTrue();
      expect(result.logs.some(l => l.ruleId === 'R1')).assertFalse();
    });

    // T5 边界：被禁用的规则不参与判定，也不出现在日志中。
    it('T5 边界：禁用规则不参与判定', 0, () => {
      const rules = defaultRules().map((r: Rule): Rule => {
        if (r.id !== 'R1') {
          return r;
        }
        return {
          id: r.id,
          name: r.name,
          logic: r.logic,
          conditions: r.conditions,
          actions: r.actions,
          enabled: false,
          priority: r.priority
        };
      });
      const result = evaluate(makeEnv(30, 50, 50), defaultDevices(), rules);
      expect(result.logs.some(l => l.ruleId === 'R1')).assertFalse();
    });

    // T6 异常：空规则列表、空设备列表时引擎安全返回，不崩溃。
    it('T6 异常：空规则与空设备不崩溃', 0, () => {
      const result = evaluate(makeEnv(25, 50, 50), [], []);
      expect(result.devices.length).assertEqual(0);
      expect(result.logs.length).assertEqual(0);
    });

    // T7 冲突：两条规则同时控制空调，高优先级生效，低优先级动作被抑制。
    it('T7 冲突：高优先级空调指令生效，低优先级被抑制', 0, () => {
      const rules: Rule[] = [
        {
          id: 'C1',
          name: '高温开空调',
          logic: 'AND',
          conditions: [{ envKey: 'temperature', op: '>', value: 28 }],
          actions: [{ device: DeviceType.AIRCON, on: true, level: 3 }],
          enabled: true,
          priority: 1
        },
        {
          id: 'C2',
          name: '低优先级关空调',
          logic: 'AND',
          conditions: [{ envKey: 'temperature', op: '>', value: 28 }],
          actions: [{ device: DeviceType.AIRCON, on: false, level: 0 }],
          enabled: true,
          priority: 2
        }
      ];
      const result = evaluate(makeEnv(30, 50, 50), defaultDevices(), rules);
      const ac = result.devices.find(d => d.type === DeviceType.AIRCON);
      expect(ac !== undefined && ac.on).assertTrue();
      expect(ac !== undefined && ac.level === 3).assertTrue();
      const c2 = result.logs.find(l => l.ruleId === 'C2');
      expect(c2 !== undefined).assertTrue();
      expect(c2 !== undefined && c2.changes[0].superseded).assertTrue();
    });
  });
}
