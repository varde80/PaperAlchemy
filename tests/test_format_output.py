"""
Unit tests for tools/format_output.py
"""

import pytest
import json
import sys
import os
from pathlib import Path
from unittest.mock import MagicMock, patch

# Add tools directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'tools'))

from format_output import (
    load_json_safe,
    load_text_safe,
    extract_topic_from_papers,
    format_idea_row,
    format_top_idea,
    generate_summary
)


class TestLoadFunctions:
    """Tests for safe file loading functions."""

    def test_load_json_safe_success(self, tmp_path):
        """Test successful JSON loading."""
        test_file = tmp_path / "test.json"
        test_data = {"key": "value"}
        test_file.write_text(json.dumps(test_data), encoding='utf-8')

        result = load_json_safe(test_file)
        assert result == test_data

    def test_load_json_safe_file_not_found(self):
        """Test loading non-existent file returns None."""
        result = load_json_safe(Path("/nonexistent/file.json"))
        assert result is None

    def test_load_json_safe_invalid_json(self, tmp_path, capsys):
        """Test loading invalid JSON returns None."""
        test_file = tmp_path / "invalid.json"
        test_file.write_text("not valid json", encoding='utf-8')

        result = load_json_safe(test_file)
        assert result is None

        captured = capsys.readouterr()
        assert "Failed to load" in captured.err

    def test_load_text_safe_success(self, tmp_path):
        """Test successful text loading."""
        test_file = tmp_path / "test.txt"
        test_content = "Test content"
        test_file.write_text(test_content, encoding='utf-8')

        result = load_text_safe(test_file)
        assert result == test_content

    def test_load_text_safe_file_not_found(self):
        """Test loading non-existent text file returns None."""
        result = load_text_safe(Path("/nonexistent/file.txt"))
        assert result is None


class TestExtractTopic:
    """Tests for topic extraction from papers data."""

    def test_extract_topic_from_metadata(self):
        """Test extracting topic from papers metadata."""
        papers_data = {
            "metadata": {
                "topic": "attention mechanisms"
            },
            "papers": []
        }

        topic = extract_topic_from_papers(papers_data)
        assert topic == "attention mechanisms"

    def test_extract_topic_no_metadata(self):
        """Test extraction when no metadata exists."""
        papers_data = {
            "papers": []
        }

        topic = extract_topic_from_papers(papers_data)
        assert topic == "Unknown"

    def test_extract_topic_none_data(self):
        """Test extraction with None input."""
        topic = extract_topic_from_papers(None)
        assert topic == "Unknown"

    def test_extract_topic_not_dict(self):
        """Test extraction with non-dict input."""
        papers_data = ["not", "a", "dict"]
        topic = extract_topic_from_papers(papers_data)
        assert topic == "Unknown"


class TestFormatIdeaRow:
    """Tests for formatting idea table rows."""

    def test_format_idea_row_basic(self):
        """Test basic idea row formatting."""
        idea = {
            "title": "Test Idea",
            "综合점수": 8.5,
            "독창성": 9.0,
            "실현가능성": 8.0,
            "영향력": 8.5,
            "시의성": 9.0,
            "source_llm": "claude"
        }

        row = format_idea_row(1, idea)

        assert "| 1 |" in row
        assert "Test Idea" in row
        assert "8.5" in row
        assert "9.0" in row
        assert "claude" in row

    def test_format_idea_row_long_title_truncation(self):
        """Test that long titles are truncated."""
        idea = {
            "title": "A" * 100,  # Very long title
            "综合점수": 8.0,
            "독창성": 8.0,
            "실현가능성": 8.0,
            "영향력": 8.0,
            "시의성": 8.0,
            "source_llm": "gemini"
        }

        row = format_idea_row(1, idea)

        # Title should be truncated to 60 chars
        assert len(idea["title"][:60]) == 60
        assert "A" * 60 in row

    def test_format_idea_row_fallback_keys(self):
        """Test formatting uses fallback keys for English field names."""
        idea = {
            "title": "Test",
            "score": 7.5,
            "creativity": 8.0,
            "feasibility": 7.0,
            "impact": 7.5,
            "timeliness": 8.0,
            "source_llm": "codex"
        }

        row = format_idea_row(1, idea)

        assert "7.5" in row
        assert "8.0" in row
        assert "codex" in row


class TestFormatTopIdea:
    """Tests for formatting top idea sections."""

    def test_format_top_idea_basic(self):
        """Test basic top idea formatting."""
        idea = {
            "title": "Novel Attention Mechanism",
            "综合점수": 9.0,
            "motivation": "Current methods have limitations",
            "methodology": "We propose a new approach",
            "expected_contribution": "Improved performance",
            "source_llm": "claude"
        }

        section = format_top_idea(1, idea)

        assert "### 1. Novel Attention Mechanism" in section
        assert "점수: 9.0/10" in section
        assert "- 동기: Current methods have limitations" in section
        assert "- 방법론: We propose a new approach" in section
        assert "- 기대 기여: Improved performance" in section
        assert "- 출처 LLM: claude" in section

    def test_format_top_idea_fallback_keys(self):
        """Test formatting with English fallback keys."""
        idea = {
            "title": "Test Idea",
            "score": 8.5,
            "동기": "Korean motivation",
            "방법론": "Korean methodology",
            "기대_기여": "Korean contribution",
            "source_llm": "gemini"
        }

        section = format_top_idea(2, idea)

        assert "### 2." in section
        assert "Korean motivation" in section


class TestGenerateSummary:
    """Tests for full summary generation."""

    def test_generate_summary_with_all_data(self, tmp_path):
        """Test summary generation with all input files present."""
        session_dir = tmp_path / "20260209_120000_attention"
        session_dir.mkdir()

        # Create mock data files
        papers_data = {
            "metadata": {"topic": "attention mechanisms"},
            "papers": [{"title": "Paper 1"}, {"title": "Paper 2"}]
        }
        (session_dir / "papers.json").write_text(json.dumps(papers_data), encoding='utf-8')

        analysis_data = {
            "trends": ["Trend 1", "Trend 2"],
            "gaps": ["Gap 1", "Gap 2"]
        }
        (session_dir / "analysis.json").write_text(json.dumps(analysis_data), encoding='utf-8')

        ideas_data = [
            {
                "title": "Idea 1",
                "综合점수": 9.0,
                "독창성": 9.0,
                "실현가능성": 8.5,
                "영향력": 9.0,
                "시의성": 8.5,
                "motivation": "Why",
                "methodology": "How",
                "expected_contribution": "What",
                "source_llm": "claude"
            },
            {
                "title": "Idea 2",
                "综合점수": 8.0,
                "독창성": 8.0,
                "실현가능성": 8.0,
                "영향력": 8.0,
                "시의성": 8.0,
                "motivation": "Why 2",
                "methodology": "How 2",
                "expected_contribution": "What 2",
                "source_llm": "gemini"
            }
        ]
        (session_dir / "evaluated_ideas.json").write_text(json.dumps(ideas_data), encoding='utf-8')

        proposal_text = "# Research Proposal\n\nDetailed proposal here."
        (session_dir / "proposal.md").write_text(proposal_text, encoding='utf-8')

        # Generate summary
        summary = generate_summary(session_dir)

        # Verify sections
        assert "# PaperAlchemy 연구 아이디어 보고서" in summary
        assert "## 실행 정보" in summary
        assert "attention mechanisms" in summary
        assert "수집 논문 수: 2" in summary
        assert "생성 아이디어 수: 2" in summary

        assert "## 상위 3개 연구 아이디어" in summary
        assert "### 1. Idea 1" in summary
        assert "점수: 9.0/10" in summary

        assert "## 연구 트렌드 요약" in summary
        assert "Trend 1" in summary

        assert "## 연구 갭 요약" in summary
        assert "Gap 1" in summary

        assert "## 전체 아이디어 목록" in summary
        assert "| # | 제목 |" in summary

        assert "## 상세 연구 계획서" in summary
        assert "Detailed proposal here" in summary

    def test_generate_summary_missing_files(self, tmp_path):
        """Test summary generation with missing input files."""
        session_dir = tmp_path / "20260209_120000_test"
        session_dir.mkdir()

        # No files created - all should be None

        summary = generate_summary(session_dir)

        # Should have fallback messages
        assert "*데이터 없음*" in summary
        assert "파일이 생성되지 않았습니다" in summary

    def test_generate_summary_top_3_ideas_sorting(self, tmp_path):
        """Test that top 3 ideas are sorted by score."""
        session_dir = tmp_path / "20260209_120000_test"
        session_dir.mkdir()

        ideas_data = [
            {
                "title": "Low Score Idea",
                "综合점수": 5.0,
                "독창성": 5.0,
                "실현가능성": 5.0,
                "영향력": 5.0,
                "시의성": 5.0,
                "motivation": "Low",
                "methodology": "Low",
                "expected_contribution": "Low",
                "source_llm": "claude"
            },
            {
                "title": "High Score Idea",
                "综合점수": 9.5,
                "독창성": 9.5,
                "실현가능성": 9.5,
                "영향력": 9.5,
                "시의성": 9.5,
                "motivation": "High",
                "methodology": "High",
                "expected_contribution": "High",
                "source_llm": "gemini"
            },
            {
                "title": "Medium Score Idea",
                "综合점수": 7.0,
                "독창성": 7.0,
                "실현가능성": 7.0,
                "영향력": 7.0,
                "시의성": 7.0,
                "motivation": "Med",
                "methodology": "Med",
                "expected_contribution": "Med",
                "source_llm": "codex"
            }
        ]
        (session_dir / "evaluated_ideas.json").write_text(json.dumps(ideas_data), encoding='utf-8')

        summary = generate_summary(session_dir)

        # Verify order: High (9.5) > Medium (7.0) > Low (5.0)
        high_pos = summary.find("### 1. High Score Idea")
        med_pos = summary.find("### 2. Medium Score Idea")
        low_pos = summary.find("### 3. Low Score Idea")

        assert high_pos > 0
        assert med_pos > high_pos
        assert low_pos > med_pos

    def test_generate_summary_handles_dict_ideas_format(self, tmp_path):
        """Test summary generation when ideas are wrapped in a dict."""
        session_dir = tmp_path / "20260209_120000_test"
        session_dir.mkdir()

        ideas_data = {
            "ideas": [
                {
                    "title": "Test Idea",
                    "综合점수": 8.0,
                    "독창성": 8.0,
                    "실현가능성": 8.0,
                    "영향력": 8.0,
                    "시의성": 8.0,
                    "motivation": "Test",
                    "methodology": "Test",
                    "expected_contribution": "Test",
                    "source_llm": "claude"
                }
            ]
        }
        (session_dir / "evaluated_ideas.json").write_text(json.dumps(ideas_data), encoding='utf-8')

        summary = generate_summary(session_dir)

        assert "생성 아이디어 수: 1" in summary
        assert "Test Idea" in summary

    def test_generate_summary_timestamp_parsing(self, tmp_path):
        """Test timestamp parsing from directory name."""
        session_dir = tmp_path / "20260209_143025_topic"
        session_dir.mkdir()

        summary = generate_summary(session_dir)

        # Should parse and format timestamp
        assert "2026-02-09 14:30:25" in summary
