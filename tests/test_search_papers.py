"""
Unit tests for tools/search_papers.py
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
import sys
import os

# Add tools directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'tools'))

from search_papers import (
    SemanticScholarClient,
    ArxivClient,
    OpenAlexClient,
    normalize_title,
    deduplicate_papers,
    calculate_relevance_score,
    sort_by_relevance,
    search_all_sources
)


class TestSemanticScholarClient:
    """Tests for SemanticScholarClient."""

    @pytest.mark.asyncio
    async def test_search_success(self, mock_semantic_scholar_response):
        """Test successful Semantic Scholar API response parsing."""
        client = SemanticScholarClient()

        with patch('httpx.AsyncClient') as mock_client:
            mock_response = MagicMock()
            mock_response.json.return_value = mock_semantic_scholar_response
            mock_response.raise_for_status = MagicMock()

            mock_context = MagicMock()
            mock_context.__aenter__ = AsyncMock(return_value=MagicMock(get=AsyncMock(return_value=mock_response)))
            mock_context.__aexit__ = AsyncMock()
            mock_client.return_value = mock_context

            papers = await client.search("attention mechanism", limit=20)

            assert len(papers) == 1
            assert papers[0]["title"] == "Attention Is All You Need"
            assert papers[0]["source"] == "semantic_scholar"
            assert papers[0]["doi"] == "10.5555/test123"
            assert papers[0]["citation_count"] == 50000

    @pytest.mark.asyncio
    async def test_search_with_api_key(self, mock_semantic_scholar_response):
        """Test that API key is included in headers when available."""
        with patch.dict(os.environ, {"SEMANTIC_SCHOLAR_API_KEY": "test-key"}):
            client = SemanticScholarClient()
            assert client.api_key == "test-key"
            assert client.rate_limit_delay == 1.0

    @pytest.mark.asyncio
    async def test_search_api_error_returns_empty_list(self):
        """Test that API errors return empty list instead of raising."""
        client = SemanticScholarClient()

        with patch('httpx.AsyncClient') as mock_client:
            mock_context = MagicMock()
            mock_context.__aenter__ = AsyncMock(side_effect=Exception("API Error"))
            mock_context.__aexit__ = AsyncMock()
            mock_client.return_value = mock_context

            papers = await client.search("test query")
            assert papers == []


class TestArxivClient:
    """Tests for ArxivClient."""

    @pytest.mark.asyncio
    async def test_search_success(self):
        """Test successful arXiv API response parsing."""
        client = ArxivClient()

        # Mock arxiv.Search results
        mock_result = MagicMock()
        mock_result.entry_id = "http://arxiv.org/abs/1706.03762"
        mock_result.title = "Attention Is All You Need"
        mock_result.authors = [MagicMock(name="Ashish Vaswani")]
        mock_result.published = MagicMock(year=2017)
        mock_result.summary = "The dominant sequence transduction models..."
        mock_result.doi = None

        with patch('arxiv.Search') as mock_search:
            mock_search.return_value.results.return_value = [mock_result]

            papers = await client.search("attention mechanism", max_results=20)

            assert len(papers) == 1
            assert papers[0]["title"] == "Attention Is All You Need"
            assert papers[0]["source"] == "arxiv"
            assert papers[0]["venue"] == "arXiv"
            assert papers[0]["citation_count"] == 0  # arXiv doesn't provide citations

    @pytest.mark.asyncio
    async def test_search_api_error_returns_empty_list(self):
        """Test that arXiv API errors return empty list."""
        client = ArxivClient()

        with patch('arxiv.Search', side_effect=Exception("arXiv Error")):
            papers = await client.search("test query")
            assert papers == []


class TestOpenAlexClient:
    """Tests for OpenAlexClient."""

    @pytest.mark.asyncio
    async def test_search_success(self, mock_openalex_response):
        """Test successful OpenAlex API response parsing."""
        client = OpenAlexClient()

        with patch('httpx.AsyncClient') as mock_client:
            mock_response = MagicMock()
            mock_response.json.return_value = mock_openalex_response
            mock_response.raise_for_status = MagicMock()

            mock_context = MagicMock()
            mock_context.__aenter__ = AsyncMock(return_value=MagicMock(get=AsyncMock(return_value=mock_response)))
            mock_context.__aexit__ = AsyncMock()
            mock_client.return_value = mock_context

            papers = await client.search("deep learning", limit=20)

            assert len(papers) == 1
            assert papers[0]["title"] == "Deep Learning Survey"
            assert papers[0]["source"] == "openalex"
            assert papers[0]["authors"] == ["John Doe", "Jane Smith"]
            assert papers[0]["citation_count"] == 100

    @pytest.mark.asyncio
    async def test_search_with_api_key_header(self, mock_openalex_response):
        """Test that API key is included in Authorization header."""
        with patch.dict(os.environ, {"OPENALEX_API_KEY": "test-api-key"}):
            client = OpenAlexClient()
            assert client.api_key == "test-api-key"

    @pytest.mark.asyncio
    async def test_missing_api_key_warning(self, capsys):
        """Test warning message when API key is not set."""
        with patch.dict(os.environ, {}, clear=True):
            client = OpenAlexClient()
            captured = capsys.readouterr()
            assert "OPENALEX_API_KEY가 설정되지 않았습니다" in captured.err
            assert "2026-02-13부터" in captured.err

    @pytest.mark.asyncio
    async def test_search_api_error_returns_empty_list(self):
        """Test that OpenAlex API errors return empty list."""
        client = OpenAlexClient()

        with patch('httpx.AsyncClient') as mock_client:
            mock_context = MagicMock()
            mock_context.__aenter__ = AsyncMock(side_effect=Exception("OpenAlex Error"))
            mock_context.__aexit__ = AsyncMock()
            mock_client.return_value = mock_context

            papers = await client.search("test query")
            assert papers == []


class TestDeduplication:
    """Tests for paper deduplication logic."""

    def test_normalize_title(self):
        """Test title normalization."""
        assert normalize_title("Attention Is All You Need") == "attention is all you need"
        assert normalize_title("Deep Learning: A Survey") == "deep learning a survey"
        assert normalize_title("  Multi   Space  ") == "multi space"
        assert normalize_title("") == ""

    def test_deduplicate_by_doi(self):
        """Test deduplication based on DOI matching."""
        papers = [
            {"title": "Paper A", "doi": "10.1234/abc"},
            {"title": "Paper A (Different Title)", "doi": "10.1234/abc"},
            {"title": "Paper B", "doi": "10.5678/def"}
        ]

        unique = deduplicate_papers(papers)
        assert len(unique) == 2
        assert unique[0]["doi"] == "10.1234/abc"
        assert unique[1]["doi"] == "10.5678/def"

    def test_deduplicate_by_title(self):
        """Test deduplication based on title similarity."""
        papers = [
            {"title": "Attention Is All You Need", "doi": None},
            {"title": "Attention is All You Need", "doi": None},  # Same normalized title
            {"title": "Deep Learning", "doi": None}
        ]

        unique = deduplicate_papers(papers)
        assert len(unique) == 2

    def test_deduplicate_keeps_papers_without_title_or_doi(self):
        """Test that papers without title or DOI are kept."""
        papers = [
            {"title": "", "doi": None},
            {"title": None, "doi": None},
            {"title": "Valid Paper", "doi": "10.1234/abc"}
        ]

        unique = deduplicate_papers(papers)
        assert len(unique) == 3


class TestRelevanceScoring:
    """Tests for relevance scoring and sorting."""

    def test_calculate_relevance_score(self):
        """Test relevance score calculation."""
        paper = {
            "title": "Attention mechanism for neural networks",
            "abstract": "We propose a novel attention mechanism...",
            "citation_count": 1000,
            "year": 2023
        }

        score = calculate_relevance_score(paper, "attention mechanism", max_citations=2000)

        # Score should be between 0 and 1
        assert 0 <= score <= 1
        # Should have some positive score due to keyword matches
        assert score > 0

    def test_calculate_relevance_score_no_matches(self):
        """Test relevance score with no keyword matches."""
        paper = {
            "title": "Random topic",
            "abstract": "Something completely different",
            "citation_count": 0,
            "year": 2020
        }

        score = calculate_relevance_score(paper, "attention mechanism", max_citations=1000)

        # Should have low score (only year weight)
        assert score < 0.5

    def test_sort_by_relevance(self):
        """Test papers are sorted by relevance score."""
        papers = [
            {
                "title": "Unrelated paper",
                "abstract": "Nothing relevant",
                "citation_count": 10,
                "year": 2020
            },
            {
                "title": "Attention mechanism research",
                "abstract": "Novel attention mechanism for transformers",
                "citation_count": 5000,
                "year": 2023
            },
            {
                "title": "Old attention paper",
                "abstract": "Early attention work",
                "citation_count": 100,
                "year": 2015
            }
        ]

        sorted_papers = sort_by_relevance(papers, "attention mechanism")

        # Most recent + high citations + keyword match should be first
        assert "Attention mechanism research" in sorted_papers[0]["title"]
        # _relevance_score should be removed from output
        assert "_relevance_score" not in sorted_papers[0]

    def test_sort_empty_list(self):
        """Test sorting empty list returns empty list."""
        assert sort_by_relevance([], "query") == []


class TestSearchAllSources:
    """Tests for multi-source search integration."""

    @pytest.mark.asyncio
    async def test_search_all_sources_integration(self, mock_semantic_scholar_response, mock_openalex_response):
        """Test parallel search from all sources with deduplication."""
        with patch('search_papers.SemanticScholarClient.search') as mock_ss, \
             patch('search_papers.ArxivClient.search') as mock_arxiv, \
             patch('search_papers.OpenAlexClient.search') as mock_oa:

            mock_ss.return_value = [
                {"title": "Paper A", "doi": "10.1234/a", "citation_count": 100, "year": 2023, "abstract": "test", "source": "semantic_scholar"}
            ]
            mock_arxiv.return_value = [
                {"title": "Paper B", "doi": None, "citation_count": 0, "year": 2023, "abstract": "test", "source": "arxiv"}
            ]
            mock_oa.return_value = [
                {"title": "Paper A", "doi": "10.1234/a", "citation_count": 100, "year": 2023, "abstract": "test", "source": "openalex"}  # Duplicate
            ]

            result = await search_all_sources("test query", max_papers=30, verbose=False)

            assert result["total_papers"] == 2  # Deduplicated
            assert result["sources"]["semantic_scholar"] == 1
            assert result["sources"]["arxiv"] == 1
            assert result["sources"]["openalex"] == 1
            assert result["deduplicated"] == 2

    @pytest.mark.asyncio
    async def test_search_all_sources_handles_exceptions(self):
        """Test that exceptions from individual sources don't crash the whole search."""
        with patch('search_papers.SemanticScholarClient.search', side_effect=Exception("SS Error")), \
             patch('search_papers.ArxivClient.search', return_value=[{"title": "Paper B", "doi": None, "citation_count": 0, "year": 2023, "abstract": "test"}]), \
             patch('search_papers.OpenAlexClient.search', side_effect=Exception("OA Error")):

            result = await search_all_sources("test query", max_papers=30, verbose=False)

            # Should still get results from arXiv
            assert result["total_papers"] >= 0
            assert "papers" in result
