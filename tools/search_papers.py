#!/usr/bin/env python3
"""
Multi-source academic paper search tool.
Integrates Semantic Scholar, arXiv, and OpenAlex APIs.
"""

import argparse
import asyncio
import json
import os
import re
import sys
from datetime import datetime
from typing import Dict, List, Optional

import arxiv
import httpx
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class SemanticScholarClient:
    """Client for Semantic Scholar API."""

    BASE_URL = "https://api.semanticscholar.org/graph/v1"

    def __init__(self):
        self.api_key = os.getenv("SEMANTIC_SCHOLAR_API_KEY")
        self.rate_limit_delay = 1.0 if self.api_key else 2.0

    async def search(self, query: str, limit: int = 20) -> List[Dict]:
        """Search papers via Semantic Scholar API."""
        headers = {}
        if self.api_key:
            headers["x-api-key"] = self.api_key

        params = {
            "query": query,
            "limit": limit,
            "fields": "title,abstract,authors,year,citationCount,venue,url,externalIds"
        }

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                await asyncio.sleep(self.rate_limit_delay)
                response = await client.get(
                    f"{self.BASE_URL}/paper/search",
                    params=params,
                    headers=headers
                )
                response.raise_for_status()
                data = response.json()

                papers = []
                for item in data.get("data", []):
                    paper = {
                        "id": item.get("paperId", ""),
                        "title": item.get("title", ""),
                        "authors": [author.get("name", "") for author in item.get("authors", [])],
                        "year": item.get("year"),
                        "abstract": item.get("abstract", ""),
                        "citation_count": item.get("citationCount", 0),
                        "venue": item.get("venue", ""),
                        "url": item.get("url", ""),
                        "doi": item.get("externalIds", {}).get("DOI"),
                        "source": "semantic_scholar"
                    }
                    papers.append(paper)

                return papers

        except Exception as e:
            print(f"WARNING: Semantic Scholar search failed: {e}", file=sys.stderr)
            return []


class ArxivClient:
    """Client for arXiv API."""

    def __init__(self):
        self.delay = 3.0

    async def search(self, query: str, max_results: int = 20) -> List[Dict]:
        """Search papers via arXiv API."""
        try:
            await asyncio.sleep(self.delay)

            # Run arxiv search in thread pool (it's synchronous)
            loop = asyncio.get_event_loop()
            search = arxiv.Search(
                query=query,
                max_results=max_results,
                sort_by=arxiv.SortCriterion.Relevance
            )

            results = await loop.run_in_executor(None, lambda: list(search.results()))

            papers = []
            for result in results:
                paper = {
                    "id": result.entry_id,
                    "title": result.title,
                    "authors": [author.name for author in result.authors],
                    "year": result.published.year if result.published else None,
                    "abstract": result.summary,
                    "citation_count": 0,  # arXiv doesn't provide citation counts
                    "venue": "arXiv",
                    "url": result.entry_id,
                    "doi": result.doi,
                    "source": "arxiv"
                }
                papers.append(paper)

            return papers

        except Exception as e:
            print(f"WARNING: arXiv search failed: {e}", file=sys.stderr)
            return []


class OpenAlexClient:
    """Client for OpenAlex API."""

    BASE_URL = "https://api.openalex.org"

    def __init__(self):
        self.api_key = os.getenv("OPENALEX_API_KEY")
        self.email = os.getenv("OPENALEX_EMAIL")

        if not self.api_key:
            print(
                "WARNING: OPENALEX_API_KEY가 설정되지 않았습니다.\n"
                "2026-02-13부터 OpenAlex API는 API 키가 필수입니다.\n"
                "무료 발급: https://openalex.org/api-key",
                file=sys.stderr
            )

    async def search(self, query: str, limit: int = 20) -> List[Dict]:
        """Search papers via OpenAlex API."""
        headers = {}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"

        params = {
            "search": query,
            "per_page": limit
        }

        if self.email:
            params["mailto"] = self.email

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(
                    f"{self.BASE_URL}/works",
                    params=params,
                    headers=headers
                )
                response.raise_for_status()
                data = response.json()

                papers = []
                for item in data.get("results", []):
                    # Extract authors
                    authors = []
                    for authorship in item.get("authorships", []):
                        author = authorship.get("author", {})
                        if author.get("display_name"):
                            authors.append(author["display_name"])

                    # Extract venue
                    venue = ""
                    primary_location = item.get("primary_location", {})
                    if primary_location:
                        source = primary_location.get("source", {})
                        if source:
                            venue = source.get("display_name", "")

                    paper = {
                        "id": item.get("id", ""),
                        "title": item.get("title", ""),
                        "authors": authors,
                        "year": item.get("publication_year"),
                        "abstract": item.get("abstract"),
                        "citation_count": item.get("cited_by_count", 0),
                        "venue": venue,
                        "url": item.get("doi") or item.get("id", ""),
                        "doi": item.get("doi"),
                        "source": "openalex"
                    }
                    papers.append(paper)

                return papers

        except Exception as e:
            print(f"WARNING: OpenAlex search failed: {e}", file=sys.stderr)
            return []


def normalize_title(title: str) -> str:
    """Normalize title for comparison."""
    if not title:
        return ""
    # Remove extra whitespace, convert to lowercase, strip punctuation
    title = re.sub(r'\s+', ' ', title.strip().lower())
    title = re.sub(r'[^\w\s]', '', title)
    return title


def deduplicate_papers(papers: List[Dict]) -> List[Dict]:
    """Remove duplicate papers based on DOI or title similarity."""
    seen_dois = set()
    seen_titles = set()
    unique_papers = []

    for paper in papers:
        # Try DOI matching first
        doi = paper.get("doi")
        if doi:
            if doi in seen_dois:
                continue
            seen_dois.add(doi)
            unique_papers.append(paper)
            continue

        # Fall back to title matching
        norm_title = normalize_title(paper.get("title", ""))
        if not norm_title:
            unique_papers.append(paper)
            continue

        if norm_title in seen_titles:
            continue

        seen_titles.add(norm_title)
        unique_papers.append(paper)

    return unique_papers


def calculate_relevance_score(paper: Dict, query: str, max_citations: int) -> float:
    """
    Calculate relevance score for a paper.
    score = citation_count_norm * 0.4 + year_weight * 0.3 + keyword_match * 0.3
    """
    # Citation count normalization
    citation_count = paper.get("citation_count", 0)
    citation_norm = citation_count / max_citations if max_citations > 0 else 0

    # Year weight (prefer recent papers)
    current_year = datetime.now().year
    year = paper.get("year") or 2000
    year_diff = current_year - year
    year_weight = max(0, 1 - (year_diff / 30))  # Decay over 30 years

    # Keyword matching
    query_terms = set(query.lower().split())
    title = (paper.get("title") or "").lower()
    abstract = (paper.get("abstract") or "").lower()

    title_matches = sum(1 for term in query_terms if term in title)
    abstract_matches = sum(1 for term in query_terms if term in abstract)

    keyword_match = min(1.0, (title_matches * 0.3 + abstract_matches * 0.1))

    score = citation_norm * 0.4 + year_weight * 0.3 + keyword_match * 0.3
    return score


def sort_by_relevance(papers: List[Dict], query: str) -> List[Dict]:
    """Sort papers by relevance score."""
    if not papers:
        return papers

    max_citations = max((p.get("citation_count", 0) for p in papers), default=1)

    for paper in papers:
        paper["_relevance_score"] = calculate_relevance_score(paper, query, max_citations)

    sorted_papers = sorted(papers, key=lambda p: p["_relevance_score"], reverse=True)

    # Remove internal score field
    for paper in sorted_papers:
        paper.pop("_relevance_score", None)

    return sorted_papers


async def search_all_sources(query: str, max_papers: int, verbose: bool = False) -> Dict:
    """Search all paper sources in parallel."""
    # Calculate per-source limits
    per_source_limit = (max_papers // 3) + 5  # Request a bit more to account for deduplication

    # Initialize clients
    semantic_scholar = SemanticScholarClient()
    arxiv_client = ArxivClient()
    openalex = OpenAlexClient()

    if verbose:
        print(f"Searching for: {query}", file=sys.stderr)
        print(f"Requesting ~{per_source_limit} papers per source", file=sys.stderr)

    # Run searches in parallel
    results = await asyncio.gather(
        semantic_scholar.search(query, limit=per_source_limit),
        arxiv_client.search(query, max_results=per_source_limit),
        openalex.search(query, limit=per_source_limit),
        return_exceptions=True
    )

    # Handle exceptions
    ss_papers = results[0] if not isinstance(results[0], Exception) else []
    arxiv_papers = results[1] if not isinstance(results[1], Exception) else []
    openalex_papers = results[2] if not isinstance(results[2], Exception) else []

    if isinstance(results[0], Exception):
        print(f"WARNING: Semantic Scholar failed with exception: {results[0]}", file=sys.stderr)
    if isinstance(results[1], Exception):
        print(f"WARNING: arXiv failed with exception: {results[1]}", file=sys.stderr)
    if isinstance(results[2], Exception):
        print(f"WARNING: OpenAlex failed with exception: {results[2]}", file=sys.stderr)

    if verbose:
        print(f"Semantic Scholar: {len(ss_papers)} papers", file=sys.stderr)
        print(f"arXiv: {len(arxiv_papers)} papers", file=sys.stderr)
        print(f"OpenAlex: {len(openalex_papers)} papers", file=sys.stderr)

    # Combine all papers
    all_papers = ss_papers + arxiv_papers + openalex_papers

    # Deduplicate
    unique_papers = deduplicate_papers(all_papers)

    if verbose:
        print(f"After deduplication: {len(unique_papers)} papers", file=sys.stderr)

    # Sort by relevance
    sorted_papers = sort_by_relevance(unique_papers, query)

    # Limit to max_papers
    final_papers = sorted_papers[:max_papers]

    # Build result
    result = {
        "topic": query,
        "total_papers": len(final_papers),
        "sources": {
            "semantic_scholar": len(ss_papers),
            "arxiv": len(arxiv_papers),
            "openalex": len(openalex_papers)
        },
        "deduplicated": len(unique_papers),
        "papers": final_papers
    }

    return result


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Search academic papers from multiple sources"
    )
    parser.add_argument(
        "query",
        type=str,
        help="Search query"
    )
    parser.add_argument(
        "--max-papers",
        type=int,
        default=30,
        help="Maximum number of papers to return (default: 30)"
    )
    parser.add_argument(
        "--output",
        type=str,
        required=True,
        help="Output JSON file path"
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable verbose output"
    )

    args = parser.parse_args()

    # Run async search
    result = asyncio.run(search_all_sources(args.query, args.max_papers, args.verbose))

    # Write output
    output_dir = os.path.dirname(args.output)
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)

    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)

    if args.verbose:
        print(f"Results written to: {args.output}", file=sys.stderr)
        print(f"Total papers: {result['total_papers']}", file=sys.stderr)

    return 0


if __name__ == "__main__":
    sys.exit(main())
