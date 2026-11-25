# Verify 技能提示词

## 来源

`src/skills/bundled/verify.ts` + `src/skills/bundled/verifyContent.ts`

## 用途

通过运行应用程序来验证代码更改是否符合预期（ANT 专属技能）。

## 原始英文提示词

该技能的提示词内容来自 `verifyContent.ts`，其中 `SKILL_MD` 通过 Bun 的文本加载器从 `./verify/SKILL.md` 文件内联导入。在源码仓库中，此 `.md` 文件在构建时被编译为字符串，无法直接从 TypeScript 源文件读取。

提示词通过以下方式组装（`getPromptForCommand`）：

```typescript
const { frontmatter, content: SKILL_BODY } = parseFrontmatter(SKILL_MD)
const DESCRIPTION = typeof frontmatter.description === 'string'
  ? frontmatter.description
  : 'Verify a code change does what it should by running the app.'

async getPromptForCommand(args) {
  const parts: string[] = [SKILL_BODY.trimStart()]
  if (args) {
    parts.push(`## User Request\n\n${args}`)
  }
  return [{ type: 'text', text: parts.join('\n\n') }]
}
```

**关联文件**:
- `SKILL_MD` — 主提示词内容（来自 `./verify/SKILL.md`，构建时内联）
- `examples/cli.md` — CLI 验证示例（构建时内联）
- `examples/server.md` — 服务端验证示例（构建时内联）

## 中文翻译

该技能的提示词内容来自 `verifyContent.ts`，其中 `SKILL_MD` 通过 Bun 的文本加载器从 `./verify/SKILL.md` 文件内联导入。在源码仓库中，此 `.md` 文件在构建时被编译为字符串，无法直接从 TypeScript 源文件读取。

提示词通过以下方式组装（`getPromptForCommand`）：

```typescript
const { frontmatter, content: SKILL_BODY } = parseFrontmatter(SKILL_MD)
// 解析 frontmatter 并提取 SKILL_BODY 内容
const DESCRIPTION = typeof frontmatter.description === 'string'
  ? frontmatter.description
  : 'Verify a code change does what it should by running the app.'
  // 通过运行应用来验证代码变更是否符合预期

async getPromptForCommand(args) {
  const parts: string[] = [SKILL_BODY.trimStart()]
  if (args) {
    parts.push(`## User Request\n\n${args}`)  // 用户请求
  }
  return [{ type: 'text', text: parts.join('\n\n') }]
}
```

**关联文件**:
- `SKILL_MD` — 主提示词内容（来自 `./verify/SKILL.md`，构建时内联）
- `examples/cli.md` — CLI 验证示例（构建时内联）
- `examples/server.md` — 服务端验证示例（构建时内联）

> **注意**: 此技能仅对 `USER_TYPE === 'ant'` 启用。实际的 SKILL.md 内容在构建时通过 Bun 的文本加载器（`import skillMd from './verify/SKILL.md'`）编译为 JavaScript 字符串，无法从 TypeScript 源码中直接提取原始 Markdown 文本。如需查看完整内容，需要检查构建产物或项目中的 `src/skills/bundled/verify/SKILL.md` 原始文件。
