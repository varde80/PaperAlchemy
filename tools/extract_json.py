#!/usr/bin/env python3
"""
JSON extraction utility for MCP outputs (ask_codex, ask_gemini).

Implements multi-stage parsing to handle various JSON embedding formats.
"""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Optional


def extract_json(text: str) -> Any:
    """
    Multi-stage JSON parser. Tries in order:
    1. Direct parsing (pure JSON)
    2. Code block extraction (```json or ```)
    3. Outermost JSON extraction (first [ to last ] or first { to last })

    Args:
        text: Raw text potentially containing JSON

    Returns:
        Parsed JSON data

    Raises:
        ValueError: If all parsing strategies fail
    """
    # Stage 1: Direct parsing
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # Stage 2: Code block extraction
    # Try ```json first, then plain ```
    json_block_pattern = r'```json\s*\n(.*?)\n```'
    match = re.search(json_block_pattern, text, re.DOTALL)

    if not match:
        # Try plain code block
        plain_block_pattern = r'```\s*\n(.*?)\n```'
        match = re.search(plain_block_pattern, text, re.DOTALL)

    if match:
        try:
            return json.loads(match.group(1))
        except json.JSONDecodeError:
            pass

    # Stage 3: Outermost JSON extraction
    # Try array first
    first_bracket = text.find('[')
    last_bracket = text.rfind(']')

    if first_bracket != -1 and last_bracket != -1 and first_bracket < last_bracket:
        try:
            return json.loads(text[first_bracket:last_bracket + 1])
        except json.JSONDecodeError:
            pass

    # Try object
    first_brace = text.find('{')
    last_brace = text.rfind('}')

    if first_brace != -1 and last_brace != -1 and first_brace < last_brace:
        try:
            return json.loads(text[first_brace:last_brace + 1])
        except json.JSONDecodeError:
            pass

    # Stage 4: Try to find individual JSON arrays/objects via bracket matching
    # Try to find the first complete JSON array
    for match in re.finditer(r'\[', text):
        start = match.start()
        # Find matching closing bracket
        depth = 0
        for i in range(start, len(text)):
            if text[i] == '[':
                depth += 1
            elif text[i] == ']':
                depth -= 1
                if depth == 0:
                    try:
                        return json.loads(text[start:i + 1])
                    except json.JSONDecodeError:
                        break
    # Try to find the first complete JSON object
    for match in re.finditer(r'\{', text):
        start = match.start()
        depth = 0
        for i in range(start, len(text)):
            if text[i] == '{':
                depth += 1
            elif text[i] == '}':
                depth -= 1
                if depth == 0:
                    try:
                        return json.loads(text[start:i + 1])
                    except json.JSONDecodeError:
                        break

    # All strategies failed
    raise ValueError("Failed to extract valid JSON from text")


def validate_schema(data: list, schema: str) -> list[str]:
    """
    Validate JSON data against a schema.

    Args:
        data: Parsed JSON data (expected to be a list)
        schema: Schema name ('ideas' or 'evaluation')

    Returns:
        List of warning messages (empty if valid)
    """
    warnings = []

    if not isinstance(data, list):
        warnings.append(f"Expected list for schema '{schema}', got {type(data).__name__}")
        return warnings

    if schema == 'ideas':
        required_fields = {'title', 'motivation', 'methodology', 'expected_contribution'}
        for i, item in enumerate(data):
            if not isinstance(item, dict):
                warnings.append(f"Item {i}: expected dict, got {type(item).__name__}")
                continue

            missing = required_fields - set(item.keys())
            if missing:
                warnings.append(f"Item {i}: missing fields {missing}")

    elif schema == 'evaluation':
        required_fields = {'idea_title', 'overall_score', 'criteria_scores'}
        for i, item in enumerate(data):
            if not isinstance(item, dict):
                warnings.append(f"Item {i}: expected dict, got {type(item).__name__}")
                continue

            missing = required_fields - set(item.keys())
            if missing:
                warnings.append(f"Item {i}: missing fields {missing}")

    else:
        warnings.append(f"Unknown schema: {schema}")

    return warnings


def main():
    """CLI entry point."""
    parser = argparse.ArgumentParser(
        description='Extract JSON from MCP output files'
    )
    parser.add_argument(
        '--input',
        required=True,
        help='Input file path'
    )
    parser.add_argument(
        '--output',
        required=True,
        help='Output file path'
    )
    parser.add_argument(
        '--schema',
        choices=['ideas', 'evaluation'],
        help='Optional schema validation'
    )

    args = parser.parse_args()

    # Read input
    input_path = Path(args.input)
    if not input_path.exists():
        print(f"Error: Input file not found: {args.input}", file=sys.stderr)
        sys.exit(1)

    text = input_path.read_text(encoding='utf-8')

    # Extract JSON
    try:
        data = extract_json(text)
    except ValueError as e:
        print(f"Warning: {e}", file=sys.stderr)
        print("Warning: Outputting empty array", file=sys.stderr)
        data = []

    # Validate schema if specified
    if args.schema and isinstance(data, list):
        warnings = validate_schema(data, args.schema)
        if warnings:
            print(f"Schema validation warnings for '{args.schema}':", file=sys.stderr)
            for warning in warnings:
                print(f"  - {warning}", file=sys.stderr)

    # Write output
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open('w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    print(f"Extracted JSON written to: {args.output}")


if __name__ == '__main__':
    main()
