# 🔬 PubMed Search — Query 36M+ Medical Papers via API (Python)

> Search PubMed's 36 million biomedical articles programmatically. No API key required.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## Quick Start

```bash
pip install requests
python pubmed_search.py "machine learning drug discovery"
```

Output:
```
Found 5 papers:

1. Machine learning models for predicting drug-drug interactions
   Authors: Chen L, Wang Y, Zhang H
   Journal: J Biomed Inform | 2024 Mar
   DOI: https://doi.org/10.1016/j.jbi.2024.xxxxx
```

## Features

- Search 36M+ biomedical articles
- No API key needed (3 req/s free tier)
- Extract titles, abstracts, authors, DOIs
- Advanced search: date ranges, MeSH terms, journal filters
- Weekly digest generator for automated monitoring

## Usage

```python
from pubmed_search import search_pubmed, fetch_details

# Basic search
pmids = search_pubmed("CRISPR gene therapy 2024", max_results=10)
papers = fetch_details(pmids)

for p in papers:
    print(f"{p.title} — {p.journal} ({p.pub_date})")
```

### Advanced Queries

```python
# MeSH terms (controlled vocabulary)
search_pubmed('"Artificial Intelligence"[MeSH] AND "Drug Interactions"[MeSH]')

# Date range
search_pubmed('"covid-19"[Title] AND 2024:2026[dp]')

# Specific journal
search_pubmed('"Nature Medicine"[Journal] AND immunotherapy')

# Author search
search_pubmed('"Zhang Y"[Author] AND deep learning')
```

### Weekly Digest

```python
from pubmed_search import weekly_digest

topics = ["metformin interactions", "antibiotic resistance", "CAR-T therapy"]
digest = weekly_digest(topics, days=7)
# Returns latest papers per topic from the last 7 days
```

## Rate Limits

| Tier | Rate | Cost |
|------|------|------|
| Default | 3 req/s | Free |
| With API key | 10 req/s | Free |
| Bulk/FTP | Unlimited | Free |

## Use Cases

- **Health-tech**: Auto-pull research for patient apps
- **Pharma**: Monitor competitor clinical trial publications
- **Research**: Track citations, build literature reviews
- **ML/AI**: Build medical NLP training datasets
- **Drug safety**: Automated adverse event monitoring

## Related

- [arXiv API Search](https://github.com/Spinov001-art/ai-market-research-reports) — Search 2M+ research papers
- [LLM Cost Calculator](https://github.com/Spinov001-art/llm-cost-calculator) — Compare AI API costs
- [Awesome Web Scraping 2026](https://github.com/Spinov001-art/awesome-web-scraping-2026) — 500+ data collection tools
- [Full tutorial on Dev.to](https://dev.to/0012303)

## License

MIT
