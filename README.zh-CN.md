# Literature Review Codex Skill

[English](README.md) | [中文](README.zh-CN.md)

`literature-review` 是一个用于检索、整理和总结学术论文的 Codex skill，可以帮助你把期刊论文整理成结构化文献综述。

它适合这些任务：

- 检索某个期刊在指定时间范围内的全部论文
- 按季度或年份总结顶刊论文
- 创建 Excel 文献表
- 生成中文研究综述
- 按主题、方法、数据源、研究区域对论文分类
- 为科研项目建立带注释的文献库

示例请求：

```text
使用 literature-review skill，检索 2026 年第一季度 Remote Sensing of Environment 的全部文章，输出 Excel，并总结研究热点。
```

## 1. 这个 Skill 在哪里

标准目录结构如下：

```text
literature-review/
  SKILL.md
  agents/
    openai.yaml
  scripts/
    search_literature.py
  references/
    review-schema.md
    source-strategy.md
```

主要文件说明：

- `SKILL.md`：告诉 Codex 什么时候使用这个 skill，以及如何执行文献综述流程。
- `scripts/search_literature.py`：从 OpenAlex 和 Crossref 检索论文元数据。
- `references/review-schema.md`：定义 Excel/Word 文献综述输出字段。
- `references/source-strategy.md`：说明什么时候使用 OpenAlex、Crossref、出版社页面或全文 PDF。
- `agents/openai.yaml`：Codex skill 的界面元数据。

## 2. 本地安装

要让 Codex 自动发现这个 skill，需要把它复制或克隆到 Codex skills 目录。

Windows 示例：

```powershell
git clone https://github.com/YOUR_USERNAME/literature-review.git "$env:USERPROFILE\.codex\skills\literature-review"
```

或者手动复制：

```powershell
Copy-Item -Recurse -Force `
  "D:\pythonproject\literature-review" `
  "$env:USERPROFILE\.codex\skills\literature-review"
```

然后重启 Codex。

重启后可以直接这样提问：

```text
使用 literature-review skill，检索 Remote Sensing of Environment 2026 年第一季度论文，并总结主要研究热点。
```

## 3. 推荐使用方式

最简单的方式是直接让 Codex 调用这个 skill：

```text
使用 literature-review skill，检索 2026 年 1 月到 3 月 Remote Sensing of Environment 的论文，输出 Excel，按主题分类，并用中文总结研究趋势。
```

Codex 会按以下流程执行：

1. 使用学术元数据源检索论文。
2. 按 DOI 或标题去重。
3. 按主题、方法、数据源、研究区域分类。
4. 为每篇论文生成结构化摘要。
5. 输出 Excel、Word 或 Markdown 文献综述。

## 4. 手动运行脚本

你也可以直接运行检索脚本。

例如，检索 `Remote Sensing of Environment` 2026 年第一季度论文：

```powershell
python .\scripts\search_literature.py `
  --journal "Remote Sensing of Environment" `
  --from-date 2026-01-01 `
  --to-date 2026-03-31 `
  --source openalex `
  --format xlsx `
  --output rse_2026_q1.xlsx
```

参数说明：

| 参数 | 含义 |
|---|---|
| `--journal` | 期刊或来源名称 |
| `--from-date` | 开始日期，格式为 `YYYY-MM-DD` |
| `--to-date` | 结束日期，格式为 `YYYY-MM-DD` |
| `--query` | 可选主题关键词 |
| `--source` | `openalex`、`crossref` 或 `both` |
| `--format` | `xlsx`、`csv` 或 `json` |
| `--output` | 输出文件路径 |
| `--max-results` | 最大返回记录数 |

推荐默认参数：

```text
--source openalex
--format xlsx
```

OpenAlex 通常更适合获取摘要、开放获取链接、概念标签，以及进行期刊+日期范围检索。Crossref 更适合作为 DOI 和出版社元数据的补充来源。

## 5. 典型示例

检索 RSE 2026 年第一季度：

```powershell
python .\scripts\search_literature.py `
  --journal "Remote Sensing of Environment" `
  --from-date 2026-01-01 `
  --to-date 2026-03-31 `
  --source openalex `
  --format xlsx `
  --output rse_2026_q1.xlsx
```

检索 IEEE TGRS 2026 年第一季度：

```powershell
python .\scripts\search_literature.py `
  --journal "IEEE Transactions on Geoscience and Remote Sensing" `
  --from-date 2026-01-01 `
  --to-date 2026-03-31 `
  --source openalex `
  --format xlsx `
  --output tgrs_2026_q1.xlsx
```

检索 RSE 中森林生物量相关论文：

```powershell
python .\scripts\search_literature.py `
  --journal "Remote Sensing of Environment" `
  --from-date 2026-01-01 `
  --to-date 2026-03-31 `
  --query "forest biomass" `
  --source openalex `
  --format xlsx `
  --output rse_2026_q1_forest_biomass.xlsx
```

同时使用 OpenAlex 和 Crossref：

```powershell
python .\scripts\search_literature.py `
  --journal "Remote Sensing of Environment" `
  --from-date 2026-01-01 `
  --to-date 2026-03-31 `
  --source both `
  --format xlsx `
  --output rse_2026_q1_both.xlsx
```

## 6. 输出字段

检索脚本会导出以下元数据字段：

| 字段 | 含义 |
|---|---|
| `title` | 论文标题 |
| `authors` | 作者 |
| `publication_date` | 发表日期 |
| `year` | 发表年份 |
| `journal` | 期刊名称 |
| `volume` | 卷号 |
| `issue` | 期号 |
| `pages` | 页码 |
| `doi` | DOI |
| `url` | 出版社或 DOI 链接 |
| `pdf_url` | 开放获取 PDF 链接，如有 |
| `is_open_access` | 是否为开放获取 |
| `abstract` | 摘要，如有 |
| `source_api` | 元数据来源 |
| `openalex_id` | OpenAlex ID |
| `crossref_url` | Crossref/出版社链接 |

Codex 在生成综述时可以继续扩展这些字段：

- `topic`
- `application_domain`
- `study_region`
- `data_sources`
- `sensors_platforms`
- `method_family`
- `specific_methods`
- `research_question`
- `key_findings`
- `innovation`
- `limitations`
- `relevance_to_user`
- `recommended_priority`
- `summary_cn`

字段规范见：

```text
references/review-schema.md
```

## 7. 推荐完整工作流

如果要认真做一次顶刊季度综述，可以按这个流程使用：

1. 检索论文。

```text
使用 literature-review 检索 RSE 2026 Q1，并导出原始文献 Excel。
```

2. 清洗和分类。

```text
基于 Excel，按遥感主题、数据源、方法类型和研究区域给论文分类。
```

3. 增加结构化摘要。

```text
为每篇论文补充中文摘要、创新点、局限性和推荐阅读优先级。
```

4. 生成叙述性综述。

```text
写一份 3000 字中文综述，包含研究热点、代表性论文、数据与方法趋势，以及未来研究机会。
```

5. 导出最终成果。

```text
导出 Excel 文献库和 Word/Markdown 综述报告。
```

## 8. 当前限制

这个 skill 目前主要面向元数据级文献综述。

它可以：

- 检索论文元数据
- 获取标题、作者、DOI、日期、摘要和开放获取链接
- 创建结构化文献表
- 支持主题分类和摘要级总结
- 帮助生成 Excel、Markdown 或 Word 风格综述

它不能：

- 绕过付费墙
- 保证每个出版社页面都有完整元数据
- 在没有开放全文或用户提供 PDF 的情况下进行全文级精读
- 完全保证在线优先发表日期与正式期卷边界一致

重要规则：

```text
如果没有全文，只能标注为“摘要级总结”。
```

## 9. 最佳使用方式

最有价值的用法是直接让 Codex 完成完整文献综述任务：

```text
使用 literature-review skill，检索 2026 年第一季度 Remote Sensing of Environment 的全部文章，输出 Excel，按主题分类，并用中文总结研究热点。
```

更聚焦的例子：

```text
使用 literature-review skill，检索 RSE 2026 Q1 中和森林碳、生物量、GEDI、LiDAR 相关的论文，做一个中文文献综述表，并推荐最值得优先阅读的 10 篇。
```

## 10. GitHub 用户说明

如果你要把这个 skill 发布到 GitHub，建议不要把临时检索结果提交进仓库，除非它们是你有意公开的示例数据。

推荐 `.gitignore`：

```gitignore
__pycache__/
*.pyc
*.xlsx
*.csv
*.json
tmp*
.DS_Store
```

这样仓库会专注于 skill 本身，而不是临时生成的文献检索结果。
