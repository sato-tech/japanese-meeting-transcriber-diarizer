"""
skills/correct_terms.py
Skill: 専門用語・固有名詞の辞書補正
責務: TERM_DICT に基づく正規表現置換
依存: config
"""
import re
import logging
from typing import Any
import config

logger = logging.getLogger(__name__)


def apply_term_corrections(
    segments: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """
    TERM_DICT の正規表現パターンを全セグメントに適用して専門用語を補正する。

    Args:
        segments: セグメントリスト

    Returns:
        補正済みセグメントリスト
    """
    corrected_count = 0

    for seg in segments:
        original = seg["text"]
        text = original

        for pattern, replacement in config.TERM_DICT.items():
            text = re.sub(pattern, replacement, text)

        if text != original:
            corrected_count += 1
            logger.debug(f"[用語補正] '{original[:30]}' → '{text[:30]}'")

        seg["text"] = text

    logger.info(f"[用語補正] 完了: {corrected_count}件修正")
    return segments
