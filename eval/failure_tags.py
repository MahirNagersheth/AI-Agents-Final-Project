"""Lightweight MAST-style failure tagging (Cemri et al., 2025).

A real analysis reads transcripts; this gives you an automatic first pass so
every failed cell carries a category. Mahir: extend with transcript-based
detectors for the inter-agent misalignment modes.
"""
from __future__ import annotations

from core.types import Result

# MAST's three top-level categories, with a few concrete modes under each.
# (specification | inter-agent misalignment | verification)


def tag_failure(result: Result) -> list[str]:
    tags = []
    code = result.code or ""

    if not code.strip():
        tags.append("spec.no_output")
    elif "def " not in code:
        tags.append("spec.disobeyed_format")

    if result.condition in ("coordinated", "manager_worker"):
        # coordination-specific heuristics
        if result.coordination_tokens > result.total_output_tokens * 0.6:
            tags.append("misalign.excessive_chatter")
        if result.coordination_tokens == 0:
            tags.append("misalign.no_information_sharing")

    if not tags:
        tags.append("verification.wrong_answer")
    return tags
