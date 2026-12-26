export interface EnvState {
  temperature: number;
  humidity: number;
  brightness: number;
}

export interface EnvRange {
  min: number;
  max: number;
}

export interface EnvRangeMap {
  temperature: EnvRange;
  humidity: EnvRange;
  brightness: EnvRange;
}

export interface EnvActual {
  temperature: number;
  humidity: number;
  brightness: number;
}

export const ENV_RANGE: EnvRangeMap = {
  temperature: { min: 10, max: 35 },
  humidity: { min: 20, max: 90 },
  brightness: { min: 0, max: 100 }
};

/** 按字段名取环境数值，避免 ArkTS 不支持的对象索引访问。 */
export function envNumber(env: EnvState, key: keyof EnvState): number {
  if (key === 'temperature') {
    return env.temperature;
  }
  if (key === 'humidity') {
    return env.humidity;
  }
  return env.brightness;
}

function clampOne(range: EnvRange, value: number): number {
  if (Number.isNaN(value)) {
    return range.min;
  }
  return Math.min(range.max, Math.max(range.min, value));
}

/** 把环境数值约束在合法范围内，避免非法输入。 */
export function clampEnv(env: EnvState): EnvState {
  return {
    temperature: clampOne(ENV_RANGE.temperature, env.temperature),
    humidity: clampOne(ENV_RANGE.humidity, env.humidity),
    brightness: clampOne(ENV_RANGE.brightness, env.brightness)
  };
}

export interface ScenePreset {
  name: string;
  env: EnvState;
}

/** 两组可一键载入的模拟场景。 */
export function defaultScenes(): ScenePreset[] {
  return [
    { name: '场景A：白天居家', env: { temperature: 26, humidity: 55, brightness: 80 } },
    { name: '场景B：夜晚睡眠', env: { temperature: 22, humidity: 60, brightness: 10 } }
  ];
}
