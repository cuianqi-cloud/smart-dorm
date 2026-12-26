export enum DeviceType {
  LIGHT = 'LIGHT',
  AIRCON = 'AIRCON',
  CURTAIN = 'CURTAIN',
  FAN = 'FAN'
}

export interface DeviceState {
  type: DeviceType;
  on: boolean;
  level: number;
}

/** 默认设备初始状态：灯关、空调关、窗帘开、风扇关。 */
export function defaultDevices(): DeviceState[] {
  return [
    { type: DeviceType.LIGHT, on: false, level: 0 },
    { type: DeviceType.AIRCON, on: false, level: 0 },
    { type: DeviceType.CURTAIN, on: true, level: 100 },
    { type: DeviceType.FAN, on: false, level: 0 }
  ];
}

/** 设备中文名称，用于界面展示。 */
export function deviceName(type: DeviceType): string {
  switch (type) {
    case DeviceType.LIGHT:
      return '照明灯';
    case DeviceType.AIRCON:
      return '空调';
    case DeviceType.CURTAIN:
      return '窗帘';
    case DeviceType.FAN:
      return '风扇';
    default:
      return '未知设备';
  }
}
