import { DeviceType } from './Device';
import { EnvActual } from './Environment';

export interface DeviceChange {
  device: DeviceType;
  fromOn: boolean;
  toOn: boolean;
  fromLevel: number;
  toLevel: number;
  /** 是否被更高优先级规则抑制（冲突处理标记）。 */
  superseded: boolean;
}

export interface LogRecord {
  timestamp: number;
  ruleId: string;
  ruleName: string;
  /** 条件对应环境的实际取值。 */
  actual: EnvActual;
  changes: DeviceChange[];
  /** 本次执行顺序号，从 1 开始。 */
  order: number;
}
