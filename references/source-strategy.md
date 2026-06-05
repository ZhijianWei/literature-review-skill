# Source Strategy

Use scholarly sources before general search.

## OpenAlex

Best for broad metadata retrieval, source filtering, abstracts, concepts, citations, OA links, and institution/author data.

Good for:
- journal + date range searches
- source disambiguation
- abstract reconstruction from inverted indexes
- open-access link discovery

Caveats:
- publication dates may reflect online-first records.
- issue/volume metadata can be sparse or delayed.
- abstracts may be absent for some publishers.

## Crossref

Best for DOI, publisher, issue, volume, and official landing pages.

Good for:
- DOI verification
- publisher metadata fallback
- container-title searches

Caveats:
- abstracts are often absent.
- search relevance can include adjacent journals or book chapters, so deduplicate and verify container titles.

## Publisher Pages

Use publisher pages when the user asks for a specific journal issue, "all papers in Q1", or full issue coverage. For Elsevier journals, ScienceDirect pages may be needed to verify volume/issue boundaries.

Caveats:
- pages may be dynamic or paywalled.
- avoid scraping beyond normal browsing. Use public metadata and user-provided PDFs where possible.

## Full Text

Only perform full-text summaries when:
- the paper is open access,
- the user provides PDFs,
- or an official full text is publicly available.

Otherwise, label output as "abstract-level summary".
