"""
Unit tests for tools/merge_ideas.py
"""

import pytest
import sys
import os

# Add tools directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'tools'))

from merge_ideas import tokenize, jaccard_similarity, merge_ideas, STOP_WORDS


class TestTokenize:
    """Tests for text tokenization."""

    def test_tokenize_basic(self):
        """Test basic tokenization."""
        text = "Attention mechanism for transformers"
        tokens = tokenize(text)

        assert "attention" in tokens
        assert "mechanism" in tokens
        assert "transformers" in tokens
        assert len(tokens) == 3

    def test_tokenize_removes_stop_words(self):
        """Test that stop words are removed."""
        text = "The attention mechanism is a key component"
        tokens = tokenize(text)

        # Stop words should be removed
        assert "the" not in tokens
        assert "is" not in tokens
        assert "a" not in tokens

        # Content words should remain
        assert "attention" in tokens
        assert "mechanism" in tokens
        assert "key" in tokens
        assert "component" in tokens

    def test_tokenize_lowercase_conversion(self):
        """Test that tokens are converted to lowercase."""
        text = "Attention Mechanism TRANSFORMERS"
        tokens = tokenize(text)

        assert "attention" in tokens
        assert "mechanism" in tokens
        assert "transformers" in tokens

        # No uppercase tokens should exist
        assert "Attention" not in tokens
        assert "TRANSFORMERS" not in tokens

    def test_tokenize_removes_single_characters(self):
        """Test that single character tokens are removed."""
        text = "a b test x data"
        tokens = tokenize(text)

        # Single characters and stop words removed
        assert "x" not in tokens
        assert "b" not in tokens
        assert "a" not in tokens

        # Multi-character tokens remain
        assert "test" in tokens
        assert "data" in tokens

    def test_tokenize_empty_string(self):
        """Test tokenization of empty string."""
        tokens = tokenize("")
        assert len(tokens) == 0

    def test_tokenize_only_stop_words(self):
        """Test tokenization of text with only stop words."""
        text = "the a an is are"
        tokens = tokenize(text)
        assert len(tokens) == 0


class TestJaccardSimilarity:
    """Tests for Jaccard similarity calculation."""

    def test_jaccard_identical_titles(self):
        """Test that identical titles have similarity 1.0."""
        title_a = "Novel attention mechanism for neural networks"
        title_b = "Novel attention mechanism for neural networks"

        similarity = jaccard_similarity(title_a, title_b)
        assert similarity == 1.0

    def test_jaccard_completely_different(self):
        """Test that completely different titles have similarity 0.0."""
        title_a = "Attention mechanism transformers"
        title_b = "Quantum computing algorithms"

        similarity = jaccard_similarity(title_a, title_b)
        assert similarity == 0.0

    def test_jaccard_partial_overlap(self):
        """Test partial overlap calculation."""
        title_a = "Deep learning attention mechanism"
        title_b = "Attention mechanism for transformers"

        similarity = jaccard_similarity(title_a, title_b)

        # Should have some overlap (attention, mechanism)
        assert 0 < similarity < 1
        # Specifically: intersection = {attention, mechanism}, union = {deep, learning, attention, mechanism, transformers}
        assert similarity == 2 / 5  # 0.4

    def test_jaccard_case_insensitive(self):
        """Test that similarity is case-insensitive."""
        title_a = "ATTENTION MECHANISM"
        title_b = "attention mechanism"

        similarity = jaccard_similarity(title_a, title_b)
        assert similarity == 1.0

    def test_jaccard_empty_titles(self):
        """Test similarity with empty titles returns 0.0."""
        assert jaccard_similarity("", "test") == 0.0
        assert jaccard_similarity("test", "") == 0.0
        assert jaccard_similarity("", "") == 0.0

    def test_jaccard_only_stop_words(self):
        """Test similarity when titles contain only stop words."""
        title_a = "the is a"
        title_b = "an are the"

        similarity = jaccard_similarity(title_a, title_b)
        assert similarity == 0.0


class TestMergeIdeas:
    """Tests for idea merging and deduplication."""

    def test_merge_similar_ideas(self):
        """Test that similar ideas are merged."""
        ideas = [
            {
                "title": "Novel attention mechanism for transformers",
                "motivation": "Short motivation",
                "methodology": "Short method",
                "source_llm": "claude"
            },
            {
                "title": "Attention mechanism for transformers",
                "motivation": "Much longer and more detailed motivation text",
                "methodology": "Much longer and more detailed methodology text",
                "source_llm": "gemini"
            }
        ]

        merged = merge_ideas(ideas, threshold=0.6)

        # Should merge into one (Jaccard > 0.6)
        assert len(merged) == 1
        # Should keep the longer version
        assert "Much longer" in merged[0]["motivation"]
        # Should merge source_llm
        assert set(merged[0]["source_llm"]) == {"claude", "gemini"}

    def test_merge_keeps_dissimilar_ideas(self):
        """Test that dissimilar ideas are kept separate."""
        ideas = [
            {
                "title": "Attention mechanism for transformers",
                "motivation": "test",
                "methodology": "test",
                "source_llm": "claude"
            },
            {
                "title": "Quantum computing algorithms",
                "motivation": "test",
                "methodology": "test",
                "source_llm": "gemini"
            }
        ]

        merged = merge_ideas(ideas, threshold=0.6)

        # Should keep both (Jaccard = 0.0 < 0.6)
        assert len(merged) == 2

    def test_merge_converts_source_llm_to_list(self):
        """Test that source_llm is converted to list."""
        ideas = [
            {
                "title": "Test idea",
                "motivation": "test",
                "methodology": "test",
                "source_llm": "claude"
            }
        ]

        merged = merge_ideas(ideas, threshold=0.6)

        assert isinstance(merged[0]["source_llm"], list)
        assert merged[0]["source_llm"] == ["claude"]

    def test_merge_handles_existing_list_source_llm(self):
        """Test merging when source_llm is already a list."""
        ideas = [
            {
                "title": "Novel attention mechanism",
                "motivation": "short",
                "methodology": "short",
                "source_llm": ["claude", "codex"]
            },
            {
                "title": "Attention mechanism novel approach",
                "motivation": "much longer motivation",
                "methodology": "much longer methodology",
                "source_llm": "gemini"
            }
        ]

        merged = merge_ideas(ideas, threshold=0.6)

        # Should merge and combine source_llm lists
        assert len(merged) == 1
        assert set(merged[0]["source_llm"]) == {"claude", "codex", "gemini"}

    def test_merge_empty_list(self):
        """Test merging empty list returns empty list."""
        merged = merge_ideas([], threshold=0.6)
        assert merged == []

    def test_merge_single_idea(self):
        """Test merging single idea returns it with source_llm as list."""
        ideas = [
            {
                "title": "Test",
                "motivation": "test",
                "methodology": "test",
                "source_llm": "claude"
            }
        ]

        merged = merge_ideas(ideas, threshold=0.6)

        assert len(merged) == 1
        assert isinstance(merged[0]["source_llm"], list)

    def test_merge_three_similar_ideas(self):
        """Test merging three similar ideas."""
        ideas = [
            {
                "title": "Attention mechanism transformers",
                "motivation": "short",
                "methodology": "short",
                "source_llm": "claude"
            },
            {
                "title": "Attention mechanism for transformers",
                "motivation": "medium length text",
                "methodology": "medium length text",
                "source_llm": "gemini"
            },
            {
                "title": "Novel attention transformers mechanism",
                "motivation": "very long and detailed motivation text here",
                "methodology": "very long and detailed methodology text here",
                "source_llm": "codex"
            }
        ]

        merged = merge_ideas(ideas, threshold=0.6)

        # All should merge into one
        assert len(merged) == 1
        # Should keep the longest version
        assert "very long and detailed" in merged[0]["motivation"]
        # Should have all three sources
        assert set(merged[0]["source_llm"]) == {"claude", "gemini", "codex"}

    def test_merge_threshold_boundary(self):
        """Test merging behavior at threshold boundary."""
        ideas = [
            {
                "title": "deep learning attention",  # 3 tokens
                "motivation": "test",
                "methodology": "test",
                "source_llm": "claude"
            },
            {
                "title": "attention transformers",  # 2 tokens, 1 overlap (attention)
                "motivation": "test",
                "methodology": "test",
                "source_llm": "gemini"
            }
        ]

        # Jaccard = 1/4 = 0.25
        merged = merge_ideas(ideas, threshold=0.6)
        assert len(merged) == 2  # Should NOT merge (0.25 < 0.6)

        merged = merge_ideas(ideas, threshold=0.2)
        assert len(merged) == 1  # Should merge (0.25 > 0.2)

    def test_merge_sorts_source_llm(self):
        """Test that source_llm arrays are sorted."""
        ideas = [
            {
                "title": "Attention mechanism",
                "motivation": "short",
                "methodology": "short",
                "source_llm": "gemini"
            },
            {
                "title": "Novel attention mechanism",
                "motivation": "much longer text",
                "methodology": "much longer text",
                "source_llm": "claude"
            }
        ]

        merged = merge_ideas(ideas, threshold=0.6)

        assert len(merged) == 1
        # Should be sorted alphabetically
        assert merged[0]["source_llm"] == ["claude", "gemini"]

    def test_merge_deduplicates_source_llm(self):
        """Test that duplicate source_llm entries are removed."""
        # Jaccard("attention mechanism", "attention mechanism approach") = 2/3 = 0.667 > 0.6
        ideas = [
            {
                "title": "Attention mechanism",
                "motivation": "short",
                "methodology": "short",
                "source_llm": ["claude", "gemini"]
            },
            {
                "title": "Attention mechanism approach",
                "motivation": "longer text here",
                "methodology": "longer text here",
                "source_llm": ["claude", "codex"]  # claude appears in both
            }
        ]

        merged = merge_ideas(ideas, threshold=0.6)

        assert len(merged) == 1
        # Should deduplicate and sort
        assert merged[0]["source_llm"] == ["claude", "codex", "gemini"]
