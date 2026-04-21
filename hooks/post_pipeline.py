"""
hooks/post_pipeline.py
Hook: パイプライン完了後処理
責務: 完了通知・サマリーログ・品質チェック
副作用のみ（データ変換は行わない）
"""
import logging
from typing import Any
from pathlib import Path

logger = logging.getLogger(__name__)


def log_summary(
    segments: list[dict[str, Any]],
    output_paths: dict[str, str],
    elapsed_sec: float,
) -> None:
    """
    処理完了後のサマリーをログ出力する。

    Args:
        segments: 完了済みセグメントリスト
        output_paths: 出力ファイルパス辞書
        elapsed_sec: 処理時間（秒）
    """
    total_duration = max((s["end"] for s in segments), default=0)
    total_chars = sum(len(s["text"]) for s in segments)

    # 話者別発話時間
    speaker_durations: dict[str, float] = {}
    for s in segments:
        sp = s["speaker"]
        speaker_durations[sp] = speaker_durations.get(sp, 0) + (s["end"] - s["start"])

    logger.info("=" * 50)
    logger.info("✅ パイプライン完了")
    logger.info(f"  音声長:       {total_duration:.1f}秒")
    logger.info(f"  処理時間:     {elapsed_sec:.1f}秒 (RTF: {elapsed_sec/max(total_duration,1):.2f}x)")
    logger.info(f"  セグメント数: {len(segments)}")
    logger.info(f"  総文字数:     {total_chars}文字")
    logger.info("  話者別発話時間:")
    for sp, dur in sorted(speaker_durations.items(), key=lambda x: -x[1]):
        ratio = dur / max(total_duration, 1) * 100
        logger.info(f"    {sp}: {dur:.1f}秒 ({ratio:.0f}%)")
    logger.info("  出力ファイル:")
    for fmt, path in output_paths.items():
        size = Path(path).stat().st_size if Path(path).exists() else 0
        logger.info(f"    [{fmt.upper()}] {path} ({size/1024:.1f}KB)")
    logger.info("=" * 50)


def quality_check(segments: list[dict[str, Any]]) -> list[str]:
    """
    出力品質の簡易チェックを行い、警告リストを返す。

    Args:
        segments: 完了済みセグメントリスト

    Returns:
        警告メッセージのリスト（空なら問題なし）
    """
    warnings: list[str] = []

    unknown_count = sum(1 for s in segments if s["speaker"] in ("不明", "未割当"))
    if unknown_count > len(segments) * 0.1:
        warnings.append(
            f"警告: 話者不明のセグメントが{unknown_count}件あります。"
            " config.SPEAKER_NAMESの設定を確認してください。"
        )

    if not segments:
        warnings.append("警告: セグメントが0件です。VAD閾値が厳しすぎる可能性があります。")

    short_segs = [s for s in segments if (s["end"] - s["start"]) < 0.3]
    if len(short_segs) > 5:
        warnings.append(
            f"警告: 0.3秒未満のセグメントが{len(short_segs)}件あります。"
            " MIN_SEGMENT_DURATIONの調整を検討してください。"
        )

    for w in warnings:
        logger.warning(f"[品質チェック] {w}")

    return warnings


def run_post_hooks(
    segments: list[dict[str, Any]],
    output_paths: dict[str, str],
    elapsed_sec: float,
) -> None:
    """全Postフックを実行する。"""
    log_summary(segments, output_paths, elapsed_sec)
    warnings = quality_check(segments)
    if warnings:
        logger.warning(f"[Hook] {len(warnings)}件の品質警告があります")
    logger.info("[Hook] Post-pipelineフック完了")
