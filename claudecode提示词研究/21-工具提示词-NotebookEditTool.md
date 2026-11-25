# NotebookEdit 工具提示词

## 来源

`src/tools/NotebookEditTool/prompt.ts`

## 用途

定义 Jupyter Notebook 编辑工具的提示词，指导 Claude 如何替换、插入或删除 Jupyter Notebook（.ipynb）中的单元格内容，包括单元格索引规范和编辑模式说明。

## 工具名称

`NotebookEdit`

## 常量

- `DESCRIPTION = 'Replace the contents of a specific cell in a Jupyter notebook.'`
- `PROMPT` — 完整的工具提示词字符串。

## 原始英文提示词

```
Completely replaces the contents of a specific cell in a Jupyter notebook (.ipynb file) with new source. Jupyter notebooks are interactive documents that combine code, text, and visualizations, commonly used for data analysis and scientific computing. The notebook_path parameter must be an absolute path, not a relative path. The cell_number is 0-indexed. Use edit_mode=insert to add a new cell at the index specified by cell_number. Use edit_mode=delete to delete the cell at the index specified by cell_number.
```

## 中文翻译

```
使用新的源代码（source）完全替换 Jupyter notebook（.ipynb 文件）中特定单元格（cell）的内容。Jupyter notebook 是一种结合代码、文本和可视化的交互式文档，常用于数据分析（data analysis）和科学计算（scientific computing）。notebook_path 参数必须是绝对路径（absolute path），不能是相对路径（relative path）。cell_number 从 0 开始索引（0-indexed）。使用 edit_mode=insert 在 cell_number 指定的索引处添加新单元格。使用 edit_mode=delete 删除 cell_number 指定的索引处的单元格。
```
