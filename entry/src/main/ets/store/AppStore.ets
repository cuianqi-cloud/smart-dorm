import { preferences } from '@kit.ArkData';
import { Context } from '@kit.AbilityKit';
import { DeviceState, defaultDevices } from '../model/Device';
import { EnvState, defaultScenes } from '../model/Environment';
import { Rule, defaultRules } from '../model/Rule';
import { LogRecord } from '../model/LogRecord';

const STORE_NAME = 'smart_dorm_store';
const KEY_DEVICES = 'devices';
const KEY_RULES = 'rules';
const KEY_LOGS = 'logs';
const KEY_ENV = 'env';

export interface PersistedData {
  devices: DeviceState[];
  rules: Rule[];
  logs: LogRecord[];
  env: EnvState;
}

/**
 * 持久化层：基于 Preferences 保存设备设置、规则、执行记录与当前环境。
 * 启动时 loadAll 读取；任意变更后调用对应 save 方法写入，关闭进程后可恢复。
 */
export class AppStore {
  private pref: preferences.Preferences | null = null;

  init(context: Context): void {
    try {
      this.pref = preferences.getPreferencesSync(context, { name: STORE_NAME });
    } catch (error) {
      this.pref = null;
    }
  }

  loadAll(): PersistedData {
    return {
      devices: this.readJson<DeviceState[]>(KEY_DEVICES, defaultDevices()),
      rules: this.readJson<Rule[]>(KEY_RULES, defaultRules()),
      logs: this.readJson<LogRecord[]>(KEY_LOGS, []),
      env: this.readJson<EnvState>(KEY_ENV, defaultScenes()[0].env)
    };
  }

  saveDevices(devices: DeviceState[]): void {
    this.writeJson(KEY_DEVICES, devices);
  }

  saveRules(rules: Rule[]): void {
    this.writeJson(KEY_RULES, rules);
  }

  saveLogs(logs: LogRecord[]): void {
    this.writeJson(KEY_LOGS, logs);
  }

  saveEnv(env: EnvState): void {
    this.writeJson(KEY_ENV, env);
  }

  private readJson<T>(key: string, fallback: T): T {
    if (this.pref === null) {
      return fallback;
    }
    let raw = '';
    try {
      raw = this.pref.getSync(key, '') as string;
    } catch (error) {
      return fallback;
    }
    if (raw === '') {
      return fallback;
    }
    try {
      return JSON.parse(raw) as T;
    } catch (error) {
      return fallback;
    }
  }

  private writeJson<T>(key: string, value: T): void {
    if (this.pref === null) {
      return;
    }
    try {
      this.pref.putSync(key, JSON.stringify(value));
      this.pref.flush().catch(() => {
        // 刷盘结果不阻断界面流程，失败下次变更时重试。
      });
    } catch (error) {
      // 写入失败不阻断界面流程，下次变更时重试。
    }
  }
}

export const appStore = new AppStore();
