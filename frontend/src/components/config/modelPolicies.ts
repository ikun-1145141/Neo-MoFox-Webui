/**
 * 任务级 LLM 调度策略（policy）的表单数据转换与校验。
 *
 * 策略名称、参数名、类型和默认值均来自 WebUI 后端
 * `GET /webui/api/config-model/policies`（由核心策略的 Pydantic 参数模型生成），
 * 这里只保留与表单编辑相关的通用逻辑，不再硬编码具体策略参数。
 */

import type {
  PolicyParameterSchema,
  PolicySchema,
} from '@/api/types/config'

export const DEFAULT_POLICY = 'load_balanced'

export type PolicyParamsDraft = Record<string, any>

export type PolicyValidationError =
  | { type: 'invalidWeight'; param: string; model: string }
  | {
      type: 'invalidNumber'
      param: string
      integer: boolean
      minimum: number | null
    }
  | { type: 'missingRequired'; param: string }
  | { type: 'missingSchema' }

export type PolicyValidationResult =
  | { ok: true; params: Record<string, any> }
  | { ok: false; error: PolicyValidationError }

export function isPlainObject(value: unknown): value is Record<string, any> {
  return typeof value === 'object' && value !== null && !Array.isArray(value)
}

export function uniqueModelNames(modelList: unknown): string[] {
  if (!Array.isArray(modelList)) return []
  const seen = new Set<string>()
  const result: string[] = []
  for (const item of modelList) {
    if (typeof item !== 'string') continue
    const name = item.trim()
    if (!name || seen.has(name)) continue
    seen.add(name)
    result.push(name)
  }
  return result
}

export function findPolicySchema(
  schemas: PolicySchema[],
  name: unknown
): PolicySchema | undefined {
  if (typeof name !== 'string' || !name) return undefined
  return schemas.find(schema => schema.name === name)
}

export function resolveEffectivePolicyName(
  taskPolicy: unknown,
  defaultPolicy: unknown,
  schemas: PolicySchema[]
): string {
  const taskSchema = findPolicySchema(schemas, taskPolicy)
  if (taskSchema) return taskSchema.name

  const defaultSchema = findPolicySchema(schemas, defaultPolicy)
  if (defaultSchema) return defaultSchema.name

  if (schemas.length > 0) return schemas[0].name
  if (typeof defaultPolicy === 'string' && defaultPolicy) return defaultPolicy
  return DEFAULT_POLICY
}

export function getModelWeightsParam(
  schema: PolicySchema | undefined
): PolicyParameterSchema | undefined {
  return schema?.parameters.find(param => param.kind === 'model_weights')
}

function createScalarDraftValue(param: PolicyParameterSchema, raw: unknown): any {
  if (param.kind === 'boolean') {
    return typeof raw === 'boolean' ? raw : Boolean(param.default)
  }
  if (param.kind === 'json') {
    if (raw !== undefined && raw !== null) return raw
    if (param.default !== undefined && param.default !== null) return param.default
    return {}
  }
  if (param.kind === 'number' || param.kind === 'integer') {
    if (typeof raw === 'number' || typeof raw === 'string') return raw
    return param.default !== undefined && param.default !== null ? param.default : ''
  }
  if (typeof raw === 'string') return raw
  return param.default !== undefined && param.default !== null ? String(param.default) : ''
}

/**
 * 按后端下发的策略 Schema 把已有 policy_params 规范化为表单草稿。
 * 缺失的字段用 Schema 默认值补齐，未知字段暂不丢弃，保存时会按 Schema 过滤。
 */
export function createPolicyParamsDraft(
  schema: PolicySchema | undefined,
  rawParams: unknown,
  modelNames: string[]
): PolicyParamsDraft {
  if (!schema) return {}
  const source = isPlainObject(rawParams) ? rawParams : {}
  const draft: PolicyParamsDraft = {}

  for (const param of schema.parameters) {
    const raw = source[param.key]
    if (param.kind === 'model_weights') {
      const rawWeights = isPlainObject(raw) ? raw : {}
      const weights: Record<string, any> = { ...rawWeights }
      for (const modelName of modelNames) {
        if (!(modelName in weights)) weights[modelName] = 1
      }
      draft[param.key] = weights
      continue
    }
    draft[param.key] = createScalarDraftValue(param, raw)
  }

  return draft
}

function parseNumericInput(value: unknown): number {
  if (typeof value === 'number') return value
  if (typeof value === 'string' && value.trim() !== '') return Number(value)
  return Number.NaN
}

/**
 * 按 Schema 校验表单草稿并生成最终写入 model.toml 的 policy_params。
 */
export function buildPolicyParamsPayload(
  schema: PolicySchema | undefined,
  draft: PolicyParamsDraft,
  modelNames: string[]
): PolicyValidationResult {
  if (!schema) {
    return { ok: false, error: { type: 'missingSchema' } }
  }

  const params: Record<string, any> = {}

  for (const param of schema.parameters) {
    const raw = draft[param.key]

    if (param.kind === 'model_weights') {
      if (modelNames.length === 0) continue
      const weightsDraft = isPlainObject(raw) ? raw : {}
      const weights: Record<string, number> = {}
      const minimum = param.minimum ?? 1
      for (const modelName of modelNames) {
        const rawWeight = modelName in weightsDraft ? weightsDraft[modelName] : 1
        const weight = parseNumericInput(rawWeight)
        if (!Number.isInteger(weight) || weight < minimum) {
          return {
            ok: false,
            error: { type: 'invalidWeight', param: param.key, model: modelName },
          }
        }
        weights[modelName] = weight
      }
      params[param.key] = weights
      continue
    }

    if (param.kind === 'number' || param.kind === 'integer') {
      if (raw === '' || raw === null || raw === undefined) {
        if (param.required) {
          return {
            ok: false,
            error: { type: 'missingRequired', param: param.key },
          }
        }
        continue
      }
      const value = parseNumericInput(raw)
      const minimum = param.minimum ?? null
      const integer = param.kind === 'integer'
      if (
        !Number.isFinite(value) ||
        (integer && !Number.isInteger(value)) ||
        (minimum !== null && value < minimum)
      ) {
        return {
          ok: false,
          error: {
            type: 'invalidNumber',
            param: param.key,
            integer,
            minimum,
          },
        }
      }
      params[param.key] = value
      continue
    }

    if (param.kind === 'boolean') {
      params[param.key] = Boolean(raw)
      continue
    }

    if (param.kind === 'string') {
      if (raw === '' || raw === null || raw === undefined) {
        if (param.required) {
          return {
            ok: false,
            error: { type: 'missingRequired', param: param.key },
          }
        }
        continue
      }
      params[param.key] = String(raw)
      continue
    }

    if (raw !== undefined && raw !== null && raw !== '') {
      params[param.key] = raw
    }
  }

  return { ok: true, params }
}
