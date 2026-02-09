"""
Unit tests for tools/ollama_generate.py
"""

import pytest
from unittest.mock import MagicMock, patch, mock_open
import json
import sys
import os

# Add tools directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'tools'))

from ollama_generate import (
    get_ollama_config,
    health_check,
    load_file_content,
    build_prompt,
    extract_json_with_regex,
    call_ollama_generate,
    generate_with_retry
)


class TestOllamaConfig:
    """Tests for Ollama configuration."""

    def test_get_ollama_config_defaults(self):
        """Test default configuration values."""
        with patch.dict(os.environ, {}, clear=True):
            base_url, model = get_ollama_config()
            assert base_url == 'http://localhost:11434'
            assert model == 'llama3.2'

    def test_get_ollama_config_from_env(self):
        """Test configuration from environment variables."""
        with patch.dict(os.environ, {
            'OLLAMA_BASE_URL': 'http://custom:8080',
            'OLLAMA_MODEL': 'codellama'
        }):
            base_url, model = get_ollama_config()
            assert base_url == 'http://custom:8080'
            assert model == 'codellama'


class TestHealthCheck:
    """Tests for Ollama health check."""

    def test_health_check_success(self, mock_ollama_tags_response):
        """Test successful health check."""
        with patch('requests.get') as mock_get:
            mock_response = MagicMock()
            mock_response.json.return_value = mock_ollama_tags_response
            mock_response.raise_for_status = MagicMock()
            mock_get.return_value = mock_response

            result = health_check('http://localhost:11434', 'llama3.2')
            assert result is True

    def test_health_check_model_not_found_warning(self, mock_ollama_tags_response, capsys):
        """Test warning when requested model is not found."""
        with patch('requests.get') as mock_get:
            mock_response = MagicMock()
            mock_response.json.return_value = mock_ollama_tags_response
            mock_response.raise_for_status = MagicMock()
            mock_get.return_value = mock_response

            result = health_check('http://localhost:11434', 'nonexistent-model')

            # Should still return True but print warning
            assert result is True
            captured = capsys.readouterr()
            assert "Model 'nonexistent-model' not found" in captured.err

    def test_health_check_connection_error(self, capsys):
        """Test health check when Ollama server is not running."""
        with patch('requests.get', side_effect=Exception("Connection refused")):
            result = health_check('http://localhost:11434', 'llama3.2')
            assert result is False
            captured = capsys.readouterr()
            assert "Cannot connect to Ollama server" in captured.err or "Error during health check" in captured.err

    def test_health_check_timeout(self, capsys):
        """Test health check timeout."""
        import requests
        with patch('requests.get', side_effect=requests.exceptions.Timeout):
            result = health_check('http://localhost:11434', 'llama3.2')
            assert result is False
            captured = capsys.readouterr()
            assert "timed out" in captured.err


class TestFileLoading:
    """Tests for file content loading."""

    def test_load_file_content_success(self):
        """Test successful file loading."""
        mock_content = "Test prompt content"
        with patch('builtins.open', mock_open(read_data=mock_content)):
            content = load_file_content('test.txt')
            assert content == mock_content

    def test_load_file_content_none_path(self):
        """Test loading with None path returns empty string."""
        content = load_file_content(None)
        assert content == ""

    def test_load_file_content_file_not_found(self):
        """Test file not found error exits."""
        with patch('builtins.open', side_effect=FileNotFoundError):
            with pytest.raises(SystemExit):
                load_file_content('nonexistent.txt')

    def test_build_prompt_with_context(self):
        """Test building prompt with context."""
        prompt = "Generate ideas"
        context = "Paper 1: Title A\nPaper 2: Title B"

        result = build_prompt(prompt, context)

        assert "Generate ideas" in result
        assert "--- 컨텍스트 ---" in result
        assert "Paper 1: Title A" in result

    def test_build_prompt_without_context(self):
        """Test building prompt without context."""
        prompt = "Generate ideas"
        result = build_prompt(prompt, "")
        assert result == prompt


class TestJsonExtraction:
    """Tests for JSON extraction with regex."""

    def test_extract_json_array(self):
        """Test extracting JSON array from text."""
        text = 'Some text before [{"key": "value"}] some text after'
        result = extract_json_with_regex(text)
        assert result == [{"key": "value"}]

    def test_extract_json_object(self):
        """Test extracting JSON object from text."""
        text = 'Some text before {"key": "value"} some text after'
        result = extract_json_with_regex(text)
        assert result == {"key": "value"}

    def test_extract_json_invalid_returns_none(self):
        """Test that invalid JSON returns None."""
        text = 'No JSON here at all'
        result = extract_json_with_regex(text)
        assert result is None

    def test_extract_json_malformed_returns_none(self):
        """Test that malformed JSON returns None."""
        text = '[{"key": "value"'  # Missing closing brackets
        result = extract_json_with_regex(text)
        assert result is None


class TestOllamaGenerate:
    """Tests for Ollama API calls."""

    def test_call_ollama_generate_success(self, mock_ollama_response):
        """Test successful Ollama API call."""
        with patch('requests.post') as mock_post:
            mock_response = MagicMock()
            mock_response.json.return_value = mock_ollama_response
            mock_response.raise_for_status = MagicMock()
            mock_post.return_value = mock_response

            result = call_ollama_generate(
                'http://localhost:11434',
                'llama3.2',
                'Test prompt'
            )

            assert result['model'] == 'llama3.2'
            assert 'response' in result

    def test_call_ollama_generate_timeout(self):
        """Test Ollama API timeout."""
        import requests
        with patch('requests.post', side_effect=requests.exceptions.Timeout):
            with pytest.raises(requests.exceptions.Timeout):
                call_ollama_generate(
                    'http://localhost:11434',
                    'llama3.2',
                    'Test prompt'
                )

    def test_call_ollama_generate_request_error(self):
        """Test Ollama API request error."""
        import requests
        with patch('requests.post', side_effect=requests.exceptions.RequestException("API Error")):
            with pytest.raises(requests.exceptions.RequestException):
                call_ollama_generate(
                    'http://localhost:11434',
                    'llama3.2',
                    'Test prompt'
                )


class TestGenerateWithRetry:
    """Tests for generate_with_retry logic."""

    def test_generate_with_retry_success_first_attempt(self, capsys):
        """Test successful JSON parsing on first attempt."""
        valid_json = json.dumps([{"title": "Test", "motivation": "test"}])

        with patch('ollama_generate.call_ollama_generate') as mock_call:
            mock_call.return_value = {'response': valid_json}

            result = generate_with_retry('http://localhost:11434', 'llama3.2', 'prompt', max_retries=3)

            assert isinstance(result, list)
            assert len(result) == 1
            assert result[0]['title'] == 'Test'

            captured = capsys.readouterr()
            assert "Successfully parsed JSON on attempt 1" in captured.err

    def test_generate_with_retry_fails_then_succeeds(self, capsys):
        """Test JSON parsing failure then success with retry."""
        invalid_json = "This is not JSON"
        valid_json = json.dumps([{"title": "Test"}])

        with patch('ollama_generate.call_ollama_generate') as mock_call:
            mock_call.side_effect = [
                {'response': invalid_json},
                {'response': valid_json}
            ]

            result = generate_with_retry('http://localhost:11434', 'llama3.2', 'prompt', max_retries=3)

            assert isinstance(result, list)
            assert len(result) == 1

            captured = capsys.readouterr()
            assert "Attempt 1" in captured.err
            assert "Retrying with explicit JSON instruction" in captured.err

    def test_generate_with_retry_regex_fallback(self, capsys):
        """Test regex extraction as fallback on final attempt."""
        json_embedded = "Here's the result: [{'title': 'Test'}]"  # Single quotes - invalid JSON
        valid_json_embedded = 'Here is the data: [{"title": "Test"}]'

        with patch('ollama_generate.call_ollama_generate') as mock_call:
            mock_call.side_effect = [
                {'response': 'invalid1'},
                {'response': 'invalid2'},
                {'response': 'invalid3'},
                {'response': valid_json_embedded}  # Last attempt
            ]

            result = generate_with_retry('http://localhost:11434', 'llama3.2', 'prompt', max_retries=3)

            assert isinstance(result, list)
            assert len(result) == 1

            captured = capsys.readouterr()
            assert "regex extraction" in captured.err

    def test_generate_with_retry_all_attempts_fail(self, capsys):
        """Test all retry attempts fail returns empty array."""
        with patch('ollama_generate.call_ollama_generate') as mock_call:
            mock_call.return_value = {'response': 'completely invalid'}

            result = generate_with_retry('http://localhost:11434', 'llama3.2', 'prompt', max_retries=2)

            assert result == []

            captured = capsys.readouterr()
            assert "Could not parse or extract JSON after all retries" in captured.err

    def test_generate_with_retry_exception_handling(self, capsys):
        """Test exception handling during retries."""
        with patch('ollama_generate.call_ollama_generate', side_effect=Exception("Network error")):
            result = generate_with_retry('http://localhost:11434', 'llama3.2', 'prompt', max_retries=2)

            assert result == []

            captured = capsys.readouterr()
            assert "All retry attempts failed" in captured.err
