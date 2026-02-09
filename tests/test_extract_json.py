"""
Unit tests for tools/extract_json.py
"""

import pytest
import json
import sys
import os

# Add tools directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'tools'))

from extract_json import extract_json, validate_schema


class TestExtractJson:
    """Tests for JSON extraction from various formats."""

    def test_extract_pure_json(self):
        """Test extraction of pure JSON input."""
        text = json.dumps([{"title": "Test", "motivation": "test"}])
        result = extract_json(text)

        assert isinstance(result, list)
        assert len(result) == 1
        assert result[0]["title"] == "Test"

    def test_extract_json_code_block(self):
        """Test extraction from ```json code block."""
        text = '''Here is the result:

```json
[
  {
    "title": "Novel Idea",
    "motivation": "Addressing gap"
  }
]
```

That's the output.'''

        result = extract_json(text)

        assert isinstance(result, list)
        assert len(result) == 1
        assert result[0]["title"] == "Novel Idea"

    def test_extract_plain_code_block(self):
        """Test extraction from plain ``` code block."""
        text = '''Response:

```
[{"title": "Test"}]
```
'''

        result = extract_json(text)

        assert isinstance(result, list)
        assert len(result) == 1

    def test_extract_json_with_text_around(self):
        """Test extraction when JSON is embedded in text."""
        text = '''
The analysis shows the following results:

[
  {"title": "First idea", "motivation": "reason"},
  {"title": "Second idea", "motivation": "another reason"}
]

These are the top ideas.
'''

        result = extract_json(text)

        assert isinstance(result, list)
        assert len(result) == 2
        assert result[0]["title"] == "First idea"

    def test_extract_nested_code_blocks(self):
        """Test extraction with nested or multiple code blocks."""
        text = '''
First code block:
```
not json here
```

Actual data:
```json
[{"title": "Correct"}]
```
'''

        result = extract_json(text)

        assert isinstance(result, list)
        assert result[0]["title"] == "Correct"

    def test_extract_json_object(self):
        """Test extraction of JSON object (not array)."""
        text = 'Result: {"status": "success", "count": 5}'

        result = extract_json(text)

        assert isinstance(result, dict)
        assert result["status"] == "success"
        assert result["count"] == 5

    def test_extract_json_complete_failure(self):
        """Test that completely invalid text raises ValueError."""
        text = "This is just plain text with no JSON whatsoever"

        with pytest.raises(ValueError, match="Failed to extract valid JSON"):
            extract_json(text)

    def test_extract_json_partial_brackets(self):
        """Test handling of partial brackets."""
        text = "Here is data: [incomplete"

        with pytest.raises(ValueError):
            extract_json(text)

    def test_extract_json_array_preferred_over_object(self):
        """Test that array is preferred when both array and object exist."""
        text = '''
Object: {"type": "object"}
Array: [{"type": "array"}]
'''

        result = extract_json(text)

        # Should extract the array
        assert isinstance(result, list)
        assert result[0]["type"] == "array"


class TestValidateSchema:
    """Tests for schema validation."""

    def test_validate_schema_ideas_valid(self):
        """Test validation of valid ideas schema."""
        data = [
            {
                "title": "Idea 1",
                "motivation": "Why this matters",
                "methodology": "How to do it",
                "expected_contribution": "What we get"
            }
        ]

        warnings = validate_schema(data, 'ideas')
        assert len(warnings) == 0

    def test_validate_schema_ideas_missing_fields(self):
        """Test validation detects missing required fields."""
        data = [
            {
                "title": "Idea 1",
                "motivation": "Why this matters"
                # Missing methodology and expected_contribution
            }
        ]

        warnings = validate_schema(data, 'ideas')
        assert len(warnings) > 0
        assert any("missing fields" in w for w in warnings)

    def test_validate_schema_ideas_wrong_type(self):
        """Test validation detects wrong item types."""
        data = [
            "not a dict",
            {"title": "Valid"}
        ]

        warnings = validate_schema(data, 'ideas')
        assert len(warnings) > 0
        assert any("expected dict" in w for w in warnings)

    def test_validate_schema_evaluation_valid(self):
        """Test validation of valid evaluation schema."""
        data = [
            {
                "idea_title": "Test Idea",
                "overall_score": 8.5,
                "criteria_scores": {
                    "creativity": 9,
                    "feasibility": 8
                }
            }
        ]

        warnings = validate_schema(data, 'evaluation')
        assert len(warnings) == 0

    def test_validate_schema_evaluation_missing_fields(self):
        """Test evaluation schema detects missing fields."""
        data = [
            {
                "idea_title": "Test Idea",
                "overall_score": 8.5
                # Missing criteria_scores
            }
        ]

        warnings = validate_schema(data, 'evaluation')
        assert len(warnings) > 0
        assert any("missing fields" in w for w in warnings)

    def test_validate_schema_not_list(self):
        """Test validation warns when data is not a list."""
        data = {"not": "a list"}

        warnings = validate_schema(data, 'ideas')
        assert len(warnings) > 0
        assert any("Expected list" in w for w in warnings)

    def test_validate_schema_unknown_schema(self):
        """Test validation warns for unknown schema."""
        data = []

        warnings = validate_schema(data, 'unknown_schema')
        assert len(warnings) > 0
        assert any("Unknown schema" in w for w in warnings)

    def test_validate_schema_empty_list(self):
        """Test validation of empty list returns no warnings."""
        warnings = validate_schema([], 'ideas')
        assert len(warnings) == 0


class TestExtractJsonEdgeCases:
    """Tests for edge cases in JSON extraction."""

    def test_extract_multiple_json_arrays(self):
        """Test extraction when multiple arrays exist (should get outermost)."""
        text = '''
[{"first": "array"}]
Some text
[{"second": "array"}]
'''

        result = extract_json(text)

        # Should extract from first [ to last ]
        assert isinstance(result, list)
        # The outermost extraction may capture both or just the first valid JSON

    def test_extract_json_with_unicode(self):
        """Test extraction of JSON with unicode characters."""
        text = '''
Result:
```json
[{"title": "한글 제목", "emoji": "🎉"}]
```
'''

        result = extract_json(text)

        assert isinstance(result, list)
        assert result[0]["title"] == "한글 제목"
        assert result[0]["emoji"] == "🎉"

    def test_extract_json_with_escaped_quotes(self):
        """Test extraction with escaped quotes in strings."""
        text = r'[{"title": "Test \"quoted\" text"}]'

        result = extract_json(text)

        assert isinstance(result, list)
        assert 'quoted' in result[0]["title"]

    def test_extract_json_whitespace_handling(self):
        """Test extraction handles various whitespace."""
        text = '''


        [
            {
                "title"  :  "Test"
            }
        ]


        '''

        result = extract_json(text)

        assert isinstance(result, list)
        assert result[0]["title"] == "Test"
