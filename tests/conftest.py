"""
Pytest configuration and shared fixtures for PaperAlchemy tests.
"""

import json
import pytest
from pathlib import Path

FIXTURES_DIR = Path(__file__).parent / "fixtures"


@pytest.fixture
def sample_papers():
    """Load sample papers data from fixtures."""
    with open(FIXTURES_DIR / "sample_papers.json", "r", encoding="utf-8") as f:
        return json.load(f)


@pytest.fixture
def sample_analysis():
    """Load sample analysis data from fixtures."""
    with open(FIXTURES_DIR / "sample_analysis.json", "r", encoding="utf-8") as f:
        return json.load(f)


@pytest.fixture
def sample_ideas():
    """Load sample ideas data from fixtures."""
    with open(FIXTURES_DIR / "sample_ideas.json", "r", encoding="utf-8") as f:
        return json.load(f)


@pytest.fixture
def sample_evaluation():
    """Load sample evaluation data from fixtures."""
    with open(FIXTURES_DIR / "sample_evaluation.json", "r", encoding="utf-8") as f:
        return json.load(f)


@pytest.fixture
def sample_mcp_output():
    """Load sample MCP output text from fixtures."""
    with open(FIXTURES_DIR / "sample_mcp_output.txt", "r", encoding="utf-8") as f:
        return f.read()


@pytest.fixture
def mock_semantic_scholar_response():
    """Mock response for Semantic Scholar API."""
    return {
        "data": [
            {
                "paperId": "test123",
                "title": "Attention Is All You Need",
                "authors": [{"name": "Vaswani et al."}],
                "year": 2017,
                "abstract": "The dominant sequence transduction models...",
                "citationCount": 50000,
                "venue": "NeurIPS",
                "url": "https://semanticscholar.org/paper/test123",
                "externalIds": {"DOI": "10.5555/test123"}
            }
        ]
    }


@pytest.fixture
def mock_openalex_response():
    """Mock response for OpenAlex API."""
    return {
        "results": [
            {
                "id": "https://openalex.org/W12345",
                "title": "Deep Learning Survey",
                "authorships": [
                    {"author": {"display_name": "John Doe"}},
                    {"author": {"display_name": "Jane Smith"}}
                ],
                "publication_year": 2023,
                "abstract": "This paper surveys deep learning methods...",
                "cited_by_count": 100,
                "primary_location": {
                    "source": {"display_name": "Nature"}
                },
                "doi": "10.1038/test",
            }
        ]
    }


@pytest.fixture
def mock_ollama_response():
    """Mock response for Ollama API."""
    return {
        "model": "llama3.2",
        "response": json.dumps([
            {
                "title": "Novel Attention Mechanism",
                "motivation": "Current attention mechanisms have limitations...",
                "methodology": "We propose a new sparse attention approach...",
                "expected_contribution": "Improved efficiency and performance..."
            }
        ])
    }


@pytest.fixture
def mock_ollama_tags_response():
    """Mock response for Ollama tags endpoint."""
    return {
        "models": [
            {"name": "llama3.2:latest"},
            {"name": "codellama:latest"}
        ]
    }
