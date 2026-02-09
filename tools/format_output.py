#!/usr/bin/env python3
"""
format_output.py - Generate final summary report from session results

Usage:
    python tools/format_output.py --session-dir output/20260209_120000_attention/
"""

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional


def load_json_safe(filepath: Path) -> Optional[Any]:
    """Load JSON file safely, return None if not found or invalid."""
    try:
        if not filepath.exists():
            return None
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"Warning: Failed to load {filepath}: {e}", file=sys.stderr)
        return None


def load_text_safe(filepath: Path) -> Optional[str]:
    """Load text file safely, return None if not found."""
    try:
        if not filepath.exists():
            return None
        return filepath.read_text(encoding='utf-8')
    except Exception as e:
        print(f"Warning: Failed to load {filepath}: {e}", file=sys.stderr)
        return None


def extract_topic_from_papers(papers_data: Optional[Dict]) -> str:
    """Extract topic from papers.json metadata."""
    if not papers_data:
        return "Unknown"

    # Check metadata
    if isinstance(papers_data, dict):
        topic = papers_data.get('topic', '')
        if topic:
            return topic
        metadata = papers_data.get('metadata', {})
        if metadata.get('topic'):
            return metadata['topic']

    return "Unknown"


def _extract_score(val):
    """Extract numeric score from either a flat number or nested dict with 'score' key."""
    if isinstance(val, dict):
        return val.get('score', 0)
    if isinstance(val, (int, float)):
        return val
    return 0


def format_idea_row(idx: int, idea: Dict[str, Any]) -> str:
    """Format a single idea as a markdown table row."""
    title = idea.get('title', 'N/A')[:60]  # Truncate long titles

    # Extract scores - handle both flat numbers and nested dicts with "score" key
    score = _extract_score(idea.get('overall_score', idea.get('score', 0)))
    creativity = _extract_score(idea.get('originality', idea.get('creativity', 0)))
    feasibility = _extract_score(idea.get('feasibility', 0))
    impact = _extract_score(idea.get('impact', 0))
    timeliness = _extract_score(idea.get('timeliness', 0))
    source_llm = idea.get('source_llm', idea.get('source', 'Unknown'))

    return f"| {idx} | {title} | {score:.1f} | {creativity:.1f} | {feasibility:.1f} | {impact:.1f} | {timeliness:.1f} | {source_llm} |"


def format_top_idea(rank: int, idea: Dict[str, Any]) -> str:
    """Format a top idea section."""
    title = idea.get('title', 'N/A')
    score = _extract_score(idea.get('overall_score', idea.get('score', 0)))
    motivation = idea.get('motivation', 'N/A')
    methodology = idea.get('methodology', 'N/A')
    contribution = idea.get('expected_contribution', 'N/A')
    source_llm = idea.get('source_llm', idea.get('source', 'Unknown'))

    # If motivation/methodology are missing, try to get justification from originality
    if motivation == 'N/A':
        orig = idea.get('originality', {})
        if isinstance(orig, dict):
            motivation = orig.get('justification', 'N/A')

    return f"""### {rank}. {title} (Score: {score:.1f}/10)
- Source LLM: {source_llm}
- Key Insight: {motivation[:300]}{'...' if len(str(motivation)) > 300 else ''}
"""


def generate_summary(session_dir: Path) -> str:
    """Generate the complete summary.md content."""

    # Load all input files
    papers_data = load_json_safe(session_dir / 'papers.json')
    analysis_data = load_json_safe(session_dir / 'analysis.json')
    ideas_data = load_json_safe(session_dir / 'evaluated_ideas.json')
    proposal_text = load_text_safe(session_dir / 'proposal.md')

    # Extract metadata
    topic = extract_topic_from_papers(papers_data)
    timestamp = session_dir.name.split('_')[0] + '_' + session_dir.name.split('_')[1]

    try:
        dt = datetime.strptime(timestamp, '%Y%m%d_%H%M%S')
        formatted_time = dt.strftime('%Y-%m-%d %H:%M:%S')
    except Exception:
        formatted_time = timestamp

    # Count papers
    total_papers = 0
    if papers_data:
        if isinstance(papers_data, dict):
            papers_list = papers_data.get('papers', [])
            total_papers = len(papers_list)
        elif isinstance(papers_data, list):
            total_papers = len(papers_data)

    # Count and sort ideas
    ideas_list = []
    if ideas_data:
        if isinstance(ideas_data, dict):
            ideas_list = ideas_data.get('ideas', [])
        elif isinstance(ideas_data, list):
            ideas_list = ideas_data

    # Sort by score (descending) - handle nested score dicts
    ideas_list_sorted = sorted(
        ideas_list,
        key=lambda x: _extract_score(x.get('overall_score', x.get('score', 0))),
        reverse=True
    )

    total_ideas = len(ideas_list_sorted)

    # Start building summary
    lines = []
    lines.append("# PaperAlchemy Research Ideas Report\n")

    # Execution info
    lines.append("## Execution Summary\n")
    lines.append(f"- **Topic**: {topic}")
    lines.append(f"- **Execution Time**: {formatted_time}")
    lines.append(f"- **Papers Collected**: {total_papers}")
    lines.append(f"- **Ideas Generated**: {total_ideas}\n")

    # Top 3 ideas
    lines.append("## Top 3 Research Ideas\n")

    if ideas_list_sorted:
        for i, idea in enumerate(ideas_list_sorted[:3], 1):
            lines.append(format_top_idea(i, idea))
    else:
        lines.append("*No data available*\n")

    # Research trends summary
    lines.append("## Research Trends\n")

    if analysis_data and isinstance(analysis_data, dict):
        trends = analysis_data.get('trends', [])
        if trends and isinstance(trends, list):
            for trend in trends:
                if isinstance(trend, dict):
                    name = trend.get('name', 'Unknown')
                    direction = trend.get('direction', '')
                    desc = trend.get('description', '')
                    lines.append(f"- **{name}** ({direction}): {desc}")
                else:
                    lines.append(f"- {trend}")
            lines.append("")
        else:
            lines.append("*No data available*\n")
    else:
        lines.append("*No data available*\n")

    # Research gaps summary
    lines.append("## Research Gaps\n")

    if analysis_data and isinstance(analysis_data, dict):
        gaps = analysis_data.get('gaps', [])
        if gaps and isinstance(gaps, list):
            for gap in gaps:
                if isinstance(gap, dict):
                    name = gap.get('name', 'Unknown')
                    confidence = gap.get('confidence', 0)
                    desc = gap.get('description', '')
                    lines.append(f"- **{name}** (confidence: {confidence}): {desc}")
                else:
                    lines.append(f"- {gap}")
            lines.append("")
        else:
            lines.append("*No data available*\n")
    else:
        lines.append("*No data available*\n")

    # Full ideas table
    lines.append("## All Ideas Ranked\n")

    if ideas_list_sorted:
        lines.append("| # | Title | Overall | Originality | Feasibility | Impact | Timeliness | Source |")
        lines.append("|---|-------|---------|-------------|-------------|--------|------------|--------|")

        for i, idea in enumerate(ideas_list_sorted, 1):
            lines.append(format_idea_row(i, idea))
        lines.append("")
    else:
        lines.append("*No data available*\n")

    # Detailed proposal
    lines.append("## Research Proposal\n")

    if proposal_text:
        lines.append(proposal_text)
    else:
        lines.append("*proposal.md was not generated.*\n")
        lines.append(f"Path: {session_dir / 'proposal.md'}\n")

    return '\n'.join(lines)


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Generate summary report from PaperAlchemy session results'
    )
    parser.add_argument(
        '--session-dir',
        type=str,
        required=True,
        help='Path to session directory (e.g., output/20260209_120000_attention/)'
    )

    args = parser.parse_args()

    # Validate session directory
    session_dir = Path(args.session_dir)
    if not session_dir.exists():
        print(f"Error: Session directory not found: {session_dir}", file=sys.stderr)
        sys.exit(1)

    if not session_dir.is_dir():
        print(f"Error: Not a directory: {session_dir}", file=sys.stderr)
        sys.exit(1)

    # Generate summary
    print(f"Generating summary for session: {session_dir}")
    summary_content = generate_summary(session_dir)

    # Write summary.md
    output_path = session_dir / 'summary.md'
    output_path.write_text(summary_content, encoding='utf-8')

    print(f"Summary generated: {output_path}")
    print(f"  Total length: {len(summary_content)} characters")

    return 0


if __name__ == '__main__':
    sys.exit(main())
