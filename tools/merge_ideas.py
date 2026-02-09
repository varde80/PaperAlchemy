#!/usr/bin/env python3
"""
Merge idea files from multiple LLMs and deduplicate based on Jaccard similarity.
"""

import argparse
import json
from pathlib import Path
from typing import List, Dict, Set


STOP_WORDS = {
    "the", "a", "an", "in", "of", "for", "and", "to", "on", "with",
    "is", "are", "that", "this", "by", "from", "as", "at"
}


def tokenize(text: str) -> Set[str]:
    """
    Tokenize text by splitting on whitespace and removing stop words.

    Args:
        text: Input text to tokenize

    Returns:
        Set of lowercase tokens excluding stop words and single-character tokens
    """
    tokens = text.lower().split()
    return {t for t in tokens if t not in STOP_WORDS and len(t) > 1}


def jaccard_similarity(title_a: str, title_b: str) -> float:
    """
    Calculate Jaccard similarity between two titles.

    Args:
        title_a: First title
        title_b: Second title

    Returns:
        Jaccard coefficient (0.0 to 1.0)
    """
    tokens_a = tokenize(title_a)
    tokens_b = tokenize(title_b)

    if not tokens_a or not tokens_b:
        return 0.0

    intersection = tokens_a & tokens_b
    union = tokens_a | tokens_b

    return len(intersection) / len(union)


def merge_ideas(all_ideas: List[Dict], threshold: float = 0.6) -> List[Dict]:
    """
    Merge ideas and deduplicate based on Jaccard similarity threshold.

    Args:
        all_ideas: List of idea dictionaries with 'source_llm' key
        threshold: Jaccard similarity threshold for deduplication (default: 0.6)

    Returns:
        Deduplicated list of ideas with merged source_llm arrays
    """
    if not all_ideas:
        return []

    merged = []

    for idea in all_ideas:
        # Find similar ideas in merged list
        similar_idx = None
        max_similarity = 0.0

        for idx, existing in enumerate(merged):
            similarity = jaccard_similarity(idea["title"], existing["title"])
            if similarity > threshold and similarity > max_similarity:
                similar_idx = idx
                max_similarity = similarity

        if similar_idx is not None:
            # Merge with existing similar idea
            existing = merged[similar_idx]

            # Keep the longer (more detailed) version
            idea_length = len(idea.get("motivation", "")) + len(idea.get("methodology", ""))
            existing_length = len(existing.get("motivation", "")) + len(existing.get("methodology", ""))

            if idea_length > existing_length:
                # Replace with longer version, but merge source_llm
                source_llms = existing["source_llm"]
                if isinstance(idea["source_llm"], list):
                    source_llms.extend(idea["source_llm"])
                else:
                    source_llms.append(idea["source_llm"])

                idea["source_llm"] = sorted(list(set(source_llms)))
                merged[similar_idx] = idea
            else:
                # Keep existing, but add new source_llm
                if isinstance(idea["source_llm"], list):
                    existing["source_llm"].extend(idea["source_llm"])
                else:
                    existing["source_llm"].append(idea["source_llm"])
                existing["source_llm"] = sorted(list(set(existing["source_llm"])))
        else:
            # No similar idea found, add as new
            if not isinstance(idea["source_llm"], list):
                idea["source_llm"] = [idea["source_llm"]]
            merged.append(idea)

    return merged


def main():
    """Main entry point for merge_ideas CLI."""
    parser = argparse.ArgumentParser(
        description="Merge and deduplicate research ideas from multiple LLM sources"
    )
    parser.add_argument("--claude", type=str, help="Path to Claude ideas JSON file")
    parser.add_argument("--codex", type=str, help="Path to Codex ideas JSON file")
    parser.add_argument("--gemini", type=str, help="Path to Gemini ideas JSON file")
    parser.add_argument("--ollama", type=str, help="Path to Ollama ideas JSON file")
    parser.add_argument("--output", type=str, required=True, help="Output JSON file path")
    parser.add_argument(
        "--threshold",
        type=float,
        default=0.6,
        help="Jaccard similarity threshold for deduplication (default: 0.6)"
    )

    args = parser.parse_args()

    # Collect all ideas from available sources
    all_ideas = []
    sources = [
        ("claude", args.claude),
        ("codex", args.codex),
        ("gemini", args.gemini),
        ("ollama", args.ollama)
    ]

    for source_name, file_path in sources:
        if not file_path:
            continue

        path = Path(file_path)
        if not path.exists():
            print(f"Warning: {source_name} file not found: {file_path}")
            continue

        try:
            with open(path, "r", encoding="utf-8") as f:
                ideas = json.load(f)

            # Add source_llm to each idea
            for idea in ideas:
                idea["source_llm"] = source_name

            all_ideas.extend(ideas)
            print(f"Loaded {len(ideas)} ideas from {source_name}")
        except json.JSONDecodeError as e:
            print(f"Error parsing {source_name} file: {e}")
        except Exception as e:
            print(f"Error reading {source_name} file: {e}")

    # Merge and deduplicate
    merged_ideas = merge_ideas(all_ideas, threshold=args.threshold)

    # Write output
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(merged_ideas, f, indent=2, ensure_ascii=False)

    print(f"\nMerged {len(all_ideas)} ideas into {len(merged_ideas)} unique ideas")
    print(f"Output written to: {output_path}")


if __name__ == "__main__":
    main()
