"""
skills/postprocess.py
Skill: セグメント後処理 + 出力ファイル生成
責務: 短セグメントマージ・TXT/JSON/SRT出力
依存: config
"""
import json
import logging
from pathlib import Path
from typing import Any
import config

logger = logging.getLogger(__name__)


def merge_short_segments(
    segments: list[dict[str, Any]],
    min_duration: float = config.MIN_SEGMENT_DURATION,
) -> list[dict[str, Any]]:
    """
    min_duration秒未満のセグメントを直前のセグメントにマージする。
    相槌・フィラーの話者誤分離を後処理で解消する。

    Args:
        segments: セグメントリスト
        min_duration: この秒数未満のセグメントをマージ対象とする

    Returns:
        マージ済みセグメントリスト
    """
    if not segments:
        return segments

    merged: list[dict] = []
    merge_count = 0

    for seg in segments:
        duration = seg["end"] - seg["start"]
        if duration < min_duration and merged:
            # 直前のセグメントに吸収
            merged[-1]["end"]   = seg["end"]
            merged[-1]["text"] += " " + seg["text"]
            merge_count += 1
        else:
            merged.append(dict(seg))

    logger.info(f"[後処理] マージ完了: {merge_count}件統合 → {len(merged)}セグメント")
    return merged


def merge_consecutive_speakers(
    segments: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """
    同じ話者が連続するセグメントを1つにまとめる。
    話者が切り替わった時点で区切る。

    Args:
        segments: セグメントリスト

    Returns:
        同一話者連続をマージ済みのセグメントリスト
    """
    if not segments:
        return segments

    merged: list[dict] = []
    merge_count = 0

    for seg in segments:
        if merged and merged[-1]["speaker"] == seg["speaker"]:
            merged[-1]["end"]   = seg["end"]
            merged[-1]["text"] += " " + seg["text"]
            merge_count += 1
        else:
            merged.append(dict(seg))

    logger.info(f"[後処理] 同一話者連続マージ: {merge_count}件統合 → {len(merged)}セグメント")
    return merged


def save_outputs(
    segments: list[dict[str, Any]],
    stem: str,
    output_dir: str = config.OUTPUT_DIR,
) -> dict[str, str]:
    """
    セグメントリストをTXT・JSON・SRT形式でファイル保存する。

    Args:
        segments: セグメントリスト
        stem: 出力ファイル名のベース（拡張子なし）
        output_dir: 出力ディレクトリ

    Returns:
        {"txt": path, "json": path, "srt": path} 形式の出力パス辞書
    """
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    paths: dict[str, str] = {}

    # ── TXT形式 ──
    if config.OUTPUT_TXT:
        txt_path = f"{output_dir}/{stem}_transcript.txt"
        lines = []
        for s in segments:
            lines.append(f"[{s['start']:.1f}s] {s['speaker']}:")
            lines.append(s["text"])
            lines.append("")
        Path(txt_path).write_text("\n".join(lines), encoding="utf-8")
        paths["txt"] = txt_path
        logger.info(f"[出力] TXT: {txt_path}")

    # ── JSON形式 ──
    if config.OUTPUT_JSON:
        json_path = f"{output_dir}/{stem}_data.json"
        Path(json_path).write_text(
            json.dumps(segments, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        paths["json"] = json_path
        logger.info(f"[出力] JSON: {json_path}")

    # ── SRT形式 ──
    if config.OUTPUT_SRT:
        srt_path = f"{output_dir}/{stem}.srt"
        srt_lines = []
        for i, s in enumerate(segments, 1):
            def fmt(sec: float) -> str:
                h = int(sec // 3600)
                m = int((sec % 3600) // 60)
                s2 = sec % 60
                return f"{h:02}:{m:02}:{s2:06.3f}".replace(".", ",")
            srt_lines += [
                str(i),
                f"{fmt(s['start'])} --> {fmt(s['end'])}",
                f"{s['speaker']}: {s['text']}",
                "",
            ]
        Path(srt_path).write_text("\n".join(srt_lines), encoding="utf-8")
        paths["srt"] = srt_path
        logger.info(f"[出力] SRT: {srt_path}")

    return paths
