import { DeviceType } from './Device';
import { EnvState } from './Environment';

export type Op = '>' | '<' | '=';
export type Logic = 'AND' | 'OR';

export interface Condition {
  envKey: keyof EnvState;
  op: Op;
  value: number;
}

export interface Action {
  device: DeviceType;
  on: boolean;
  level: number;
}

export interface Rule {
  id: string;
  name: string;
  logic: Logic;
  conditions: Condition[];
  actions: Action[];
  enabled: boolean;
  priority: number; // 数字越小优先级越高
}

/** 内置示例规则：4 条，其中 R2 为双条件 AND。 */
export function defaultRules(): Rule[] {
  return [
    {
      id: 'R1',
      name: '高温降温',
      logic: 'AND',
      conditions: [{ envKey: 'temperature', op: '>', value: 28 }],
      actions: [
        { device: DeviceType.AIRCON, on: true, level: 3 },
        { device: DeviceType.FAN, on: true, level: 2 }
      ],
      enabled: true,
      priority: 1
    },
    {
      id: 'R2',
      name: '昏暗潮湿',
      logic: 'AND',
      conditions: [
        { envKey: 'brightness', op: '<', value: 20 },
        { envKey: 'humidity', op: '>', value: 65 }
      ],
      actions: [
        { device: DeviceType.LIGHT, on: true, level: 80 },
        { device: DeviceType.CURTAIN, on: false, level: 0 }
      ],
      enabled: true,
      priority: 2
    },
    {
      id: 'R3',
      name: '干燥除湿',
      logic: 'AND',
      conditions: [{ envKey: 'humidity', op: '<', value: 40 }],
      actions: [{ device: DeviceType.AIRCON, on: true, level: 2 }],
      enabled: true,
      priority: 3
    },
    {
      id: 'R4',
      name: '低温保暖',
      logic: 'AND',
      conditions: [{ envKey: 'temperature', op: '<', value: 20 }],
      actions: [
        { device: DeviceType.AIRCON, on: false, level: 0 },
        { device: DeviceType.FAN, on: false, level: 0 }
      ],
      enabled: true,
      priority: 4
    }
  ];
}
