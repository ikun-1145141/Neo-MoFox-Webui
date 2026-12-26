<!--
  @file ModelEditDialog.vue
  @description 模型配置编辑对话框（供应商/模型/任务通用）
  
  功能：
  - 表单式编辑配置项
  - 支持供应商、模型、任务三种类型
  - 表单验证
  - Material Design 3 样式
-->
<template>
  <Teleport to="body">
    <div v-if="isOpen" class="dialog-overlay">
      <div class="dialog-container">
        <div class="dialog-header">
          <h2>{{ title }}</h2>
          <button type="button" class="close-btn" @click="handleClose">
            <Icon icon="material-symbols:close-rounded" :size="24" />
          </button>
        </div>

        <div class="dialog-body">
          <!-- 供应商表单 -->
          <form v-if="type === 'provider'" class="edit-form" @submit.prevent="handleSubmit">
            <div class="form-field">
              <label for="provider-name">{{ t('modelEditDialog.provider.nameLabel') }} *</label>
              <input
                id="provider-name"
                v-model="formData.name"
                type="text"
                :placeholder="t('modelEditDialog.provider.namePlaceholder')"
                required
              />
            </div>

            <div class="form-field">
              <label for="provider-base-url">{{ t('modelEditDialog.provider.baseUrlLabel') }} *</label>
              <input
                id="provider-base-url"
                v-model="formData.base_url"
                type="url"
                :placeholder="t('modelEditDialog.provider.baseUrlPlaceholder')"
                required
              />
            </div>

            <div class="form-field">
              <label for="provider-api-key">{{ t('modelEditDialog.provider.apiKeyLabel') }} *</label>
              <input
                id="provider-api-key"
                v-model="formData.api_key"
                type="password"
                :placeholder="t('modelEditDialog.provider.apiKeyPlaceholder')"
                required
              />
            </div>

            <div class="form-field">
              <MdSelect
                v-model="formData.client_type"
                :label="t('modelEditDialog.provider.clientTypeLabel')"
                :options="clientTypeOptions"
              />
            </div>

            <div class="form-row">
              <div class="form-field">
                <label for="provider-max-retry">{{ t('modelEditDialog.provider.maxRetryLabel') }}</label>
                <input
                  id="provider-max-retry"
                  v-model.number="formData.max_retry"
                  type="number"
                  min="0"
                  max="10"
                  @change="formData.max_retry = clampNumber(formData.max_retry, 0, 10)"
                />
              </div>

              <div class="form-field">
                <label for="provider-timeout">{{ t('modelEditDialog.provider.timeoutLabel') }}</label>
                <input
                  id="provider-timeout"
                  v-model.number="formData.timeout"
                  type="number"
                  min="1"
                  max="300"
                  @change="formData.timeout = clampNumber(formData.timeout, 1, 300)"
                />
              </div>

              <div class="form-field">
                <label for="provider-retry-interval">{{ t('modelEditDialog.provider.retryIntervalLabel') }}</label>
                <input
                  id="provider-retry-interval"
                  v-model.number="formData.retry_interval"
                  type="number"
                  min="1"
                  max="60"
                  @change="formData.retry_interval = clampNumber(formData.retry_interval, 1, 60)"
                />
              </div>
            </div>
          </form>

          <!-- 模型表单 -->
          <form v-else-if="type === 'model'" class="edit-form" @submit.prevent="handleSubmit">
            <div class="form-field">
              <label for="model-name">{{ t('modelEditDialog.model.nameLabel') }} *</label>
              <input
                id="model-name"
                v-model="formData.name"
                type="text"
                :placeholder="t('modelEditDialog.model.namePlaceholder')"
                required
              />
            </div>

            <div class="form-field">
              <label for="model-identifier">{{ t('modelEditDialog.model.identifierLabel') }} *</label>
              <ModelIdentifierInput
                v-model="formData.model_identifier"
                :options="remoteModelOptions"
                :loading="remoteModelsLoading"
                :error="remoteModelsError"
                :notice="remoteModelsNotice"
                :reset-key="remoteProviderKey"
                @open="loadRemoteModels"
                @retry="loadRemoteModels"
                @close="cancelRemoteModels"
                @select="handleRemoteModelSelect"
              />
            </div>

            <div class="form-field">
              <label>{{ t('modelEditDialog.model.providerLabel') }} *</label>
              <p class="field-description">{{ t('modelEditDialog.model.providerDesc') }}</p>
              <MdSelect
                v-model="formData.api_provider"
                :options="providers"
                :error="!formData.api_provider ? t('modelEditDialog.model.providerError') : ''"
              />
            </div>

            <div class="form-row">
              <div class="form-field">
                <label for="model-price-in">{{ t('modelEditDialog.model.priceInLabel') }}</label>
                <input
                  id="model-price-in"
                  v-model.number="formData.price_in"
                  type="number"
                  step="0.01"
                  min="0"
                  @change="formData.price_in = clampNumber(formData.price_in, 0)"
                />
              </div>

              <div class="form-field">
                <label for="model-cache-hit-price-in">{{ t('modelEditDialog.model.cacheHitPriceInLabel') }}</label>
                <input
                  id="model-cache-hit-price-in"
                  v-model.number="formData.cache_hit_price_in"
                  type="number"
                  step="0.01"
                  min="0"
                  @change="formData.cache_hit_price_in = clampNumber(formData.cache_hit_price_in, 0)"
                />
              </div>
            </div>

            <div class="form-row">
              <div class="form-field">
                <label for="model-price-out">{{ t('modelEditDialog.model.priceOutLabel') }}</label>
                <input
                  id="model-price-out"
                  v-model.number="formData.price_out"
                  type="number"
                  step="0.01"
                  min="0"
                  @change="formData.price_out = clampNumber(formData.price_out, 0)"
                />
              </div>
            </div>

            <div class="form-field">
              <label for="model-max-context">{{ t('modelEditDialog.model.maxContextLabel') }}</label>
              <input
                id="model-max-context"
                v-model.number="formData.max_context"
                type="number"
                min="1024"
                step="1024"
                @change="formData.max_context = clampNumber(formData.max_context, 1024)"
              />
            </div>

            <div class="form-field checkbox-field">
              <label class="custom-checkbox">
                <input
                  id="model-force-stream"
                  v-model="formData.force_stream_mode"
                  type="checkbox"
                />
                <span class="checkbox-box">
                  <Icon v-show="formData.force_stream_mode" icon="material-symbols:check-rounded" :size="16" />
                </span>
                <span class="checkbox-label">{{ t('modelEditDialog.model.forceStreamLabel') }}</span>
              </label>
            </div>

            <div class="form-field checkbox-field">
              <label class="custom-checkbox">
                <input
                  id="model-tool-call-compat"
                  v-model="formData.tool_call_compat"
                  type="checkbox"
                />
                <span class="checkbox-box">
                  <Icon v-show="formData.tool_call_compat" icon="material-symbols:check-rounded" :size="16" />
                </span>
                <span class="checkbox-label">{{ t('modelEditDialog.model.toolCallCompatLabel') }}</span>
              </label>
            </div>

            <details class="advanced-section">
              <summary class="advanced-summary">
                <Icon icon="material-symbols:keyboard-arrow-right-rounded" :size="20" class="advanced-chevron" />
                <span class="advanced-title">{{ t('modelEditDialog.model.extraParamsLabel') }} / {{ t('modelEditDialog.model.httpSpecialKeysLabel') }}</span>
                <span v-if="hasModelExtraConfig" class="advanced-badge">{{ t('modelEditDialog.advancedConfigured') }}</span>
              </summary>
              <div class="advanced-body">
                <div class="form-field">
                  <label for="model-extra-params">{{ t('modelEditDialog.model.extraParamsLabel') }}</label>
                  <p class="field-description">{{ t('modelEditDialog.model.extraParamsDesc') }}</p>
                  <textarea
                    id="model-extra-params"
                    v-model="extraParamsText"
                    :placeholder="t('modelEditDialog.model.extraParamsPlaceholder')"
                    rows="4"
                  />
                  <button type="button" class="preset-btn" @click="fillToolChoiceAuto">
                    {{ t('modelEditDialog.model.toolChoiceAutoPreset') }}
                  </button>
                </div>

                <!-- HTTP 层特殊键：headers / query / body -->
                <p class="field-description section-divider">
                  {{ t('modelEditDialog.model.httpSpecialKeysDesc') }}
                </p>

                <div class="form-field">
                  <label for="model-extra-headers">{{ t('modelEditDialog.model.headersLabel') }}</label>
                  <p class="field-description">{{ t('modelEditDialog.model.headersDesc') }}</p>
                  <textarea
                    id="model-extra-headers"
                    v-model="headersText"
                    :placeholder="t('modelEditDialog.model.headersPlaceholder')"
                    rows="3"
                  />
                </div>

                <div class="form-field">
                  <label for="model-extra-query">{{ t('modelEditDialog.model.queryLabel') }}</label>
                  <p class="field-description">{{ t('modelEditDialog.model.queryDesc') }}</p>
                  <textarea
                    id="model-extra-query"
                    v-model="queryText"
                    :placeholder="t('modelEditDialog.model.queryPlaceholder')"
                    rows="3"
                  />
                </div>

                <div class="form-field">
                  <label for="model-extra-body">{{ t('modelEditDialog.model.bodyLabel') }}</label>
                  <p class="field-description">{{ t('modelEditDialog.model.bodyDesc') }}</p>
                  <textarea
                    id="model-extra-body"
                    v-model="bodyText"
                    :placeholder="t('modelEditDialog.model.bodyPlaceholder')"
                    rows="3"
                  />
                  <!-- 快捷添加服务端内置 web_search 工具（仅 DeepSeek responses 提供商可用） -->
                  <button
                    type="button"
                    class="preset-btn"
                    :class="{ 'preset-btn--disabled': !isDeepSeekProvider }"
                    :disabled="!isDeepSeekProvider"
                    :title="webSearchReason"
                    @click="fillWebSearchTool"
                  >
                    <Icon icon="material-symbols:travel-explore-rounded" :size="18" />
                    <span>{{ t('modelEditDialog.model.webSearchPreset') }}</span>
                  </button>
                </div>
              </div>
            </details>

            <div class="form-field checkbox-field">
              <label class="custom-checkbox">
                <input
                  id="model-anti-truncation"
                  v-model="formData.anti_truncation"
                  type="checkbox"
                />
                <span class="checkbox-box">
                  <Icon v-show="formData.anti_truncation" icon="material-symbols:check-rounded" :size="16" />
                </span>
                <span class="checkbox-label">{{ t('modelEditDialog.model.antiTruncLabel') }}</span>
              </label>
            </div>
          </form>

          <!-- 任务表单 -->
          <form v-else-if="type === 'task'" class="edit-form" @submit.prevent="handleSubmit">
            <div class="form-field">
              <label for="task-name">任务名称 *</label>
              <input
                id="task-name"
                v-model="formData.name"
                type="text"
                placeholder="例如: utils, vlm, embedding"
                required
                :disabled="mode === 'edit'"
              />
              <span v-if="mode === 'edit'" class="field-hint">任务名称不可修改</span>
            </div>

            <div class="form-field">
              <label for="task-models">模型列表 *</label>
              <p class="field-description">选择此任务可使用的模型（需先在"模型配置"中添加）</p>
              <div class="model-list-editor">
                <div
                  v-for="(_, idx) in formData.model_list"
                  :key="idx"
                  class="model-list-item"
                >
                  <MdSelect
                    v-model="formData.model_list[idx]"
                    :options="models"
                    placeholder="选择模型"
                  />
                  <button
                    type="button"
                    class="remove-btn"
                    @click="removeModel(Number(idx))"
                    :disabled="formData.model_list.length === 1"
                  >
                    <Icon icon="material-symbols:close-rounded" :size="18" />
                  </button>
                </div>
                <button type="button" class="add-model-btn" @click="addModel">
                  <Icon icon="material-symbols:add-rounded" :size="18" />
                  <span>{{ t('modelEditDialog.task.addModelButton') }}</span>
                </button>
              </div>
            </div>

            <details class="advanced-section">
              <summary class="advanced-summary">
                <Icon icon="material-symbols:keyboard-arrow-right-rounded" :size="20" class="advanced-chevron" />
                <span class="advanced-title">{{ t('modelEditDialog.task.policyLabel') }}</span>
                <span class="advanced-badge">{{ policyDisplayName(effectivePolicyName) }}</span>
              </summary>
              <div class="advanced-body">
                <div class="form-field">
                  <label for="task-policy">{{ t('modelEditDialog.task.policyLabel') }}</label>
                  <p class="field-description">{{ t('modelEditDialog.task.policyDesc') }}</p>
                  <MdSelect
                    :model-value="taskPolicyValue"
                    :options="policyOptions"
                    :placeholder="inheritPolicyLabel"
                    :aria-label="t('modelEditDialog.task.policyLabel')"
                    @update:model-value="handleTaskPolicyChange"
                  />
                  <span class="field-hint">{{ taskPolicyHint }}</span>
                </div>

                <div v-if="unknownTaskPolicy" class="policy-warning">
                  <Icon icon="material-symbols:warning-outline-rounded" :size="18" />
                  <span>{{ t('modelEditDialog.task.unknownPolicyHint', { policy: taskPolicyValue }) }}</span>
                </div>

                <div v-if="!effectivePolicySchema">
                  <p class="field-description policy-params-desc">
                    {{ t('modelEditDialog.task.policySchemaUnavailable') }}
                  </p>
                </div>

                <div v-else class="policy-params">
                  <h4 class="policy-params-title">{{ t('modelEditDialog.task.policyParamsTitle') }}</h4>
                  <p v-if="effectivePolicySchema.parameters.length === 0" class="field-description policy-params-desc">
                    {{ t('modelEditDialog.task.policyNoParams') }}
                  </p>
                  <template v-else>
                    <p class="field-description">{{ t('modelEditDialog.task.policyParamsHint') }}</p>
                    <div class="policy-param-list">
                      <div
                        v-for="param in effectivePolicySchema.parameters"
                        :key="param.key"
                      >
                        <template v-if="param.kind === 'model_weights'">
                          <p class="field-description">{{ t('modelEditDialog.task.weightsDesc') }}</p>
                          <p v-if="weightedModelNames.length === 0" class="field-hint">
                            {{ t('modelEditDialog.task.weightsEmpty') }}
                          </p>
                          <div v-else class="weight-list">
                            <div
                              v-for="(modelName, idx) in weightedModelNames"
                              :key="`${param.key}-${modelName}`"
                              class="weight-row"
                            >
                              <label :for="`task-weight-${param.key}-${idx}`">{{ modelName }}</label>
                              <input
                                :id="`task-weight-${param.key}-${idx}`"
                                :value="getWeightDraftValue(param.key, modelName)"
                                type="number"
                                :min="param.minimum ?? 1"
                                :step="param.step ?? 1"
                                @input="setWeightDraftValue(param.key, modelName, $event)"
                              />
                            </div>
                          </div>
                          <p v-if="getStaleWeightNames(param.key).length > 0" class="field-hint policy-stale-hint">
                            {{ t('modelEditDialog.task.staleWeightsHint', { models: getStaleWeightNames(param.key).join(', ') }) }}
                          </p>
                        </template>

                        <div
                          v-else-if="param.kind === 'number' || param.kind === 'integer'"
                          class="form-field"
                        >
                          <label :for="`task-policy-${param.key}`">
                            {{ policyParamLabel(effectivePolicySchema.name, param) }}
                            <span class="param-key">{{ param.key }}</span>
                          </label>
                          <input
                            :id="`task-policy-${param.key}`"
                            v-model.number="policyParamsDraft[param.key]"
                            type="number"
                            :min="param.minimum ?? undefined"
                            :step="param.step ?? (param.kind === 'integer' ? 1 : 'any')"
                            :placeholder="param.default !== null && param.default !== undefined ? String(param.default) : ''"
                          />
                        </div>

                        <div v-else-if="param.kind === 'boolean'" class="form-field">
                          <label class="policy-checkbox">
                            <input v-model="policyParamsDraft[param.key]" type="checkbox" />
                            <span>{{ policyParamLabel(effectivePolicySchema.name, param) }}</span>
                            <span class="param-key">{{ param.key }}</span>
                          </label>
                        </div>

                        <div v-else-if="param.kind === 'string'" class="form-field">
                          <label :for="`task-policy-${param.key}`">
                            {{ policyParamLabel(effectivePolicySchema.name, param) }}
                            <span class="param-key">{{ param.key }}</span>
                          </label>
                          <input
                            :id="`task-policy-${param.key}`"
                            v-model="policyParamsDraft[param.key]"
                            type="text"
                          />
                        </div>

                        <div v-else class="form-field">
                          <label>
                            {{ policyParamLabel(effectivePolicySchema.name, param) }}
                            <span class="param-key">{{ param.key }}</span>
                          </label>
                          <p class="field-hint">
                            {{ t('modelEditDialog.task.unsupportedParamType', { type: param.kind }) }}
                          </p>
                        </div>
                      </div>
                    </div>
                  </template>
                </div>
              </div>
            </details>

            <div class="form-row">
              <div class="form-field">
                <label for="task-max-tokens">最大 Tokens</label>
                <input
                  id="task-max-tokens"
                  v-model.number="formData.max_tokens"
                  type="number"
                  min="1"
                  step="1"
                  @change="formData.max_tokens = clampNumber(formData.max_tokens, 1)"
                />
              </div>

              <div class="form-field">
                <label for="task-temperature">温度</label>
                <input
                  id="task-temperature"
                  v-model.number="formData.temperature"
                  type="number"
                  min="0"
                  max="2"
                  step="0.1"
                  @change="formData.temperature = clampNumber(formData.temperature, 0, 2)"
                />
              </div>
            </div>
          </form>
        </div>

        <div class="dialog-footer">
          <button type="button" class="cancel-btn" @click="handleClose">
            取消
          </button>
          <button type="button" class="submit-btn" @click="handleSubmit">
            {{ mode === 'add' ? '添加' : '保存' }}
          </button>
        </div>
      </div>
    </div>
  </Teleport>
</template>

<script setup lang="ts">
import { ref, watch, computed, onBeforeUnmount } from 'vue'
import { isAxiosError } from 'axios'
import { parse as parseToml } from 'toml'
import { useI18n } from '@/utils/i18n'
import { useDialogStore } from '@/utils/dialog'
import Icon from '../common/Icon.vue'
import MdSelect from '../common/MdSelect.vue'
import ModelIdentifierInput from './ModelIdentifierInput.vue'
import { listRemoteModels } from '@/api/modules/config'
import type {
  PolicyParameterSchema,
  PolicySchema,
  RemoteModelListRequest,
  RemoteModelOption,
} from '@/api/types/config'
import { closeAllDropdowns } from '@/utils/useDropdownManager'
import { clampNumber } from '@/utils/number'
import {
  DEFAULT_POLICY,
  buildPolicyParamsPayload,
  createPolicyParamsDraft,
  findPolicySchema,
  isPlainObject,
  resolveEffectivePolicyName,
  uniqueModelNames,
  type PolicyParamsDraft,
} from './modelPolicies'

const { t } = useI18n()
const dialogStore = useDialogStore()

// 客户端类型选项（与后端 model_config 的 client_type Literal 对齐）
const clientTypeOptions = [
  { label: 'OpenAI', value: 'openai' },
  { label: 'OpenAI Responses', value: 'openai_response' },
  { label: 'Anthropic', value: 'anthropic' },
  { label: 'Gemini', value: 'gemini' },
  { label: 'Gemini (aiohttp)', value: 'aiohttp_gemini' },
  { label: 'Bedrock', value: 'bedrock' },
]

// 是否允许快捷添加服务端内置 web_search 工具（DeepSeek responses 提供商）
const isDeepSeekProvider = computed(() => !webSearchReason.value)

// 不可用时的原因（悬停提示）；可用或未选提供商时为空字符串
const webSearchReason = computed<string>(() => {
  const providerName = formData.value.api_provider || ''
  if (!providerName) {
    return ''
  }
  const info = props.providersInfo.find(
    (p: any) => String(p?.name) === providerName
  )
  const url = String(info?.base_url || '')
  const clientType = String(info?.client_type || '')
  const isDeepSeekUrl = /deepseek/i.test(url)
  const isResponses = ['openai_response', 'responses', 'openai.responses'].includes(clientType)
  const looksDeepSeek = info ? isDeepSeekUrl : /deepseek/i.test(providerName)

  if (!looksDeepSeek) {
    return t('modelEditDialog.model.webSearchReasonNotDeepSeek')
  }
  if (!isResponses) {
    return t('modelEditDialog.model.webSearchReasonNotResponses')
  }
  return ''
})

// Props
interface Props {
  isOpen: boolean
  type: 'provider' | 'model' | 'task'
  mode: 'add' | 'edit'
  data?: Record<string, any>
  providers?: string[] // 模型编辑时需要的提供商列表
  models?: string[] // 任务编辑时需要的模型列表
  providersInfo?: Record<string, any>[] // 完整提供商信息（用于识别 DeepSeek responses）
  defaultPolicy?: string // 全局默认调度策略（core.toml [llm].default_policy）
  policySchemas?: PolicySchema[] // 后端从核心策略 Pydantic 参数模型生成的参数 Schema
}

const props = withDefaults(defineProps<Props>(), {
  isOpen: false,
  type: 'provider',
  mode: 'add',
  data: () => ({}),
  providers: () => [],
  models: () => [],
  providersInfo: () => [],
  defaultPolicy: DEFAULT_POLICY,
  policySchemas: () => [],
})

// Emits
const emit = defineEmits<{
  close: []
  submit: [data: Record<string, any>]
}>()

// 表单数据
const formData = ref<Record<string, any>>({})
const extraParamsText = ref('{}')
// HTTP 层特殊键：headers/query/body，从 extra_params 中拆出独立编辑
const headersText = ref('{}')
const queryText = ref('{}')
const bodyText = ref('{}')
// 任务策略参数草稿：只在保存时校验并写入 formData.policy_params
const policyParamsDraft = ref<PolicyParamsDraft>({})

const defaultPolicyName = computed(() => {
  const schema = findPolicySchema(props.policySchemas, props.defaultPolicy)
  return schema?.name ?? props.defaultPolicy ?? DEFAULT_POLICY
})
const taskPolicyValue = computed(() =>
  typeof formData.value.policy === 'string' ? formData.value.policy : ''
)
const unknownTaskPolicy = computed(
  () =>
    props.policySchemas.length > 0 &&
    Boolean(taskPolicyValue.value) &&
    !findPolicySchema(props.policySchemas, taskPolicyValue.value)
)
const effectivePolicyName = computed(() =>
  resolveEffectivePolicyName(
    taskPolicyValue.value,
    defaultPolicyName.value,
    props.policySchemas
  )
)
const effectivePolicySchema = computed(() =>
  findPolicySchema(props.policySchemas, effectivePolicyName.value)
)
const weightedModelNames = computed(() => uniqueModelNames(formData.value.model_list))
const hasModelExtraConfig = computed(() => {
  const isNonEmpty = (text: string) => {
    const trimmed = text.trim()
    return trimmed !== '' && trimmed !== '{}'
  }
  return isNonEmpty(extraParamsText.value) ||
    isNonEmpty(headersText.value) ||
    isNonEmpty(queryText.value) ||
    isNonEmpty(bodyText.value)
})
const inheritPolicyLabel = computed(() =>
  t('modelEditDialog.task.policyInheritOption', {
    policy: policyDisplayName(defaultPolicyName.value),
  })
)
const policyOptions = computed(() => {
  const options: Array<{ label: string; value: string }> = [
    { label: inheritPolicyLabel.value, value: '' },
    ...props.policySchemas.map(schema => ({
      label: policyDisplayName(schema.name),
      value: schema.name,
    })),
  ]
  if (unknownTaskPolicy.value) {
    options.push({
      label: t('modelEditDialog.task.unknownPolicyOption', {
        policy: taskPolicyValue.value,
      }),
      value: taskPolicyValue.value,
    })
  }
  return options
})
const taskPolicyHint = computed(() => {
  if (unknownTaskPolicy.value) return ''
  if (!taskPolicyValue.value) {
    return t('modelEditDialog.task.policyInheritHint', {
      policy: policyDisplayName(defaultPolicyName.value),
    })
  }
  return policyHint(effectivePolicyName.value)
})

function policyDisplayName(name: string): string {
  const key = `modelEditDialog.task.policies.${name}`
  const translated = t(key)
  if (translated !== key) return translated
  const schema = findPolicySchema(props.policySchemas, name)
  return schema?.description || name
}

function policyHint(name: string): string {
  const key = `modelEditDialog.task.policyHints.${name}`
  const translated = t(key)
  if (translated !== key) return translated
  const schema = findPolicySchema(props.policySchemas, name)
  return schema?.description || ''
}

function policyParamLabel(policyName: string, param: PolicyParameterSchema): string {
  const key = `modelEditDialog.task.policyParams.${policyName}.${param.key}`
  const translated = t(key)
  return translated !== key ? translated : param.key
}

function getStaleWeightNames(paramKey: string): string[] {
  const draft = policyParamsDraft.value[paramKey]
  if (!isPlainObject(draft)) return []
  const selected = new Set(weightedModelNames.value)
  return Object.keys(draft).filter(name => !selected.has(name))
}

function resetPolicyParamsDraft() {
  if (props.type !== 'task') {
    policyParamsDraft.value = {}
    return
  }
  policyParamsDraft.value = createPolicyParamsDraft(
    effectivePolicySchema.value,
    formData.value.policy_params,
    weightedModelNames.value
  )
}

function handleTaskPolicyChange(value: string | number | null) {
  const next = value === null || value === undefined ? '' : String(value)
  formData.value.policy = next
  const nextName = resolveEffectivePolicyName(
    next,
    defaultPolicyName.value,
    props.policySchemas
  )
  policyParamsDraft.value = createPolicyParamsDraft(
    findPolicySchema(props.policySchemas, nextName),
    {},
    weightedModelNames.value
  )
}

function getWeightDraftValue(paramKey: string, modelName: string): number | string {
  const weights = policyParamsDraft.value[paramKey]
  if (!isPlainObject(weights)) return 1
  const value = weights[modelName]
  return typeof value === 'number' || typeof value === 'string' ? value : 1
}

function setWeightDraftValue(paramKey: string, modelName: string, event: Event) {
  const raw = (event.target as HTMLInputElement).value
  if (!isPlainObject(policyParamsDraft.value[paramKey])) {
    policyParamsDraft.value[paramKey] = {}
  }
  const weights = policyParamsDraft.value[paramKey] as Record<string, any>
  weights[modelName] = raw === '' ? '' : Number(raw)
}

// 策略 Schema 异步到达时，补全尚未初始化的参数草稿
watch(
  () => props.policySchemas,
  () => {
    if (
      props.type === 'task' &&
      props.isOpen &&
      effectivePolicySchema.value &&
      Object.keys(policyParamsDraft.value).length === 0
    ) {
      resetPolicyParamsDraft()
    }
  }
)

// 标题
const title = ref('')

// 远程列表优先使用当前页面的供应商快照，不保存配置。
const remoteModelOptions = ref<RemoteModelOption[]>([])
const remoteModelsLoading = ref(false)
const remoteModelsError = ref('')
let remoteModelsController: AbortController | null = null
let remoteModelsPending: Promise<void> | null = null
let remoteModelsGeneration = 0

const remoteProvider = computed(() => props.providersInfo.find(
  provider => String(provider?.name ?? '') === String(formData.value.api_provider ?? '')
))

const remoteModelClientTypes = new Set([
  'openai',
  'openai_response',
  'anthropic',
  'gemini',
])

const remoteModelRequest = computed<RemoteModelListRequest | null>(() => {
  const provider = remoteProvider.value
  if (!provider) return null
  const clientType = String(provider.client_type ?? '').trim().toLowerCase().replace(/-/g, '_')
  if (!remoteModelClientTypes.has(clientType)) return null
  const key = provider.api_key
  return {
    base_url: String(provider.base_url ?? '').trim(),
    api_key: Array.isArray(key)
      ? key.filter((value): value is string => typeof value === 'string')
      : typeof key === 'string' ? key : '',
    client_type: clientType as RemoteModelListRequest['client_type'],
  }
})

const remoteModelsNotice = computed(() => {
  if (!formData.value.api_provider || !remoteProvider.value) {
    return t('modelEditDialog.modelList.providerRequired')
  }
  const request = remoteModelRequest.value
  if (!request) return t('modelEditDialog.modelList.unsupported')
  const keys = Array.isArray(request.api_key) ? request.api_key : [request.api_key]
  if (!request.base_url || !keys.some(key => typeof key === 'string' && key.trim())) {
    return t('modelEditDialog.modelList.missingConfig')
  }
  return ''
})

// 仅存在组件内存中，不写入 DOM、日志或浏览器持久化存储。
const remoteProviderKey = computed(() => JSON.stringify([
  formData.value.api_provider,
  remoteProvider.value?.base_url,
  remoteProvider.value?.api_key,
  remoteProvider.value?.client_type,
]))

function cancelRemoteModels() {
  remoteModelsGeneration += 1
  remoteModelsController?.abort()
  remoteModelsController = null
  remoteModelsPending = null
  remoteModelsLoading.value = false
}

function resetRemoteModels() {
  cancelRemoteModels()
  remoteModelOptions.value = []
  remoteModelsError.value = ''
}

function loadRemoteModels(): Promise<void> {
  if (remoteModelsPending) return remoteModelsPending
  const request = remoteModelRequest.value
  if (!props.isOpen || props.type !== 'model' || !request || remoteModelsNotice.value) {
    return Promise.resolve()
  }
  const generation = ++remoteModelsGeneration
  const controller = new AbortController()
  remoteModelsController = controller
  remoteModelsLoading.value = true
  remoteModelsError.value = ''
  remoteModelOptions.value = []

  remoteModelsPending = (async () => {
    try {
      const models = await listRemoteModels(request, controller.signal)
      if (generation !== remoteModelsGeneration || controller.signal.aborted) return
      remoteModelOptions.value = models
    } catch (error: unknown) {
      if (generation !== remoteModelsGeneration || controller.signal.aborted) return
      // 全局拦截器负责 Toast；此处只提供下拉内的错误与重试入口。
      const message = isAxiosError(error)
        ? error.response?.data?.message ?? error.response?.data?.detail
        : error && typeof error === 'object' && 'message' in error ? error.message : null
      remoteModelsError.value = typeof message === 'string'
        ? message
        : t('modelEditDialog.modelList.loadFailed')
    } finally {
      if (generation === remoteModelsGeneration) {
        remoteModelsLoading.value = false
        remoteModelsController = null
        remoteModelsPending = null
      }
    }
  })()
  return remoteModelsPending
}

function handleRemoteModelSelect(option: RemoteModelOption) {
  // 只在新增、名称为空且明确选择了选项时补名；不覆盖已有别名。
  if (props.mode === 'add' && !String(formData.value.name ?? '').trim()) {
    formData.value.name = option.id
  }
}

watch(remoteProviderKey, resetRemoteModels, { flush: 'sync' })
onBeforeUnmount(resetRemoteModels)

// 监听 props 变化初始化表单
watch(
  () => [props.isOpen, props.type, props.mode, props.data],
  () => {
    resetRemoteModels()
    if (props.isOpen) {
      initForm()
    }
  },
  { immediate: true }
)

function initForm() {
  // 设置标题
  if (props.type === 'provider') {
    title.value = props.mode === 'add' ? t('modelEditDialog.provider.add') : t('modelEditDialog.provider.edit')
  } else if (props.type === 'model') {
    title.value = props.mode === 'add' ? t('modelEditDialog.model.add') : t('modelEditDialog.model.edit')
  } else {
    title.value = props.mode === 'add' ? t('modelEditDialog.task.add') : t('modelEditDialog.task.edit')
  }

  // 初始化表单数据
  if (props.mode === 'add') {
    if (props.type === 'provider') {
      formData.value = {
        name: '',
        base_url: '',
        api_key: '',
        client_type: 'openai',
        max_retry: 3,
        timeout: 30,
        retry_interval: 10,
      }
    } else if (props.type === 'model') {
      formData.value = {
        name: '',
        model_identifier: '',
        api_provider: props.providers[0] || '',
        price_in: 0.0,
        cache_hit_price_in: 0.0,
        price_out: 0.0,
        force_stream_mode: false,
        max_context: 32768,
        tool_call_compat: false,
        extra_params: {},
        anti_truncation: false,
      }
    } else {
      formData.value = {
        name: '',
        model_list: [''],
        policy: '',
        policy_params: {},
        max_tokens: 4096,
        temperature: 0.7,
      }
    }
  } else {
    // 编辑模式：复制现有数据
    formData.value = JSON.parse(JSON.stringify(props.data))
    
    // 任务类型特殊处理：确保 model_list 是数组，补齐策略字段
    if (props.type === 'task') {
      if (!Array.isArray(formData.value.model_list)) {
        formData.value.model_list = []
      }
      if (typeof formData.value.policy !== 'string') {
        formData.value.policy = ''
      }
      if (!isPlainObject(formData.value.policy_params)) {
        formData.value.policy_params = {}
      }
    }
  }

  if (props.type === 'model') {
    syncExtraParamsText()
  }
  if (props.type === 'task') {
    resetPolicyParamsDraft()
  }
}

function syncExtraParamsText() {
  const source = formData.value.extra_params
  if (!source || typeof source !== 'object') {
    extraParamsText.value = '{}'
    headersText.value = '{}'
    queryText.value = '{}'
    bodyText.value = '{}'
    return
  }

  // 拆分：headers/query/body 三个特殊键独立编辑，其余留在 extraParamsText
  const rest: Record<string, any> = {}
  for (const [k, v] of Object.entries(source)) {
    if (k === 'headers' || k === 'query' || k === 'body') continue
    rest[k] = v
  }
  extraParamsText.value = formatExtraParams(rest)
  headersText.value = formatExtraParams(source.headers)
  queryText.value = formatExtraParams(source.query)
  bodyText.value = formatExtraParams(source.body)
}

function formatExtraParams(value: Record<string, any> | undefined) {
  if (!value || Object.keys(value).length === 0) {
    return '{}'
  }

  return JSON.stringify(value, null, 2)
}

function parseExtraParamsText() {
  const text = extraParamsText.value.trim()
  if (!text) {
    return {}
  }

  try {
    return parseToml(`extra_params = ${text}`).extra_params || {}
  } catch {
    return JSON.parse(text)
  }
}

function parseSpecialField(textRef: { value: string }): Record<string, any> {
  const text = textRef.value.trim()
  if (!text || text === '{}') {
    return {}
  }
  try {
    return parseToml(`_v = ${text}`)._v || {}
  } catch {
    return JSON.parse(text)
  }
}

function fillToolChoiceAuto() {
  extraParamsText.value = '{ tool_choice = "auto" }'
}

// 快捷写入服务端内置 web_search 工具声明到 body.tools
function fillWebSearchTool() {
  if (!isDeepSeekProvider.value) return
  const existing = parseSpecialField(bodyText)
  const tools = Array.isArray(existing.tools) ? existing.tools : []
  if (!tools.some((tool: any) => tool && typeof tool === 'object' && tool.type === 'web_search')) {
    tools.push({ type: 'web_search' })
  }
  existing.tools = tools
  bodyText.value = formatExtraParams(existing)
}

// 任务：添加模型
function addModel() {
  // 关闭所有打开的下拉框
  closeAllDropdowns()

  if (!formData.value.model_list) {
    formData.value.model_list = []
  }
  formData.value.model_list.push('')
}

// 任务：移除模型
function removeModel(index: number) {
  if (formData.value.model_list && formData.value.model_list.length > 1) {
    formData.value.model_list.splice(index, 1)
  }
}

// 处理关闭
function handleClose() {
  emit('close')
}

// 处理提交
async function handleSubmit() {
  // 简单验证
  if (props.type === 'provider') {
    if (!formData.value.name || !formData.value.base_url || !formData.value.api_key) {
      await dialogStore.alert(t('modelEditDialog.errors.requiredFields'))
      return
    }
  } else if (props.type === 'model') {
    if (!formData.value.name || !formData.value.model_identifier || !formData.value.api_provider) {
      await dialogStore.alert(t('modelEditDialog.errors.requiredFields'))
      return
    }

    try {
      const baseParams = parseExtraParamsText()
      const headers = parseSpecialField(headersText)
      const query = parseSpecialField(queryText)
      const body = parseSpecialField(bodyText)

      // 把三个特殊键合并回 extra_params；非空才写入，避免无意义空字典
      formData.value.extra_params = { ...baseParams }
      if (Object.keys(headers).length > 0) {
        formData.value.extra_params.headers = headers
      }
      if (Object.keys(query).length > 0) {
        formData.value.extra_params.query = query
      }
      if (Object.keys(body).length > 0) {
        formData.value.extra_params.body = body
      }
    } catch {
      await dialogStore.alert(t('modelEditDialog.errors.invalidExtraParams'))
      return
    }
  } else if (props.type === 'task') {
    if (!formData.value.name || !formData.value.model_list || formData.value.model_list.length === 0) {
      await dialogStore.alert(t('modelEditDialog.errors.requiredFields'))
      return
    }
    // 移除空的模型名称
    formData.value.model_list = formData.value.model_list.filter((m: string) => m.trim())
    if (formData.value.model_list.length === 0) {
      await dialogStore.alert(t('modelEditDialog.errors.needOneModel'))
      return
    }

    const policyValue = taskPolicyValue.value.trim()
    if (
      policyValue &&
      props.policySchemas.length > 0 &&
      !findPolicySchema(props.policySchemas, policyValue)
    ) {
      await dialogStore.alert(
        t('modelEditDialog.errors.invalidPolicy', { policy: policyValue })
      )
      return
    }

    const effectiveName = resolveEffectivePolicyName(
      policyValue,
      defaultPolicyName.value,
      props.policySchemas
    )
    const effectiveSchema = findPolicySchema(props.policySchemas, effectiveName)
    const modelNames = uniqueModelNames(formData.value.model_list)
    const built = buildPolicyParamsPayload(
      effectiveSchema,
      policyParamsDraft.value,
      modelNames
    )
    if (!built.ok) {
      const error = built.error
      if (error.type === 'invalidWeight') {
        await dialogStore.alert(
          t('modelEditDialog.errors.invalidWeight', { model: error.model })
        )
      } else if (error.type === 'missingRequired') {
        await dialogStore.alert(
          t('modelEditDialog.errors.missingParam', { param: error.param })
        )
      } else if (error.type === 'invalidNumber') {
        const paramDef = effectiveSchema?.parameters.find(
          param => param.key === error.param
        )
        await dialogStore.alert(
          t('modelEditDialog.errors.invalidNumber', {
            param: paramDef
              ? policyParamLabel(effectiveName, paramDef)
              : error.param,
          })
        )
      } else {
        await dialogStore.alert(t('modelEditDialog.errors.policySchemaUnavailable'))
      }
      return
    }
    formData.value.policy = policyValue
    formData.value.policy_params = built.params
  }

  emit('submit', formData.value)
}
</script>

<style scoped>
.dialog-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  animation: fadeIn 0.2s;
}

@keyframes fadeIn {
  from {
    opacity: 0;
  }
  to {
    opacity: 1;
  }
}

.dialog-container {
  background: var(--md-sys-color-surface);
  border-radius: 16px;
  width: 90%;
  max-width: 600px;
  max-height: 85vh;
  display: flex;
  flex-direction: column;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.2);
  animation: slideUp 0.3s;
}

@keyframes slideUp {
  from {
    transform: translateY(20px);
    opacity: 0;
  }
  to {
    transform: translateY(0);
    opacity: 1;
  }
}

.dialog-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 24px;
  border-bottom: 1px solid var(--md-sys-color-outline-variant);
}

.dialog-header h2 {
  margin: 0;
  font-size: 20px;
  font-weight: 600;
  color: var(--md-sys-color-on-surface);
}

.close-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 40px;
  height: 40px;
  padding: 0;
  background: transparent;
  color: var(--md-sys-color-on-surface-variant);
  border: none;
  border-radius: 50%;
  cursor: pointer;
  transition: all 0.2s;
}

.close-btn:hover {
  background: var(--md-sys-color-surface-container-highest);
  color: var(--md-sys-color-on-surface);
}

.dialog-body {
  flex: 1;
  overflow-y: auto;
  padding: 24px;
}

.edit-form {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.form-field {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.form-field label {
  font-size: 14px;
  font-weight: 500;
  color: var(--md-sys-color-on-surface);
}

.form-field input[type="text"],
.form-field input[type="url"],
.form-field input[type="password"],
.form-field input[type="number"],
.form-field textarea,
.form-field select {
  padding: 12px 16px;
  font-size: 14px;
  background: var(--md-sys-color-surface-container);
  color: var(--md-sys-color-on-surface);
  border: 1px solid var(--md-sys-color-outline);
  border-radius: 8px;
  font-family: inherit;
  transition: all 0.2s;
}

.form-field input:focus,
.form-field textarea:focus,
.form-field select:focus {
  outline: none;
  border-color: var(--md-sys-color-primary);
  box-shadow: 0 0 0 2px var(--md-sys-color-primary-container);
}

.form-field input:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.form-field textarea {
  resize: vertical;
  min-height: 96px;
  line-height: 1.5;
}

.preset-btn {
  align-self: flex-start;
  padding: 8px 12px;
  font-size: 13px;
  font-weight: 500;
  background: var(--md-sys-color-secondary-container);
  color: var(--md-sys-color-on-secondary-container);
  border: none;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
  font-family: inherit;
  display: flex;
  align-items: center;
  gap: 6px;
}

.preset-btn:hover {
  background: var(--md-sys-color-secondary);
  color: var(--md-sys-color-on-secondary);
}

.preset-btn:disabled,
.preset-btn--disabled {
  opacity: 0.4;
  cursor: not-allowed;
  background: var(--md-sys-color-surface-container-high);
  color: var(--md-sys-color-on-surface-variant);
}

.preset-btn--disabled:hover {
  background: var(--md-sys-color-surface-container-high);
  color: var(--md-sys-color-on-surface-variant);
}

.field-hint {
  font-size: 12px;
  color: var(--md-sys-color-on-surface-variant);
}

.field-description {
  font-size: 13px;
  color: var(--md-sys-color-on-surface-variant);
  margin: -4px 0 4px 0;
  line-height: 1.4;
}

.section-divider {
  margin-top: 8px;
  padding-top: 8px;
  border-top: 1px dashed var(--md-sys-color-outline-variant);
  font-style: italic;
}

.form-row {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 16px;
}

.checkbox-field {
  flex-direction: row;
  align-items: center;
}

.custom-checkbox {
  display: flex;
  align-items: center;
  gap: 12px;
  cursor: pointer;
  user-select: none;
}

.custom-checkbox input[type="checkbox"] {
  position: absolute;
  opacity: 0;
  width: 0;
  height: 0;
}

.checkbox-box {
  position: relative;
  width: 20px;
  height: 20px;
  border: 2px solid var(--md-sys-color-outline);
  border-radius: 4px;
  background: var(--md-sys-color-surface);
  transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.checkbox-box :deep(svg) {
  opacity: 0;
  transform: scale(0);
  transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
  color: var(--md-sys-color-on-primary);
}

.custom-checkbox input[type="checkbox"]:checked + .checkbox-box {
  background: var(--md-sys-color-primary);
  border-color: var(--md-sys-color-primary);
}

.custom-checkbox input[type="checkbox"]:checked + .checkbox-box :deep(svg) {
  opacity: 1;
  transform: scale(1);
}

.custom-checkbox:hover .checkbox-box {
  border-color: var(--md-sys-color-primary);
  box-shadow: 0 0 0 8px var(--md-sys-color-primary-container);
}

.custom-checkbox input[type="checkbox"]:focus-visible + .checkbox-box {
  outline: 2px solid var(--md-sys-color-primary);
  outline-offset: 2px;
}

.checkbox-label {
  font-size: 14px;
  color: var(--md-sys-color-on-surface);
  margin: 0;
}

.model-list-editor {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.model-list-item {
  display: flex;
  gap: 8px;
}

.model-list-item input {
  flex: 1;
}

.remove-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  padding: 0;
  background: var(--md-sys-color-error-container);
  color: var(--md-sys-color-on-error-container);
  border: none;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
}

.remove-btn:hover:not(:disabled) {
  background: var(--md-sys-color-error);
  color: var(--md-sys-color-on-error);
}

.remove-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.add-model-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  padding: 10px 16px;
  font-size: 14px;
  font-weight: 500;
  background: var(--md-sys-color-primary-container);
  color: var(--md-sys-color-on-primary-container);
  border: none;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
  font-family: inherit;
}

.add-model-btn:hover {
  background: var(--md-sys-color-primary);
  color: var(--md-sys-color-on-primary);
}

.policy-warning {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  padding: 10px 12px;
  border-radius: 8px;
  background: var(--md-sys-color-error-container);
  color: var(--md-sys-color-on-error-container);
  font-size: 13px;
  line-height: 1.4;
}

.advanced-section {
  border: 1px solid var(--md-sys-color-outline-variant);
  border-radius: 12px;
  background: var(--md-sys-color-surface-container-low, var(--md-sys-color-surface-container));
}

.advanced-summary {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 14px;
  cursor: pointer;
  list-style: none;
  user-select: none;
  font-size: 14px;
  font-weight: 500;
  color: var(--md-sys-color-on-surface);
  border-radius: 12px;
  transition: background-color 0.2s;
}

.advanced-summary::-webkit-details-marker {
  display: none;
}

.advanced-summary:hover {
  background: color-mix(in srgb, var(--md-sys-color-on-surface) 8%, transparent);
}

.advanced-summary:focus-visible {
  outline: 2px solid var(--md-sys-color-primary);
  outline-offset: -2px;
}

.advanced-chevron {
  flex-shrink: 0;
  color: var(--md-sys-color-on-surface-variant);
  transition: transform 0.2s cubic-bezier(0.2, 0, 0, 1);
}

.advanced-section[open] .advanced-chevron {
  transform: rotate(90deg);
}

.advanced-title {
  flex: 1;
  min-width: 0;
}

.advanced-badge {
  flex-shrink: 0;
  padding: 2px 8px;
  border-radius: 8px;
  background: var(--md-sys-color-tertiary-container);
  color: var(--md-sys-color-on-tertiary-container);
  font-size: 12px;
  font-weight: 500;
}

.advanced-body {
  display: flex;
  flex-direction: column;
  gap: 16px;
  padding: 12px 14px 14px;
  border-top: 1px solid var(--md-sys-color-outline-variant);
}

.policy-params {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.policy-params-title {
  margin: 0;
  font-size: 14px;
  font-weight: 600;
  color: var(--md-sys-color-on-surface);
}

.policy-params-desc {
  margin: 0;
}

.policy-param-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 12px;
}

.param-key {
  margin-left: 4px;
  font-size: 11px;
  font-weight: 400;
  color: var(--md-sys-color-on-surface-variant);
}

.weight-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.weight-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.weight-row label {
  flex: 1;
  min-width: 0;
  overflow-wrap: anywhere;
  font-size: 14px;
  font-weight: 500;
  color: var(--md-sys-color-on-surface);
}

.weight-row input {
  width: 96px;
  flex-shrink: 0;
  padding: 10px 12px;
  font-size: 14px;
  background: var(--md-sys-color-surface-container);
  color: var(--md-sys-color-on-surface);
  border: 1px solid var(--md-sys-color-outline);
  border-radius: 8px;
  font-family: inherit;
  transition: all 0.2s;
}

.weight-row input:focus {
  outline: none;
  border-color: var(--md-sys-color-primary);
  box-shadow: 0 0 0 2px var(--md-sys-color-primary-container);
}

.policy-stale-hint {
  color: var(--md-sys-color-error);
}

.dialog-footer {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  padding: 16px 24px;
  border-top: 1px solid var(--md-sys-color-outline-variant);
}

.cancel-btn,
.submit-btn {
  padding: 10px 24px;
  font-size: 14px;
  font-weight: 500;
  border: none;
  border-radius: 20px;
  cursor: pointer;
  transition: all 0.2s;
  font-family: inherit;
}

.cancel-btn {
  background: transparent;
  color: var(--md-sys-color-on-surface-variant);
}

.cancel-btn:hover {
  background: var(--md-sys-color-surface-container-highest);
}

.submit-btn {
  background: var(--md-sys-color-primary);
  color: var(--md-sys-color-on-primary);
}

.submit-btn:hover {
  box-shadow: 0 2px 8px rgba(0, 88, 189, 0.3);
  transform: translateY(-1px);
}
</style>
