<!--
  @file ModelConfigEditor.vue
  @description 模型配置专用编辑器
  
  功能：
  - 顶栏标签切换：供应商配置、模型配置、任务配置
  - 列表式管理：添加/编辑/删除配置项
  - 代码模式：切换到 TOML 编辑器
  - 测试功能：供应商和模型连通性测试
  - Material Design 3 样式
-->
<template>
  <div class="model-config-editor">
    <!-- 工具栏 -->
    <div class="editor-toolbar">
      <div class="toolbar-left">
        <h2 class="config-title">{{ title }}</h2>
        <span v-if="configPath" class="config-path">{{ configPath }}</span>
      </div>

      <div class="toolbar-right">
        <!-- 模式切换按钮 -->
        <button
          type="button"
          class="mode-toggle-btn"
          @click="toggleEditMode"
          :title="isCodeMode ? t('configEditor.modeToggle.toForm') : t('configEditor.modeToggle.toCode')"
        >
          <Icon
            :icon="isCodeMode ? 'material-symbols:edit-note-rounded' : 'material-symbols:code-rounded'"
            :size="20"
          />
          <span>{{ isCodeMode ? t('configEditor.modeToggle.formLabel') : t('configEditor.modeToggle.codeLabel') }}</span>
        </button>

        <!-- 保存按钮 -->
        <button
          type="button"
          class="save-btn"
          @click="handleSave"
          :disabled="isSaving || !hasChanges"
          :title="hasChanges ? t('configEditor.save.hasChanges') : t('configEditor.save.noChanges')"
        >
          <Icon
            v-if="!isSaving"
            icon="material-symbols:save-outline-rounded"
            :size="20"
          />
          <Icon
            v-else
            icon="material-symbols:progress-activity"
            :size="20"
            class="spinning"
          />
          <span>{{ isSaving ? t('configEditor.save.saving') : t('configEditor.save.button') }}</span>
        </button>
      </div>
    </div>

    <!-- 编辑器内容 -->
    <div class="editor-content">
      <!-- 代码模式 -->
      <TomlEditor
        v-if="isCodeMode"
        v-model="codeContent"
        :readonly="readonly"
      />

      <!-- 表单模式 -->
      <div v-else class="form-mode">
        <!-- 顶部标签栏 -->
        <div class="tab-bar">
          <button
            v-for="tab in tabs"
            :key="tab.key"
            type="button"
            class="tab-button"
            :class="{ active: activeTab === tab.key }"
            @click="activeTab = tab.key"
          >
            <Icon :icon="tab.icon" :size="20" />
            <span>{{ tab.label }}</span>
          </button>
        </div>

        <!-- 标签内容 -->
        <div class="tab-content">
          <!-- 供应商配置 -->
          <div v-if="activeTab === 'providers'" class="config-section">
            <div class="section-header">
              <h3>{{ t('modelConfigEditor.providers.title') }}</h3>
            </div>
            <div class="sticky-action-row">
              <button type="button" class="add-btn" @click="addProvider">
                <Icon icon="material-symbols:add-rounded" :size="20" />
                <span>{{ t('modelConfigEditor.actions.add') }}</span>
              </button>
            </div>

            <div class="config-list">
              <div
                v-for="(provider, idx) in localData.api_providers"
                :key="idx"
                class="config-card provider-card"
              >
                <div class="card-header">
                  <div class="card-title">
                    <Icon icon="material-symbols:cloud-rounded" :size="24" />
                    <span>{{ provider.name || t('modelConfigEditor.providers.name') }}</span>
                  </div>
                  <div class="card-actions">
                    <button type="button" class="icon-btn" @click="testProvider(provider, String(idx))" :disabled="testingProviders.has(String(idx))" :title="t('modelConfigEditor.actions.test')">
                      <Icon v-if="!testingProviders.has(String(idx))" icon="material-symbols:play-arrow-rounded" :size="20" />
                      <Icon v-else icon="material-symbols:progress-activity" :size="20" class="spinning" />
                    </button>
                    <button type="button" class="icon-btn" @click="editProvider(idx)" :title="t('modelConfigEditor.actions.edit')">
                      <Icon icon="material-symbols:edit-outline-rounded" :size="20" />
                    </button>
                    <button type="button" class="icon-btn danger" @click="deleteProvider(idx)" :title="t('modelConfigEditor.actions.delete')">
                      <Icon icon="material-symbols:delete-outline-rounded" :size="20" />
                    </button>
                  </div>
                </div>

                <div class="card-body">
                  <div class="info-grid">
                    <div class="info-item">
                      <span class="label">{{ t('modelConfigEditor.providers.baseUrl') }}</span>
                      <span class="value">{{ provider.base_url }}</span>
                    </div>
                    <div class="info-item">
                      <span class="label">{{ t('modelConfigEditor.providers.clientType') }}</span>
                      <span class="value">{{ provider.client_type }}</span>
                    </div>
                    <div class="info-item">
                      <span class="label">{{ t('modelConfigEditor.providers.timeout') }}</span>
                      <span class="value">{{ provider.timeout }}s</span>
                    </div>
                    <div class="info-item">
                      <span class="label">{{ t('modelConfigEditor.providers.maxRetry') }}</span>
                      <span class="value">{{ provider.max_retry }}</span>
                    </div>
                  </div>

                  <!-- 测试结果 -->
                  <div v-if="testResults.providers.has(String(idx))" class="test-result" :class="testResults.providers.get(String(idx))!.success ? 'success' : 'error'">
                    <Icon :icon="testResults.providers.get(String(idx))!.success ? 'material-symbols:check-circle-outline-rounded' : 'material-symbols:error-outline-rounded'" :size="18" />
                    <span>{{ testResults.providers.get(String(idx))!.message }}</span>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- 模型配置 -->
          <div v-if="activeTab === 'models'" class="config-section models-section">
            <div class="section-header">
              <h3>{{ t('modelConfigEditor.models.title') }}</h3>
            </div>
            <div class="sticky-action-row">
              <button type="button" class="add-btn" @click="addModel">
                <Icon icon="material-symbols:add-rounded" :size="20" />
                <span>{{ t('modelConfigEditor.actions.add') }}</span>
              </button>
            </div>

            <div class="config-list">
              <div
                v-for="(model, idx) in localData.models"
                :key="idx"
                class="config-card model-card"
              >
                <div class="card-header">
                  <div class="card-title">
                    <Icon icon="material-symbols:smart-toy-outline-rounded" :size="24" />
                    <span>{{ model.name || t('modelConfigEditor.models.name') }}</span>
                  </div>
                  <div class="card-actions">
                    <button type="button" class="icon-btn" @click="openModelTestDialog(model, String(idx))" :title="t('modelConfigEditor.actions.test')">
                      <Icon icon="material-symbols:science-outline-rounded" :size="20" />
                    </button>
                    <button type="button" class="icon-btn" @click="editModel(idx)" :title="t('modelConfigEditor.actions.edit')">
                      <Icon icon="material-symbols:edit-outline-rounded" :size="20" />
                    </button>
                    <button type="button" class="icon-btn danger" @click="deleteModel(idx)" :title="t('modelConfigEditor.actions.delete')">
                      <Icon icon="material-symbols:delete-outline-rounded" :size="20" />
                    </button>
                  </div>
                </div>

                <div class="card-body">
                  <div class="info-grid">
                    <div class="info-item">
                      <span class="label">{{ t('modelConfigEditor.models.modelName') }}</span>
                      <span class="value">{{ model.model_identifier }}</span>
                    </div>
                    <div class="info-item">
                      <span class="label">{{ t('modelConfigEditor.models.provider') }}</span>
                      <span class="value">{{ model.api_provider }}</span>
                    </div>
                    <div class="info-item">
                      <span class="label">{{ t('modelConfigEditor.models.inputPrice') }}</span>
                      <span class="value">¥{{ model.price_in }}/M tokens</span>
                    </div>
                    <div class="info-item">
                      <span class="label">{{ t('modelConfigEditor.models.outputPrice') }}</span>
                      <span class="value">¥{{ model.price_out }}/M tokens</span>
                    </div>
                    <div class="info-item">
                      <span class="label">{{ t('modelConfigEditor.models.contextLength') }}</span>
                      <span class="value">{{ model.max_context }} tokens</span>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- 任务配置 -->
          <div v-if="activeTab === 'tasks'" class="config-section">
            <div class="section-header">
              <h3>{{ t('modelConfigEditor.tasks.title') }}</h3>
            </div>

            <div class="config-list">
              <div
                v-for="(task, tname) in localData.model_tasks"
                :key="tname"
                class="config-card task-card"
              >
                <div class="card-header">
                  <div class="card-title">
                    <Icon icon="material-symbols:task-alt-rounded" :size="24" />
                    <span>{{ tname }}</span>
                  </div>
                  <div class="card-actions">
                    <button type="button" class="icon-btn" @click="editTask(String(tname))" :title="t('modelConfigEditor.actions.edit')">
                      <Icon icon="material-symbols:edit-outline-rounded" :size="20" />
                    </button>
                    <button type="button" class="icon-btn danger" @click="deleteTask(String(tname))" :title="t('modelConfigEditor.actions.delete')">
                      <Icon icon="material-symbols:delete-outline-rounded" :size="20" />
                    </button>
                  </div>
                </div>

                <div class="card-body">
                  <div class="info-grid">
                    <div class="info-item">
                      <span class="label">{{ t('modelConfigEditor.tasks.modelList') }}</span>
                      <span class="value">{{ (task as any).model_list?.join(', ') || '-' }}</span>
                    </div>
                    <div class="info-item">
                      <span class="label">{{ t('modelConfigEditor.tasks.policy') }}</span>
                      <span class="value">{{ taskPolicyText(task) }}</span>
                    </div>
                    <div class="info-item">
                      <span class="label">{{ t('modelConfigEditor.tasks.policyParams') }}</span>
                      <span class="value">{{ taskPolicyParamsText(task) }}</span>
                    </div>
                    <div class="info-item">
                      <span class="label">{{ t('modelConfigEditor.tasks.maxTokens') }}</span>
                      <span class="value">{{ (task as any).max_tokens || '-' }}</span>
                    </div>
                    <div class="info-item">
                      <span class="label">{{ t('modelConfigEditor.tasks.temperature') }}</span>
                      <span class="value">{{ (task as any).temperature || '-' }}</span>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 错误提示 -->
    <div v-if="errorMessage" class="error-banner">
      <Icon icon="material-symbols:error-outline-rounded" :size="20" />
      <span>{{ errorMessage }}</span>
      <button type="button" @click="errorMessage = ''" class="close-btn">
        <Icon icon="material-symbols:close-rounded" :size="16" />
      </button>
    </div>

    <!-- 编辑对话框 -->
    <ModelEditDialog
      :is-open="dialog.isOpen"
      :type="dialog.type"
      :mode="dialog.mode"
      :data="dialog.data"
      :providers="providerNames"
      :providers-info="localData.api_providers"
      :models="modelNames"
      :default-policy="defaultPolicyName"
      :policy-schemas="policySchemas"
      @close="closeDialog"
      @submit="handleDialogSubmit"
    />

    <!-- 模型测试对话框 -->
    <ModelTestDialog
      :is-open="testDialog.isOpen"
      :model="testDialog.model"
      :providers="testDialog.providers"
      :timeout="30"
      @close="closeModelTestDialog"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch, onMounted } from 'vue'
import { parse as parseToml } from 'toml'
import { useI18n } from '@/utils/i18n'
import { useDialogStore } from '@/utils/dialog'
import Icon from '../common/Icon.vue'
import TomlEditor from './TomlEditor.vue'
import ModelEditDialog from './ModelEditDialog.vue'
import ModelTestDialog from './ModelTestDialog.vue'
import { getRawConfig, listPolicies } from '@/api/modules/config'
import type {
  ModelTestModel,
  ModelTestProvider,
  PolicySchema,
  SectionSchema,
} from '@/api/types/config'
import {
  DEFAULT_POLICY,
  findPolicySchema,
  getModelWeightsParam,
  isPlainObject,
  resolveEffectivePolicyName,
} from './modelPolicies'

const { t } = useI18n()
const dialogStore = useDialogStore()

// Props
interface Props {
  title: string
  configPath?: string
  schema: SectionSchema[]
  modelValue: Record<string, any>
  readonly?: boolean
  defaultPolicy?: string
}

const props = withDefaults(defineProps<Props>(), {
  readonly: false,
  defaultPolicy: DEFAULT_POLICY,
})

const policySchemas = ref<PolicySchema[]>([])

const defaultPolicyName = computed(() => {
  const schema = findPolicySchema(policySchemas.value, props.defaultPolicy)
  return schema?.name ?? props.defaultPolicy ?? DEFAULT_POLICY
})

function policyDisplayName(name: string): string {
  const key = `modelEditDialog.task.policies.${name}`
  const translated = t(key)
  if (translated !== key) return translated
  const schema = findPolicySchema(policySchemas.value, name)
  return schema?.description || name
}

function taskEffectivePolicy(task: any): string {
  return resolveEffectivePolicyName(
    task?.policy,
    defaultPolicyName.value,
    policySchemas.value
  )
}

function taskPolicyText(task: any): string {
  const explicit = typeof task?.policy === 'string' ? task.policy : ''
  const effective = taskEffectivePolicy(task)
  const name = policyDisplayName(effective)
  return explicit
    ? name
    : t('modelConfigEditor.tasks.inheritedPolicy', { policy: name })
}

function taskPolicyParamsText(task: any): string {
  const policy = taskEffectivePolicy(task)
  const schema = findPolicySchema(policySchemas.value, policy)
  const params = isPlainObject(task?.policy_params) ? task.policy_params : {}

  if (!schema) {
    return Object.keys(params).length > 0
      ? t('modelConfigEditor.tasks.customParams')
      : t('modelConfigEditor.tasks.defaultParams')
  }
  if (schema.parameters.length === 0) return '-'

  const weightsParam = getModelWeightsParam(schema)
  if (weightsParam) {
    const weights = isPlainObject(params[weightsParam.key]) ? params[weightsParam.key] : {}
    const entries = Object.entries(weights)
    if (entries.length === 0) {
      return t('modelConfigEditor.tasks.defaultParams')
    }
    return entries
      .map(([model, weight]) =>
        t('modelConfigEditor.tasks.weightItem', {
          model,
          weight: String(weight),
        })
      )
      .join(', ')
  }

  return Object.keys(params).length > 0
    ? t('modelConfigEditor.tasks.customParams')
    : t('modelConfigEditor.tasks.defaultParams')
}

// Emits
const emit = defineEmits<{
  'update:modelValue': [value: Record<string, any>]
  save: [data: Record<string, any>]
}>()

// ===== 状态管理 =====

// 编辑模式
const isCodeMode = ref(false)

// 当前激活的标签
const activeTab = ref<'providers' | 'models' | 'tasks'>('providers')

// 标签定义
const tabs = computed(() => [
  { key: 'providers' as const, label: t('modelConfigEditor.tabs.providers'), icon: 'material-symbols:cloud-rounded' },
  { key: 'models' as const, label: t('modelConfigEditor.tabs.models'), icon: 'material-symbols:smart-toy-outline-rounded' },
  { key: 'tasks' as const, label: t('modelConfigEditor.tabs.tasks'), icon: 'material-symbols:task-alt-rounded' },
])

// 本地数据（表单数据）
const localData = ref<Record<string, any>>({
  api_providers: [],
  models: [],
  model_tasks: {},
  ...props.modelValue,
})

// 代码内容
const codeContent = ref('')

// 原始代码内容（用于代码模式检测变更）
const originalCodeContent = ref('')

// 原始数据
const originalData = ref<Record<string, any>>({})

// 保存状态
const isSaving = ref(false)
const errorMessage = ref('')

// 测试状态（供应商为本地检查；模型测试交由测试弹窗处理）
const testingProviders = ref(new Set<string>())
const testResults = ref<{
  providers: Map<string, { success: boolean; message: string }>
}>({
  providers: new Map(),
})

// 测试对话框状态
const testDialog = ref<{
  isOpen: boolean
  model: ModelTestModel | null
  providers: ModelTestProvider[]
}>({
  isOpen: false,
  model: null,
  providers: [],
})

// 是否有变更
const hasChanges = computed(() => {
  if (isCodeMode.value) {
    return codeContent.value !== originalCodeContent.value
  }

  return JSON.stringify(localData.value) !== JSON.stringify(originalData.value)
})

// 提供商名称列表
const providerNames = computed(() => {
  return localData.value.api_providers?.map((p: any) => p.name) || []
})

// 模型名称列表
const modelNames = computed(() => {
  return localData.value.models?.map((m: any) => m.name) || []
})

// 对话框状态
const dialog = ref<{
  isOpen: boolean
  type: 'provider' | 'model' | 'task'
  mode: 'add' | 'edit'
  data: Record<string, any>
  editIndex?: number | string
}>({
  isOpen: false,
  type: 'provider',
  mode: 'add',
  data: {},
})

// ===== 初始化 =====

// 初始化时加载原始 TOML
onMounted(async () => {
  console.log('[ModelConfigEditor] 组件挂载，开始加载原始 TOML')
  try {
    const rawToml = await getRawConfig('model')
    codeContent.value = rawToml
    originalCodeContent.value = rawToml
    console.log('[ModelConfigEditor] 原始 TOML 加载成功，长度:', rawToml.length)
  } catch (error: any) {
    console.error('[ModelConfigEditor] 加载原始 TOML 失败:', error)
    errorMessage.value = error.message
  }

  try {
    policySchemas.value = await listPolicies()
  } catch (error) {
    console.error('[ModelConfigEditor] 加载调度策略 Schema 失败:', error)
  }
})

watch(
  () => props.modelValue,
  (newValue) => {
    console.log('[ModelConfigEditor] props.modelValue 变化:', {
      newValueKeys: Object.keys(newValue),
      providersCount: newValue.api_providers?.length,
      modelsCount: newValue.models?.length,
    })
    
    // 深拷贝以避免共享引用
    localData.value = JSON.parse(JSON.stringify({
      api_providers: [],
      models: [],
      model_tasks: {},
      ...newValue,
    }))
    originalData.value = JSON.parse(JSON.stringify(localData.value))
    
    console.log('[ModelConfigEditor] 已更新 localData 和 originalData（深拷贝）')
  },
  { immediate: true, deep: true }
)

// ===== 模式切换 =====

async function toggleEditMode() {
  if (isCodeMode.value) {
    // 从代码模式切换到表单模式
    try {
      const parsed = parseToml(codeContent.value)
      localData.value = {
        api_providers: [],
        models: [],
        model_tasks: {},
        ...parsed,
      }
      errorMessage.value = ''
      isCodeMode.value = false
    } catch (error: any) {
      errorMessage.value = `TOML 解析失败: ${error.message}`
    }
  } else {
    // 从表单模式切换到代码模式
    try {
      // 从后端重新加载原始 TOML
      const rawToml = await getRawConfig('model')
      codeContent.value = rawToml
      originalCodeContent.value = rawToml
      errorMessage.value = ''
      isCodeMode.value = true
    } catch (error: any) {
      errorMessage.value = `加载原始 TOML 失败: ${error.message}`
    }
  }
}

// ===== 保存 =====

async function handleSave() {
  console.log('[ModelConfigEditor] handleSave 被调用', {
    isSaving: isSaving.value,
    hasChanges: hasChanges.value,
    isCodeMode: isCodeMode.value,
  })

  if (isSaving.value || !hasChanges.value) {
    console.log('[ModelConfigEditor] 保存被阻止:', {
      reason: isSaving.value ? '正在保存中' : '没有变更',
    })
    return
  }

  try {
    isSaving.value = true
    errorMessage.value = ''

    let dataToSave: Record<string, any>

    if (isCodeMode.value) {
      try {
        dataToSave = parseToml(codeContent.value)
        console.log('[ModelConfigEditor] 代码模式: TOML 解析成功')
      } catch (error: any) {
        console.error('[ModelConfigEditor] TOML 解析失败:', error)
        errorMessage.value = `TOML 格式错误: ${error.message}`
        return
      }
    } else {
      dataToSave = localData.value
      console.log('[ModelConfigEditor] 表单模式: 使用 localData', {
        providersCount: dataToSave.api_providers?.length,
        modelsCount: dataToSave.models?.length,
        tasksCount: Object.keys(dataToSave.model_tasks || {}).length,
      })
    }

    console.log('[ModelConfigEditor] 准备发出 save 事件:', {
      dataKeys: Object.keys(dataToSave),
    })

    // 只发出 save 事件，不发出 update:modelValue
    // 父组件保存成功后会更新 props.modelValue，触发 watch，更新 originalData
    emit('save', dataToSave)
    if (isCodeMode.value) {
      originalCodeContent.value = codeContent.value
    }
    
    console.log('[ModelConfigEditor] save 事件已发出')
  } catch (error: any) {
    console.error('[ModelConfigEditor] 保存过程出错:', error)
    errorMessage.value = `保存失败: ${error.message}`
  } finally {
    isSaving.value = false
  }
}

// ===== 供应商管理 =====

function addProvider() {
  dialog.value = {
    isOpen: true,
    type: 'provider',
    mode: 'add',
    data: {},
  }
}

function editProvider(index: string | number) {
  const idx = Number(index)
  dialog.value = {
    isOpen: true,
    type: 'provider',
    mode: 'edit',
    data: localData.value.api_providers[idx],
    editIndex: idx,
  }
}

async function deleteProvider(index: string | number) {
  const confirmed = await dialogStore.confirm(t('modelConfigEditor.providers.deleteConfirm'))
  if (confirmed) {
    localData.value.api_providers.splice(Number(index), 1)
  }
}

async function testProvider(provider: any, index: string | number) {
  const idx = String(index)
  if (testingProviders.value.has(idx)) return

  try {
    testingProviders.value.add(idx)
    testResults.value.providers.delete(idx)

    // 简单测试：检查是否有对应的模型
    const hasModels = localData.value.models.some((m: any) => m.api_provider === provider.name)

    if (!hasModels) {
      testResults.value.providers.set(idx, {
        success: false,
        message: t('modelConfigEditor.test.providerNoModels'),
      })
    } else {
      testResults.value.providers.set(idx, {
        success: true,
        message: t('modelConfigEditor.test.providerHasModels', { count: localData.value.models.filter((m: any) => m.api_provider === provider.name).length.toString() }),
      })
    }
  } catch (error: any) {
    testResults.value.providers.set(idx, {
      success: false,
      message: error.message || t('modelConfigEditor.test.failed'),
    })
  } finally {
    testingProviders.value.delete(idx)
  }
}

// ===== 模型管理 =====

function addModel() {
  dialog.value = {
    isOpen: true,
    type: 'model',
    mode: 'add',
    data: {},
  }
}

function editModel(index: string | number) {
  const idx = Number(index)
  dialog.value = {
    isOpen: true,
    type: 'model',
    mode: 'edit',
    data: localData.value.models[idx],
    editIndex: idx,
  }
}

async function deleteModel(index: string | number) {
  const confirmed = await dialogStore.confirm(t('modelConfigEditor.models.deleteConfirm'))
  if (confirmed) {
    localData.value.models.splice(Number(index), 1)
  }
}

// 打开模型测试弹窗
function openModelTestDialog(model: any, _index?: string | number) {
  testDialog.value = {
    isOpen: true,
    model: JSON.parse(JSON.stringify(model)),
    providers: JSON.parse(JSON.stringify(localData.value.api_providers || [])),
  }
}

function closeModelTestDialog() {
  testDialog.value.isOpen = false
}

// ===== 任务管理 =====

function editTask(taskName: string) {
  const taskData = localData.value.model_tasks[taskName]
  dialog.value = {
    isOpen: true,
    type: 'task',
    mode: 'edit',
    data: { name: taskName, ...taskData },
    editIndex: taskName,
  }
}

async function deleteTask(taskName: string) {
  const confirmed = await dialogStore.confirm(t('modelConfigEditor.tasks.deleteConfirm', { name: taskName }))
  if (confirmed) {
    delete localData.value.model_tasks[taskName]
  }
}

// ===== 对话框管理 =====

function closeDialog() {
  dialog.value.isOpen = false
}

function handleDialogSubmit(data: Record<string, any>) {
  console.log('[ModelConfigEditor] handleDialogSubmit 被调用:', {
    type: dialog.value.type,
    mode: dialog.value.mode,
    data,
  })

  if (dialog.value.type === 'provider') {
    if (dialog.value.mode === 'add') {
      localData.value.api_providers.push(data)
      console.log('[ModelConfigEditor] 添加供应商成功')
    } else {
      const idx = dialog.value.editIndex as number
      localData.value.api_providers[idx] = data
      console.log('[ModelConfigEditor] 编辑供应商成功, index:', idx)
    }
  } else if (dialog.value.type === 'model') {
    if (dialog.value.mode === 'add') {
      localData.value.models.push(data)
      console.log('[ModelConfigEditor] 添加模型成功')
    } else {
      const idx = dialog.value.editIndex as number
      localData.value.models[idx] = data
      console.log('[ModelConfigEditor] 编辑模型成功, index:', idx)
    }
  } else if (dialog.value.type === 'task') {
    const taskName = data.name
    const { name, ...taskData } = data
    
    // 只支持编辑模式
    if (dialog.value.mode === 'edit') {
      localData.value.model_tasks[taskName] = taskData
      console.log('[ModelConfigEditor] 编辑任务成功:', taskName)
    }
  }
  
  console.log('[ModelConfigEditor] 对话框提交后 localData 状态:', {
    providersCount: localData.value.api_providers?.length,
    modelsCount: localData.value.models?.length,
    tasksCount: Object.keys(localData.value.model_tasks || {}).length,
  })
  
  closeDialog()
}
</script>

<style scoped>
.model-config-editor {
  display: flex;
  flex-direction: column;
  height: 100%;
  background: transparent;
}

/* ===== 工具栏 ===== */
.editor-toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 24px;
  background: color-mix(in srgb, var(--md-sys-color-surface) 75%, transparent);
  backdrop-filter: blur(12px);
  border-bottom: 1px solid var(--md-sys-color-outline-variant);
}

.toolbar-left {
  display: flex;
  align-items: center;
  gap: 12px;
}

.config-title {
  margin: 0;
  font-size: 20px;
  font-weight: 600;
  color: var(--md-sys-color-on-surface);
}

.config-path {
  font-size: 12px;
  color: var(--md-sys-color-outline);
  padding: 4px 8px;
  background: var(--md-sys-color-surface-container);
  border-radius: 4px;
}

.toolbar-right {
  display: flex;
  gap: 12px;
}

.mode-toggle-btn,
.save-btn {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 10px 16px;
  font-size: 14px;
  font-weight: 500;
  border: none;
  border-radius: 20px;
  cursor: pointer;
  transition: all 0.2s;
  font-family: inherit;
}

.mode-toggle-btn {
  background: var(--md-sys-color-secondary-container);
  color: var(--md-sys-color-on-secondary-container);
}

.mode-toggle-btn:hover {
  background: var(--md-sys-color-secondary);
  color: var(--md-sys-color-on-secondary);
  transform: translateY(-1px);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
}

.save-btn {
  background: var(--md-sys-color-primary);
  color: var(--md-sys-color-on-primary);
}

.save-btn:hover:not(:disabled) {
  background: var(--md-sys-color-primary-container);
  color: var(--md-sys-color-on-primary-container);
  transform: translateY(-1px);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
}

.save-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

/* ===== 编辑器内容 ===== */
.editor-content {
  flex: 1;
  overflow-y: auto;
  overflow-x: hidden;
  min-height: 0;
  display: flex;
  flex-direction: column;
  backdrop-filter: blur(16px);
}

/* ===== 表单模式 ===== */
.form-mode {
  display: flex;
  flex-direction: column;
  height: 100%;
}

.tab-bar {
  display: flex;
  background: color-mix(in srgb, var(--md-sys-color-surface) 80%, transparent);
  backdrop-filter: blur(16px);
  border-bottom: 1px solid var(--md-sys-color-outline-variant);
  padding: 0 24px;
}

.tab-button {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 14px 20px;
  font-size: 14px;
  font-weight: 500;
  background: transparent;
  color: var(--md-sys-color-on-surface-variant);
  border: none;
  border-bottom: 2px solid transparent;
  cursor: pointer;
  transition: all 0.2s;
  font-family: inherit;
  position: relative;
}

.tab-button:hover {
  background: var(--md-sys-color-surface-container);
  color: var(--md-sys-color-on-surface);
}

.tab-button.active {
  color: var(--md-sys-color-primary);
  border-bottom-color: var(--md-sys-color-primary);
}

/* ===== 标签内容 ===== */
.tab-content {
  flex: 1;
  overflow-y: auto;
  padding: 24px;
  background: color-mix(in srgb, var(--md-sys-color-surface) 80%, transparent);
  backdrop-filter: blur(16px);
}

.config-section {
  max-width: 1200px;
  margin: 0 auto;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.sticky-action-row {
  position: sticky;
  top: 8px;
  z-index: 1;
  display: flex;
  justify-content: flex-end;
  margin-top: -30px;
  margin-right: -100px;
  margin-bottom: 20px;
  pointer-events: none;
}

.sticky-action-row .add-btn {
  pointer-events: auto;
}

.section-header h3 {
  margin: 0;
  font-size: 18px;
  font-weight: 600;
  color: var(--md-sys-color-on-surface);
}

.add-btn {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 10px 16px;
  font-size: 14px;
  font-weight: 500;
  background: var(--md-sys-color-primary-container);
  color: var(--md-sys-color-on-primary-container);
  border: none;
  border-radius: 20px;
  cursor: pointer;
  transition: all 0.2s;
  font-family: inherit;
}

.add-btn:hover {
  background: var(--md-sys-color-primary);
  color: var(--md-sys-color-on-primary);
  transform: translateY(-1px);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
}

/* ===== 配置列表 ===== */
.config-list {
  display: grid;
  gap: 16px;
}

.config-card {
  background: var(--md-sys-color-surface-container);
  border: 1px solid var(--md-sys-color-outline-variant);
  border-radius: 12px;
  padding: 20px;
  transition: all 0.2s;
}

.config-card:hover {
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
  transform: translateY(-2px);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.card-title {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 16px;
  font-weight: 600;
  color: var(--md-sys-color-on-surface);
}

.card-actions {
  display: flex;
  gap: 8px;
}

.icon-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  padding: 0;
  background: var(--md-sys-color-surface-container-high);
  color: var(--md-sys-color-on-surface);
  border: none;
  border-radius: 50%;
  cursor: pointer;
  transition: all 0.2s;
}

.icon-btn:hover {
  background: var(--md-sys-color-secondary-container);
  color: var(--md-sys-color-on-secondary-container);
  transform: scale(1.1);
}

.icon-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.icon-btn.danger:hover {
  background: var(--md-sys-color-error-container);
  color: var(--md-sys-color-on-error-container);
}

.card-body {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.info-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 12px;
}

.info-item {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.info-item .label {
  font-size: 12px;
  font-weight: 500;
  color: var(--md-sys-color-on-surface-variant);
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.info-item .value {
  font-size: 14px;
  color: var(--md-sys-color-on-surface);
  word-break: break-all;
}

/* ===== 测试结果 ===== */
.test-result {
  margin-top: 12px;
  padding: 12px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 13px;
  line-height: 1.5;
}

.test-result.success {
  background: var(--md-sys-color-tertiary-container);
  color: var(--md-sys-color-on-tertiary-container);
  border: 1px solid var(--md-sys-color-tertiary);
}

.test-result.error {
  background: var(--md-sys-color-error-container);
  color: var(--md-sys-color-on-error-container);
  border: 1px solid var(--md-sys-color-error);
}

.result-content {
  flex: 1;
}

.result-message {
  margin: 0 0 6px 0;
  font-weight: 500;
}

.result-message:last-child {
  margin-bottom: 0;
}

.result-response {
  margin: 0;
  opacity: 0.8;
  font-style: italic;
  white-space: pre-wrap;
  word-break: break-word;
}

/* ===== 错误横幅 ===== */
.error-banner {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 24px;
  background: var(--md-sys-color-error-container);
  color: var(--md-sys-color-on-error-container);
  border-top: 1px solid var(--md-sys-color-error);
  font-size: 14px;
}

.error-banner .close-btn {
  margin-left: auto;
  display: flex;
  align-items: center;
  justify-content: center;
  width: 24px;
  height: 24px;
  padding: 0;
  background: transparent;
  color: inherit;
  border: none;
  border-radius: 50%;
  cursor: pointer;
  transition: all 0.2s;
}

.error-banner .close-btn:hover {
  background: color-mix(in srgb, var(--md-sys-color-surface-container) 85%, transparent);
}

/* ===== 动画 ===== */
.spinning {
  animation: spin 1s linear infinite;
}

@keyframes spin {
  from {
    transform: rotate(0deg);
  }
  to {
    transform: rotate(360deg);
  }
}

/* ===== 移动端适配 ===== */
@media screen and (max-width: 768px) {
  .editor-toolbar {
    flex-direction: column;
    align-items: flex-start;
    gap: 12px;
    padding: 12px 16px;
  }

  .toolbar-left {
    width: 100%;
  }

  .toolbar-right {
    width: 100%;
    justify-content: space-between;
  }

  .mode-toggle-btn,
  .save-btn {
    flex: 1;
    justify-content: center;
  }

  .tab-bar {
    padding: 0;
    overflow-x: auto;
    white-space: nowrap;
    scrollbar-width: none;
  }

  .tab-bar::-webkit-scrollbar {
    display: none;
  }

  .tab-button {
    padding: 12px 16px;
    flex-shrink: 0;
  }

  .tab-content {
    padding: 16px;
  }

  .section-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 12px;
    margin-bottom: 16px;
  }

  .sticky-action-row {
    position: static;
    margin-top: 0;
    margin-right: 0;
    margin-bottom: 16px;
    pointer-events: auto;
  }

  .sticky-action-row .add-btn {
    width: 100%;
    justify-content: center;
  }

  .card-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 12px;
  }

  .card-actions {
    width: 100%;
    justify-content: flex-end;
  }

  .info-grid {
    grid-template-columns: 1fr;
    gap: 8px;
  }

  .test-result {
    flex-direction: column;
    align-items: flex-start;
  }

  .config-card {
    padding: 16px;
  }
}
</style>
