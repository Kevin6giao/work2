# ConfigTool 工具提示词

## 源文件路径

`src/tools/ConfigTool/prompt.ts`

## 用途

定义 Config（配置）工具的系统提示词，指导模型如何查看和修改 Claude Code 的配置设置。支持全局设置（`~/.claude.json`）和项目设置（`settings.json`），包括主题、模型、编辑器模式等。

## 原始英文提示词

```
Get or set Claude Code configuration settings.

  View or change Claude Code settings. Use when the user requests configuration changes, asks about current settings, or when adjusting a setting would benefit them.


## Usage
- **Get current value:** Omit the "value" parameter
- **Set new value:** Include the "value" parameter

## Configurable settings list
The following settings are available for you to change:

### Global Settings (stored in ~/.claude.json)
[动态生成的全局设置列表]

### Project Settings (stored in settings.json)
[动态生成的项目设置列表]

## Model
- model - Override the default model. Available options:
[动态生成的模型选项列表]

## Examples
- Get theme: { "setting": "theme" }
- Set dark theme: { "setting": "theme", "value": "dark" }
- Enable vim mode: { "setting": "editorMode", "value": "vim" }
- Enable verbose: { "setting": "verbose", "value": true }
- Change model: { "setting": "model", "value": "opus" }
- Change permission mode: { "setting": "permissions.defaultMode", "value": "plan" }
```

> 注：设置列表和模型选项是动态生成的，从 `SUPPORTED_SETTINGS` 注册表和 `getModelOptions()` 获取。

## 中文翻译

```
获取或设置 Claude Code 配置项。

查看或更改 Claude Code 设置。当用户请求配置变更、询问当前设置，或调整设置对用户有益时使用。

## 用法
- **获取当前值**：省略 "value" 参数
- **设置新值**：包含 "value" 参数

## 可配置设置列表
以下设置可供你更改：

### 全局设置（存储在 ~/.claude.json 中）
[动态生成的全局设置列表]

### 项目设置（存储在 settings.json 中）
[动态生成的项目设置列表]

## 模型
- model — 覆盖默认模型。可用选项：
[动态生成的模型选项列表]

## 示例
- 获取主题：{ "setting": "theme" }
- 设置暗黑主题：{ "setting": "theme", "value": "dark" }
- 启用 vim 模式：{ "setting": "editorMode", "value": "vim" }
- 启用详细输出：{ "setting": "verbose", "value": true }
- 切换模型：{ "setting": "model", "value": "opus" }
- 更改权限模式：{ "setting": "permissions.defaultMode", "value": "plan" }
```

## 工具描述

`Get or set Claude Code configuration settings.`

该工具通过 `generatePrompt()` 函数动态生成提示词，从 `supportedSettings.js` 注册表中读取可用设置并格式化为文档。语音模式相关设置会根据 GrowthBook 功能标志动态隐藏。
