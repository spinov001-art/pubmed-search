"""PubMed Search — Query 36M+ medical papers via NCBI E-utilities API.

No API key required. Free tier: 3 requests/second.
With API key: 10 requests/second.

Usage:
    python pubmed_search.py "your search query"
    python pubmed_search.py "machine learning drug discovery" --max 10
"""

import sys
import json
import argparse
import requests
import xml.etree.ElementTree as ET
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta


BASE_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"


@dataclass
class Paper:
    pmid: str
    title: str
    abstract: str
    authors: list
    journal: str
    pub_date: str
    doi: str


def search_pubmed(query: str, max_results: int = 20, api_key: str = None) -> list:
    """Search PubMed and return PMIDs."""
    params = {
        "db": "pubmed",
        "term": query,
        "retmax": max_results,
        "retmode": "json",
        "sort": "relevance",
    }
    if api_key:
        params["api_key"] = api_key

    resp = requests.get(f"{BASE_URL}/esearch.fcgi", params=params, timeout=30)
    resp.raise_for_status()
    data = resp.json()

    result = data.get("esearchresult", {})
    count = int(result.get("count", 0))
    ids = result.get("idlist", [])

    if not ids:
        print(f"No results found for: {query}")
        return []

    print(f"Found {count} total results, fetching top {len(ids)}")
    return ids


def fetch_details(pmids: list, api_key: str = None) -> list:
    """Fetch full article details for given PMIDs."""
    if not pmids:
        return []

    params = {
        "db": "pubmed",
        "id": ",".join(pmids),
        "retmode": "xml",
    }
    if api_key:
        params["api_key"] = api_key

    resp = requests.get(f"{BASE_URL}/efetch.fcgi", params=params, timeout=30)
    resp.raise_for_status()
    root = ET.fromstring(resp.text)

    papers = []
    for article in root.findall(".//PubmedArticle"):
        medline = article.find(".//MedlineCitation")
        if medline is None:
            continue
        pmid = medline.findtext("PMID", "")

        art = medline.find(".//Article")
        if art is None:
            continue
        title = art.findtext("ArticleTitle", "")
        abstract = art.findtext(".//AbstractText", "No abstract available")

        authors = []
        for author in art.findall(".//Author"):
            last = author.findtext("LastName", "")
            first = author.findtext("ForeName", "")
            if last:
                authors.append(f"{last} {first}".strip())

        journal = art.findtext(".//Title", "")

        pub_date = medline.find(".//PubDate")
        year = pub_date.findtext("Year", "") if pub_date is not None else ""
        month = pub_date.findtext("Month", "") if pub_date is not None else ""
        date_str = f"{year} {month}".strip()

        doi = ""
        for id_elem in article.findall(".//ArticleId"):
            if id_elem.get("IdType") == "doi":
                doi = id_elem.text or ""
                break

        papers.append(Paper(
            pmid=pmid, title=title, abstract=abstract,
            authors=authors[:5], journal=journal,
            pub_date=date_str, doi=doi,
        ))
    return papers


def weekly_digest(topics: list, days: int = 7, api_key: str = None) -> dict:
    """Generate a weekly research digest for multiple topics."""
    date_from = (datetime.now() - timedelta(days=days)).strftime("%Y/%m/%d")
    date_to = datetime.now().strftime("%Y/%m/%d")

    digest = {}
    for topic in topics:
        query = f"{topic} AND {date_from}:{date_to}[dp]"
        pmids = search_pubmed(query, max_results=10, api_key=api_key)
        papers = fetch_details(pmids, api_key=api_key)
        digest[topic] = [
            {
                "title": p.title,
                "authors": p.authors[:3],
                "journal": p.journal,
                "doi": p.doi,
                "abstract_snippet": p.abstract[:150],
            }
            for p in papers
        ]
    return digest


def main():
    parser = argparse.ArgumentParser(description="Search PubMed medical papers")
    parser.add_argument("query", help="Search query")
    parser.add_argument("--max", type=int, default=5, help="Max results (default: 5)")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    parser.add_argument("--api-key", help="NCBI API key (optional, increases rate limit)")
    args = parser.parse_args()

    pmids = search_pubmed(args.query, max_results=args.max, api_key=args.api_key)
    papers = fetch_details(pmids, api_key=args.api_key)

    if args.json:
        print(json.dumps([asdict(p) for p in papers], indent=2, ensure_ascii=False))
        return

    for i, p in enumerate(papers, 1):
        print(f"\n{'='*60}")
        print(f"{i}. {p.title}")
        print(f"   Authors: {', '.join(p.authors[:3])}")
        print(f"   Journal: {p.journal} | {p.pub_date}")
        if p.doi:
            print(f"   DOI: https://doi.org/{p.doi}")
        print(f"\n   {p.abstract[:200]}...")


if __name__ == "__main__":
    main()
