# Literature Review Codex Skill

[English](README.md) | [中文](README.zh-CN.md)

`literature-review` is a Codex skill for searching, organizing, and summarizing academic papers into structured literature reviews.

It is designed for tasks such as:

- Searching all papers from a journal within a date range
- Summarizing top-journal papers by quarter or year
- Creating Excel literature tables
- Producing Chinese research summaries
- Grouping papers by topic, method, data source, and study region
- Building annotated bibliographies for academic projects

Example request:

```text
Use the literature-review skill to search all Remote Sensing of Environment papers from 2026 Q1, export an Excel file, and summarize research hotspots.
```

## 1. Where This Skill Is

The skill folder should look like this:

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

Main files:

- `SKILL.md`: Tells Codex when to use this skill and how to perform literature review workflows.
- `scripts/search_literature.py`: Searches paper metadata from OpenAlex and Crossref.
- `references/review-schema.md`: Defines recommended fields for Excel/Word literature review outputs.
- `references/source-strategy.md`: Explains when to use OpenAlex, Crossref, publisher pages, or full-text PDFs.
- `agents/openai.yaml`: UI metadata for Codex skill display.

## 2. Install The Skill Locally

To let Codex automatically discover this skill, copy or clone the folder into your Codex skills directory.

On Windows:

```powershell
git clone https://github.com/YOUR_USERNAME/literature-review.git "$env:USERPROFILE\.codex\skills\literature-review"
```

Or copy it manually:

```powershell
Copy-Item -Recurse -Force `
  "D:\pythonproject\literature-review" `
  "$env:USERPROFILE\.codex\skills\literature-review"
```

Then restart Codex.

After restarting, you can ask:

```text
Use the literature-review skill to search Remote Sensing of Environment papers from 2026 Q1 and summarize the main research hotspots.
```

## 3. Recommended Way To Use It

The easiest way is to ask Codex directly:

```text
Use the literature-review skill to search Remote Sensing of Environment papers from January to March 2026, export an Excel file, classify topics, and summarize research trends in Chinese.
```

Codex should then:

1. Search papers using scholarly metadata sources.
2. Deduplicate results by DOI or title.
3. Classify papers by topic, method, data source, and study region.
4. Generate structured per-paper summaries.
5. Produce an Excel, Word, or Markdown literature review output.

## 4. Manual Script Usage

You can also run the retrieval script directly.

Example: search `Remote Sensing of Environment` papers from 2026 Q1:

```powershell
python .\scripts\search_literature.py `
  --journal "Remote Sensing of Environment" `
  --from-date 2026-01-01 `
  --to-date 2026-03-31 `
  --source openalex `
  --format xlsx `
  --output rse_2026_q1.xlsx
```

Important parameters:

| Parameter | Meaning |
|---|---|
| `--journal` | Journal or source name |
| `--from-date` | Start date, `YYYY-MM-DD` |
| `--to-date` | End date, `YYYY-MM-DD` |
| `--query` | Optional topic keyword |
| `--source` | `openalex`, `crossref`, or `both` |
| `--format` | `xlsx`, `csv`, or `json` |
| `--output` | Output file path |
| `--max-results` | Maximum number of records |

Recommended default:

```text
--source openalex
--format xlsx
```

OpenAlex is usually better for abstracts, open-access links, concepts, and broad journal/date searches. Crossref is useful for DOI and publisher metadata fallback.

## 5. Typical Examples

Search RSE 2026 Q1:

```powershell
python .\scripts\search_literature.py `
  --journal "Remote Sensing of Environment" `
  --from-date 2026-01-01 `
  --to-date 2026-03-31 `
  --source openalex `
  --format xlsx `
  --output rse_2026_q1.xlsx
```

Search IEEE TGRS 2026 Q1:

```powershell
python .\scripts\search_literature.py `
  --journal "IEEE Transactions on Geoscience and Remote Sensing" `
  --from-date 2026-01-01 `
  --to-date 2026-03-31 `
  --source openalex `
  --format xlsx `
  --output tgrs_2026_q1.xlsx
```

Search RSE papers on forest biomass:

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

Use both OpenAlex and Crossref:

```powershell
python .\scripts\search_literature.py `
  --journal "Remote Sensing of Environment" `
  --from-date 2026-01-01 `
  --to-date 2026-03-31 `
  --source both `
  --format xlsx `
  --output rse_2026_q1_both.xlsx
```

## 6. Output Fields

The retrieval script exports these metadata fields:

| Field | Meaning |
|---|---|
| `title` | Paper title |
| `authors` | Authors |
| `publication_date` | Publication date |
| `year` | Publication year |
| `journal` | Journal name |
| `volume` | Volume |
| `issue` | Issue |
| `pages` | Pages |
| `doi` | DOI |
| `url` | Publisher or DOI URL |
| `pdf_url` | Open-access PDF URL, if available |
| `is_open_access` | Whether OpenAlex marks it as open access |
| `abstract` | Abstract, when available |
| `source_api` | Metadata source |
| `openalex_id` | OpenAlex ID |
| `crossref_url` | Crossref/publisher URL |

For review outputs, Codex can extend the table with fields such as:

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

See:

```text
references/review-schema.md
```

## 7. Recommended Full Workflow

For a serious top-journal quarterly review, use this workflow:

1. Retrieve papers.

```text
Use literature-review to search RSE 2026 Q1 and export the raw literature Excel.
```

2. Clean and classify.

```text
Based on the Excel, classify papers by remote sensing topic, data source, method family, and study region.
```

3. Add structured summaries.

```text
For each paper, add Chinese summary, innovation, limitations, and recommended reading priority.
```

4. Generate a narrative review.

```text
Write a 3000-word Chinese review covering research hotspots, representative papers, data and method trends, and future research opportunities.
```

5. Export final artifacts.

```text
Export the result as an Excel literature database and a Word/Markdown review report.
```

## 8. Limitations

This skill currently focuses on metadata-level literature review.

It can:

- Search paper metadata
- Retrieve titles, authors, DOIs, dates, abstracts, and open-access links
- Create structured literature tables
- Support topic classification and abstract-level summaries
- Help produce Excel, Markdown, or Word-style review outputs

It cannot:

- Bypass paywalls
- Guarantee that every publisher page has complete metadata
- Perform full-text review unless the paper is open access or the user provides PDFs
- Guarantee exact issue boundaries for journals whose online-first dates differ from issue dates

Important rule:

```text
If no full text is available, label the result as an abstract-level summary.
```

## 9. Best Usage Pattern

The most useful way to use this skill is to ask Codex for a complete literature-review task:

```text
Use the literature-review skill to search all Remote Sensing of Environment papers from 2026 Q1, export an Excel file, classify papers by topic, and summarize research hotspots in Chinese.
```

More focused example:

```text
Use the literature-review skill to search RSE 2026 Q1 papers related to forest carbon, biomass, GEDI, and LiDAR. Create a Chinese literature review table and recommend the top 10 papers to read first.
```

## 10. Notes For GitHub Users

If you publish this skill on GitHub, keep generated research outputs out of the repository unless they are intentional examples.

Recommended `.gitignore`:

```gitignore
__pycache__/
*.pyc
*.xlsx
*.csv
*.json
tmp*
.DS_Store
```

This keeps the repository focused on the skill itself, not temporary literature search results.
