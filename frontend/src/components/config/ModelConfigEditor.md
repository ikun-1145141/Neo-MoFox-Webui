# ModelConfigEditor 使用文档

## 概述

`ModelConfigEditor.vue` 是一个专门用于编辑模型配置的 Vue 组件，**不继承** `ConfigEditor`，而是完全独立实现。

## 主要特性

### 1. **三标签切换界面**
   - **供应商配置** - 管理 API 提供商（如 OpenAI、SiliconFlow 等）
   - **模型配置** - 管理具体的 AI 模型
   - **任务配置** - 管理模型任务（如 utils、vlm、embedding 等）

### 2. **列表式管理**
   - 卡片式展示所有配置项
   - 每个配置项显示关键信息
   - 快速操作按钮：测试、编辑、删除

### 3. **测试功能**
   - **供应商测试**: 验证配置完整性
   - **模型测试**: 实际调用 API 测试连通性

### 4. **代码模式**
   - 点击"代码模式"按钮切换到 TOML 编辑器
   - 直接编辑原始配置文件
   - 自动双向同步表单与代码

### 5. **Material Design 3 样式**
   - 遵循 MD3 设计规范
   - 响应式布局
   - 流畅的动画过渡

## 使用方法

### 基础用法

```vue
<template>
  <ModelConfigEditor
    title="模型配置"
    config-path="config/model.toml"
    :schema="schema"
    v-model="configData"
    @save="handleSave"
  />
</template>

<script setup lang="ts">
import { ref } from 'vue'
import ModelConfigEditor from '@/components/config/ModelConfigEditor.vue'
import type { SectionSchema } from '@/api/types/config'

// 配置数据
const configData = ref({
  api_providers: [
    {
      name: 'SiliconFlow',
      base_url: 'https://api.siliconflow.cn/v1',
      api_key: 'your-api-key',
      client_type: 'openai',
      max_retry: 3,
      timeout: 30,
      retry_interval: 10,
    }
  ],
  models: [
    {
      name: 'deepseek-v3',
      model_identifier: 'deepseek-ai/deepseek-v3',
      api_provider: 'SiliconFlow',
      price_in: 2.0,
      price_out: 8.0,
      max_context: 32768,
      tool_call_compat: false,
      anti_truncation: false,
    }
  ],
  model_tasks: {
    utils: {
      model_list: ['deepseek-v3'],
      max_tokens: 4096,
      temperature: 0.7,
    }
  }
})

// Schema 定义（可选）
const schema = ref<SectionSchema[]>([])

// 保存处理
function handleSave(data: Record<string, any>) {
  console.log('保存配置:', data)
  // 调用 API 保存到后端
}
</script>
```

### Props

| 属性 | 类型 | 默认值 | 说明 |
|-----|------|-------|------|
| `title` | `string` | 必填 | 编辑器标题 |
| `configPath` | `string` | - | 配置文件路径（显示用） |
| `schema` | `SectionSchema[]` | `[]` | 配置 Schema（暂未使用） |
| `modelValue` | `Record<string, any>` | `{}` | 配置数据 |
| `readonly` | `boolean` | `false` | 是否只读模式 |

### Events

| 事件 | 参数 | 说明 |
|-----|------|------|
| `update:modelValue` | `value: Record<string, any>` | 配置数据变更 |
| `save` | `data: Record<string, any>` | 保存按钮点击 |

## 数据结构

### 供应商配置 (api_providers)

```typescript
interface ApiProvider {
  name: string              // 提供商名称
  base_url: string          // API 基础 URL
  api_key: string | string[] // API 密钥（支持多密钥轮询）
  client_type: string       // 客户端类型（openai/gemini/bedrock）
  max_retry: number         // 最大重试次数
  timeout: number           // 超时时间（秒）
  retry_interval: number    // 重试间隔（秒）
}
```

### 模型配置 (models)

```typescript
interface Model {
  name: string                  // 模型名称
  model_identifier: string      // 模型标识符
  api_provider: string          // 所属提供商
  price_in: number              // 输入价格（每百万 token）
  price_out: number             // 输出价格（每百万 token）
  force_stream_mode: boolean    // 是否强制流式输出
  max_context: number           // 最大上下文长度
  tool_call_compat: boolean     // Tool Call 兼容模式
  extra_params: Record<string, any> // 额外参数
  anti_truncation: boolean      // 是否启用反截断
}
```

### 任务配置 (model_tasks)

```typescript
interface ModelTask {
  model_list: string[]      // 模型列表
  policy?: string           // 调度策略：round_robin / load_balanced / weighted_round_robin，留空跟随全局默认
  policy_params?: Record<string, any> // 策略参数，按所选策略动态生成
  max_tokens?: number       // 最大 tokens
  temperature?: number      // 温度参数
  [key: string]: any        // 其他任务特定参数
}

// 任务配置是一个字典
type ModelTasks = Record<string, ModelTask>
```

策略列表与参数定义由 WebUI 后端 `GET /webui/api/config-model/policies` 提供，后端从核心策略的 Pydantic 参数模型（`params_model`）生成 Schema。任务编辑对话框会根据所选调度策略动态生成参数项：

- `round_robin`：无额外参数
- `weighted_round_robin`：按 `model_list` 为每个模型生成正整数权重，保存为
  `policy_params = { weights = { "模型名" = 2 } }`
- `load_balanced`：生成 `critical_penalty_multiplier`、`default_penalty_increment`、
  `latency_weight`、`penalty_weight`、`usage_penalty_weight` 五个非负数值参数
- 策略留空：跟随 `core.toml [llm].default_policy`，并展示该全局策略对应的参数项

## 功能说明

### 添加配置

1. **添加供应商**: 点击"添加供应商"按钮，填写供应商信息
2. **添加模型**: 点击"添加模型"按钮，选择供应商并填写模型信息
3. **添加任务**: 点击"添加任务"按钮，输入任务名称并配置参数

### 测试功能

#### 测试供应商
- 点击供应商卡片的"测试"按钮
- 验证供应商下是否有配置的模型
- 显示验证结果

#### 测试模型（弹窗）
- 点击模型卡片上的测试按钮。测试直接使用当前编辑的模型和供应商配置，不需要先保存。
- 在左侧选择大语言模型、嵌入模型或重排序模型（窄屏时分类在顶部横排）。右侧按顺序列出测试项，点击复选框或项目标题即可勾选；参数在测试列表下方。
- 大语言模型支持文本对话、流式输出、工具调用和视觉识别。视觉测试默认不勾选，会发送内置的红色正方形图片；不需要输入提示词。
- 文本嵌入可以指定输出维度，留空使用模型默认值。文档重排序使用内置文档，可以调整查询文本和返回条数。
- 点击「开始测试」后，勾选项并行执行；底部只统计本轮。结果就地显示在对应测试项下方，运行中可滚动阅读已返回的结果，但不能修改参数、勾选、切换模型类型、重复启动或关闭弹窗。
- 每项结果显示耗时、回复、工具、向量预览或文档分数；失败时显示原因。完成后可以调整勾选并再次运行。结果不会写回配置。

### 编辑与删除

- **编辑**: 点击"编辑"按钮（TODO: 待实现编辑对话框）
- **删除**: 点击"删除"按钮，确认后删除配置项

### 代码模式

1. 点击工具栏的"代码模式"按钮
2. 显示 TOML 格式的配置文件
3. 可直接编辑 TOML 代码
4. 点击"表单模式"按钮切换回卡片视图

## 与 ConfigEditor 的区别

| 特性 | ModelConfigEditor | ConfigEditor |
|-----|------------------|--------------|
| 继承关系 | 完全独立实现 | 通用配置编辑器 |
| UI 布局 | 顶栏标签 + 列表卡片 | 单一表单 |
| 适用场景 | 模型配置专用 | 通用配置 |
| 测试功能 | 内置供应商/模型测试 | 无 |
| 管理功能 | 添加/编辑/删除操作 | 仅编辑 |
| 代码模式 | 保留 | 保留 |

## TODO

- [x] 实现编辑对话框（供应商/模型/任务）
- [ ] 添加表单验证
- [x] 改进测试功能（批量测试弹窗，支持 LLM/嵌入/重排序多种测试项）
- [ ] 添加导入/导出功能
- [ ] 支持拖拽排序

## 样式变量

组件使用 Material Design 3 CSS 变量：

```css
--md-sys-color-surface
--md-sys-color-on-surface
--md-sys-color-primary
--md-sys-color-on-primary
--md-sys-color-secondary-container
--md-sys-color-outline-variant
--md-sys-color-error-container
--md-sys-color-tertiary-container
```

确保在应用中定义这些变量。
