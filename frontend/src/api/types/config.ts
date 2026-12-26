/**
 * 配置管理相关类型定义
 * 对应后端 Plugin/utils/config_types.py
 */

/**
 * UI 控件类型（对应后端 FieldUIType）
 */
export type FieldUIType =
  | 'text'
  | 'textarea'
  | 'number'
  | 'boolean'
  | 'select'
  | 'multiselect'
  | 'json'
  | 'color'
  | 'file'
  | 'password'
  | 'url'
  | 'email'
  | 'slider'
  | 'date'
  | 'datetime'
  | 'time'

/**
 * 字段 Schema（对应后端 FieldSchema）
 */
export interface FieldSchema {
  key: string
  label: string
  description: string
  type: string
  default?: unknown
  input_type: string
  tag?: string
  placeholder?: string
  hint?: string
  order: number
  hidden: boolean
  disabled: boolean
  // 验证约束
  ge?: number
  le?: number
  gt?: number
  lt?: number
  min_length?: number
  max_length?: number
  pattern?: string
  // 控件特定
  choices?: unknown[]
  rows?: number
  step?: number
  // 列表配置
  item_type?: string
  item_fields?: Record<string, unknown>
  min_items?: number
  max_items?: number
  // 条件显示
  depends_on?: string
  depends_value?: unknown
}

/**
 * 配置节 Schema（对应后端 SectionSchema）
 */
export interface SectionSchema {
  name: string
  title?: string
  description?: string
  tag?: string
  fields: FieldSchema[]
  // 前端扩展字段（用于区分列表类型的节）
  is_list?: boolean
}

/**
 * 增强配置响应（对应后端 EnhancedConfigResponse）
 */
export interface EnhancedConfigResponse {
  config_type: 'bot' | 'model' | 'plugin' | 'mcp'
  config_name: string
  config_path: string
  sections: SectionSchema[]
  data: Record<string, unknown>
  plugin_name?: string
}

/**
 * 全量写入请求（对应后端 FullWriteRequest）
 */
export interface FullWriteRequest {
  config_type: 'bot' | 'model' | 'plugin' | 'mcp'
  plugin_name?: string
  data: Record<string, unknown>
}

/**
 * 增量写入请求（对应后端 PatchWriteRequest）
 */
export interface PatchWriteRequest {
  config_type: 'bot' | 'model' | 'plugin' | 'mcp'
  plugin_name?: string
  data: Record<string, unknown>
}

/** 单次测试的供应商快照，不保存到配置文件。 */
export interface ModelTestProvider {
  name: string
  base_url: string
  api_key: string | string[]
}

/** 单次测试的模型快照，不要求模型已经保存。 */
export interface ModelTestModel {
  name: string
  model_identifier: string
  api_provider: string
}

/** 模型测试类型 */
export type ModelTestType = 'chat' | 'vlm' | 'tool_call' | 'stream' | 'embedding' | 'rerank'

/**
 * 模型测试请求（对应后端 ModelTestRequest）
 * provider/model 须同时传入；均不传时兼容按名称测试已保存配置。
 */
export interface ModelTestRequest {
  provider_name: string
  model_name: string
  test_prompt: string
  timeout: number
  provider?: ModelTestProvider | null
  model?: ModelTestModel | null
  /** 测试类型：chat / vlm / tool_call / stream / embedding / rerank */
  test_type?: ModelTestType
  /** 嵌入测试的输出维度（可选，部分供应商不支持） */
  dimensions?: number | null
  /** 重排序测试返回条数（可选） */
  top_n?: number | null
}

/** 单条重排序结果（对应后端 RerankResultItem） */
export interface RerankResultItem {
  index: number
  document: string
  score: number
}

/**
 * 模型测试结果（对应后端 ModelTestResult）
 */
export interface ModelTestResult {
  success: boolean
  response_text?: string | null
  latency_ms?: number | null
  error_message?: string | null
  model_identifier: string
  provider_base_url: string
  test_type?: ModelTestType
  dimensions?: number | null
  embedding_preview?: number[] | null
  tool_calls?: string[] | null
  rerank_results?: RerankResultItem[] | null
}

export interface McpTestRequest {
  server_type: 'stdio' | 'sse' | 'streamable'
  name: string
  config: Record<string, unknown> | string
  timeout: number
}

export interface McpTestResult {
  success: boolean
  message: string
  detail?: string | null
  latency_ms?: number | null
}

/**
 * 插件配置条目（对应后端 PluginConfigEntry）
 */
export interface PluginConfigEntry {
  plugin_name: string
  config_name: string
  config_path: string
  config_description: string
  is_loaded: boolean
}
/** 调度策略参数类型（对应后端 PolicyParameterSchema.kind）。 */
export type PolicyParameterKind =
  | 'integer'
  | 'number'
  | 'boolean'
  | 'string'
  | 'model_weights'
  | 'json'

/** 调度策略参数模型字段的 Schema。 */
export interface PolicyParameterSchema {
  key: string
  kind: PolicyParameterKind
  default?: unknown
  required: boolean
  annotation: string
  minimum?: number | null
  step?: number | null
}

/** 单个调度策略及其可配置参数。 */
export interface PolicySchema {
  name: string
  description?: string
  parameters: PolicyParameterSchema[]
}

/** 核心模型客户端支持自动枚举的协议类型，不限制供应商配置中已有的其他类型。 */
export type RemoteModelClientType =
  | 'openai'
  | 'openai_response'
  | 'anthropic'
  | 'gemini'

/** 远程模型列表请求，对应后端 RemoteModelListRequest。 */
export interface RemoteModelListRequest {
  base_url: string
  api_key: string | string[]
  client_type: RemoteModelClientType
}

/** 远程模型选项，对应后端 RemoteModelOption。 */
export interface RemoteModelOption {
  id: string
  display_name: string | null
}
