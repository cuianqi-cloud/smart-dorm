import { DeviceState, DeviceType } from '../model/Device';
import { EnvState, EnvActual, envNumber } from '../model/Environment';
import { Rule, Condition } from '../model/Rule';
import { LogRecord, DeviceChange } from '../model/LogRecord';

export interface EngineResult {
  devices: DeviceState[];
  logs: LogRecord[];
}

/** 单条条件判定：阈值非法时安全返回 false。 */
function matchCondition(env: EnvState, condition: Condition): boolean {
  const actual = envNumber(env, condition.envKey);
  if (Number.isNaN(condition.value)) {
    return false;
  }
  switch (condition.op) {
    case '>':
      return actual > condition.value;
    case '<':
      return actual < condition.value;
    case '=':
      return actual === condition.value;
    default:
      return false;
  }
}

function cloneDevice(d: DeviceState): DeviceState {
  return { type: d.type, on: d.on, level: d.level };
}

/**
 * 规则引擎：
 * 1. 过滤禁用规则；
 * 2. 按优先级升序（数字越小越先执行）；
 * 3. 按当前环境判定条件（AND 全部满足 / OR 任一满足）；
 * 4. 同一设备已被更高优先级规则控制时，本次动作标记被抑制；
 * 5. 生成带执行顺序号的日志。
 */
export function evaluate(env: EnvState, devices: DeviceState[], rules: Rule[]): EngineResult {
  const working: DeviceState[] = devices.map(cloneDevice);
  const logs: LogRecord[] = [];
  const controlled: DeviceType[] = [];
  const active = rules.filter(r => r.enabled).sort((a, b) => a.priority - b.priority);
  let order = 0;

  for (const rule of active) {
    let fired = false;
    if (rule.conditions.length > 0) {
      fired = rule.logic === 'AND'
        ? rule.conditions.every(c => matchCondition(env, c))
        : rule.conditions.some(c => matchCondition(env, c));
    }
    if (!fired) {
      continue;
    }

    order++;
    const actual: EnvActual = { temperature: 0, humidity: 0, brightness: 0 };
    rule.conditions.forEach(c => {
      const v = envNumber(env, c.envKey);
      if (c.envKey === 'temperature') {
        actual.temperature = v;
      } else if (c.envKey === 'humidity') {
        actual.humidity = v;
      } else {
        actual.brightness = v;
      }
    });

    const changes: DeviceChange[] = [];
    for (const act of rule.actions) {
      const target = working.find(d => d.type === act.device);
      if (!target) {
        // 异常动作：指向不存在的设备，安全跳过并记录。
        changes.push({
          device: act.device,
          fromOn: false,
          toOn: false,
          fromLevel: 0,
          toLevel: 0,
          superseded: true
        });
        continue;
      }

      const alreadyControlled = controlled.indexOf(act.device) >= 0;
      const change: DeviceChange = {
        device: act.device,
        fromOn: target.on,
        toOn: alreadyControlled ? target.on : act.on,
        fromLevel: target.level,
        toLevel: alreadyControlled ? target.level : act.level,
        superseded: alreadyControlled
      };
      if (!alreadyControlled) {
        target.on = act.on;
        target.level = act.level;
        controlled.push(act.device);
      }
      changes.push(change);
    }

    logs.push({
      timestamp: Date.now(),
      ruleId: rule.id,
      ruleName: rule.name,
      actual,
      changes,
      order
    });
  }

  return { devices: working, logs };
}
