#!/usr/bin/env python3
"""
Ollama Generate Script - Call Ollama REST API with retry logic
"""

import argparse
import json
import os
import re
import sys
from typing import Dict, Any, Optional
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


def get_ollama_config() -> tuple[str, str]:
    """Get Ollama base URL and default model from environment."""
    base_url = os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434')
    model = os.getenv('OLLAMA_MODEL', 'llama3.2')
    return base_url, model


def health_check(base_url: str, model: str) -> bool:
    """
    Check if Ollama server is running and model is available.

    Returns:
        True if server and model are available, False otherwise
    """
    try:
        response = requests.get(f"{base_url}/api/tags", timeout=5)
        response.raise_for_status()

        tags_data = response.json()
        models = tags_data.get('models', [])

        # Check if requested model exists
        model_names = [m.get('name', '').split(':')[0] for m in models]
        if model.split(':')[0] not in model_names:
            print(f"Warning: Model '{model}' not found in available models: {model_names}",
                  file=sys.stderr)
            print(f"Warning: Attempting to use model anyway...", file=sys.stderr)

        return True

    except requests.exceptions.ConnectionError:
        print(f"Error: Cannot connect to Ollama server at {base_url}", file=sys.stderr)
        print("Make sure Ollama is running with: ollama serve", file=sys.stderr)
        return False
    except requests.exceptions.Timeout:
        print(f"Error: Connection to Ollama server timed out", file=sys.stderr)
        return False
    except Exception as e:
        print(f"Error during health check: {e}", file=sys.stderr)
        return False


def load_file_content(file_path: Optional[str]) -> str:
    """Load content from a file if path is provided."""
    if not file_path:
        return ""

    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        print(f"Error: File not found: {file_path}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error reading file {file_path}: {e}", file=sys.stderr)
        sys.exit(1)


def build_prompt(prompt_content: str, context_content: str) -> str:
    """Build combined prompt with context."""
    if not context_content:
        return prompt_content

    return f"{prompt_content}\n\n--- 컨텍스트 ---\n{context_content}"


def extract_json_with_regex(text: str) -> Optional[Any]:
    """
    Attempt to extract JSON from text using regex.
    Looks for array [...] or object {...} patterns.
    """
    # Try to find JSON array
    array_match = re.search(r'\[[\s\S]*\]', text)
    if array_match:
        try:
            return json.loads(array_match.group(0))
        except json.JSONDecodeError:
            pass

    # Try to find JSON object
    object_match = re.search(r'\{[\s\S]*\}', text)
    if object_match:
        try:
            return json.loads(object_match.group(0))
        except json.JSONDecodeError:
            pass

    return None


def call_ollama_generate(base_url: str, model: str, prompt: str, retry_suffix: str = "") -> Dict[str, Any]:
    """
    Call Ollama generate API.

    Args:
        base_url: Ollama server base URL
        model: Model name to use
        prompt: Prompt text
        retry_suffix: Additional text to append for retries

    Returns:
        API response as dictionary
    """
    final_prompt = prompt + retry_suffix

    payload = {
        "model": model,
        "prompt": final_prompt,
        "format": "json",
        "stream": False
    }

    try:
        response = requests.post(
            f"{base_url}/api/generate",
            json=payload,
            timeout=300  # 5 minutes timeout
        )
        response.raise_for_status()
        return response.json()

    except requests.exceptions.Timeout:
        print("Error: Request to Ollama timed out", file=sys.stderr)
        raise
    except requests.exceptions.RequestException as e:
        print(f"Error calling Ollama API: {e}", file=sys.stderr)
        raise


def generate_with_retry(base_url: str, model: str, prompt: str, max_retries: int = 3) -> Any:
    """
    Call Ollama and parse JSON with retry logic.

    Args:
        base_url: Ollama server base URL
        model: Model name
        prompt: Prompt text
        max_retries: Maximum number of retries (default 3, total 4 attempts)

    Returns:
        Parsed JSON result or empty array on failure
    """
    retry_suffix = ""
    total_attempts = max_retries + 1

    for attempt in range(total_attempts):
        try:
            # Call Ollama
            response = call_ollama_generate(base_url, model, prompt, retry_suffix)
            response_text = response.get('response', '')

            # Try to parse JSON
            try:
                result = json.loads(response_text)
                print(f"Successfully parsed JSON on attempt {attempt + 1}", file=sys.stderr)
                return result

            except json.JSONDecodeError as e:
                print(f"Attempt {attempt + 1}/{total_attempts}: JSON parse error: {e}",
                      file=sys.stderr)

                # If not last attempt, add retry suffix
                if attempt < max_retries:
                    retry_suffix = "\n\n반드시 유효한 JSON 배열만 출력하세요."
                    print("Retrying with explicit JSON instruction...", file=sys.stderr)
                    continue

                # Last attempt - try regex extraction
                print("Final attempt: trying regex extraction...", file=sys.stderr)
                extracted = extract_json_with_regex(response_text)

                if extracted is not None:
                    print("Successfully extracted JSON with regex", file=sys.stderr)
                    return extracted
                else:
                    print("Warning: Could not parse or extract JSON after all retries",
                          file=sys.stderr)
                    print(f"Raw response: {response_text[:200]}...", file=sys.stderr)
                    return []

        except Exception as e:
            print(f"Attempt {attempt + 1}/{total_attempts}: Error: {e}", file=sys.stderr)
            if attempt == max_retries:
                print("Warning: All retry attempts failed", file=sys.stderr)
                return []

    return []


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Generate content using Ollama with retry logic'
    )
    parser.add_argument(
        '--prompt-file',
        required=True,
        help='Path to prompt template file'
    )
    parser.add_argument(
        '--context-file',
        help='Path to context file (optional)'
    )
    parser.add_argument(
        '--output',
        required=True,
        help='Path to output JSON file'
    )
    parser.add_argument(
        '--model',
        help='Ollama model name (default: from env or llama3.2)'
    )
    parser.add_argument(
        '--max-retries',
        type=int,
        default=3,
        help='Maximum number of retries (default: 3)'
    )

    args = parser.parse_args()

    # Get configuration
    base_url, default_model = get_ollama_config()
    model = args.model or default_model

    print(f"Using Ollama at {base_url} with model {model}", file=sys.stderr)

    # Health check
    if not health_check(base_url, model):
        print("Warning: Health check failed, writing empty result", file=sys.stderr)
        result = []
    else:
        # Load prompt and context
        prompt_content = load_file_content(args.prompt_file)
        context_content = load_file_content(args.context_file)

        # Build combined prompt
        combined_prompt = build_prompt(prompt_content, context_content)

        # Generate with retry
        result = generate_with_retry(base_url, model, combined_prompt, args.max_retries)

    # Write output
    try:
        os.makedirs(os.path.dirname(args.output), exist_ok=True)
        with open(args.output, 'w', encoding='utf-8') as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        print(f"Output written to {args.output}", file=sys.stderr)

    except Exception as e:
        print(f"Error writing output file: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
