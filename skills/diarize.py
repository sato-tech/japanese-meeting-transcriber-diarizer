"""
skills/diarize.py
Skill: 話者分離（WhisperX align + pyannote diarization）
責務: セグメントに話者ラベルを付与する
依存: whisperx, pyannote.audio, config
"""
import logging
from typing import Any
import numpy as np
import pandas as pd
import soundfile as sf
import torch
import whisperx
from pyannote.audio import Pipeline
import config

logger = logging.getLogger(__name__)

# パイプラインのシングルトンキャッシュ
_diarize_pipeline: Pipeline | None = None


def _get_diarize_pipeline() -> Pipeline:
    """pyannote Pipelineをキャッシュして返す。"""
    global _diarize_pipeline
    if _diarize_pipeline is None:
        if not config.HF_TOKEN:
            raise ValueError(
                "HUGGINGFACE_TOKEN が設定されていません。"
                ".env ファイルに HUGGINGFACE_TOKEN=hf_xxx を追加してください。"
            )
        logger.info(f"[話者分離] モデル読み込み中: {config.DIARIZE_MODEL}")
        _diarize_pipeline = Pipeline.from_pretrained(
            config.DIARIZE_MODEL,
            token=config.HF_TOKEN,
        )
        # 精度チューニング（pyannote 4.x community では未対応のため best-effort）
        try:
            _diarize_pipeline.instantiate({
                "segmentation": {
                    "threshold": config.SEGMENTATION_THRESHOLD,
                },
                "clustering": {
                    "threshold":        config.CLUSTERING_THRESHOLD,
                    "min_cluster_size": config.MIN_CLUSTER_SIZE,
                },
            })
            logger.info("[話者分離] ハイパーパラメータ適用")
        except (ValueError, KeyError) as e:
            logger.info(f"[話者分離] モデル既定値を使用（{e}）")
        logger.info("[話者分離] モデル読み込み完了")
    return _diarize_pipeline


def diarize_segments(
    wav_path: str,
    segments: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """
    WhisperXでアライメント後、pyannoteで話者分離を行い話者名を付与する。

    Args:
        wav_path: 入力WAVファイルパス（前処理済み16kHz）
        segments: transcribe_audio() の出力セグメントリスト

    Returns:
        話者名が付与されたセグメントリスト

    Raises:
        ValueError: HF_TOKENが未設定の場合
        RuntimeError: アライメント・分離に失敗した場合
    """
    if not segments:
        logger.warning("[話者分離] セグメントが空です")
        return segments

    # ── WhisperX: 単語レベルアライメント ──
    logger.info("[話者分離] WhisperXアライメント開始...")
    try:
        align_model, metadata = whisperx.load_align_model(
            language_code=config.LANGUAGE,
            device=config.DEVICE,
        )
        aligned = whisperx.align(
            [{"start": s["start"], "end": s["end"], "text": s["text"]}
             for s in segments],
            align_model,
            metadata,
            wav_path,
            config.DEVICE,
        )
        logger.info("[話者分離] アライメント完了")
    except Exception as e:
        logger.warning(f"[話者分離] アライメントスキップ（エラー: {e}）")
        aligned = {"segments": [
            {"start": s["start"], "end": s["end"], "text": s["text"]}
            for s in segments
        ]}

    # ── pyannote: 話者ダイアリゼーション ──
    logger.info("[話者分離] pyannoteダイアリゼーション開始...")
    pipeline = _get_diarize_pipeline()

    diarize_kwargs: dict = {}
    if config.NUM_SPEAKERS is not None:
        diarize_kwargs["num_speakers"] = config.NUM_SPEAKERS
        logger.info(f"[話者分離] 話者数固定: {config.NUM_SPEAKERS}名")
    else:
        diarize_kwargs["min_speakers"] = config.MIN_SPEAKERS
        diarize_kwargs["max_speakers"] = config.MAX_SPEAKERS
        logger.info(f"[話者分離] 話者数推定: {config.MIN_SPEAKERS}〜{config.MAX_SPEAKERS}名")

    # torchcodec を回避するため soundfile で事前ロードして tensor 渡し
    audio_np, sr = sf.read(wav_path, dtype="float32", always_2d=False)
    if audio_np.ndim > 1:
        audio_np = audio_np.mean(axis=1)
    waveform = torch.from_numpy(np.ascontiguousarray(audio_np)).unsqueeze(0)

    try:
        diarize_result = pipeline(
            {"waveform": waveform, "sample_rate": sr},
            **diarize_kwargs,
        )
    except Exception as e:
        raise RuntimeError(f"話者分離失敗: {e}") from e

    # pyannote 4.x DiarizeOutput → DataFrame 変換
    annotation = getattr(diarize_result, "speaker_diarization", diarize_result)
    if not isinstance(annotation, pd.DataFrame):
        diarize_df = pd.DataFrame([
            {"start": seg.start, "end": seg.end, "speaker": spk, "label": spk}
            for seg, _, spk in annotation.itertracks(yield_label=True)
        ])
    else:
        diarize_df = annotation
    logger.info(f"[話者分離] セグメント {len(diarize_df)}件を割当")

    # ── 話者ラベルをセグメントに割り当て ──
    assigned = whisperx.assign_word_speakers(diarize_df, aligned)

    # アライメント済みセグメントから話者情報を元のsegmentsに反映
    for i, (orig, new_seg) in enumerate(zip(segments, assigned.get("segments", []))):
        raw_speaker = new_seg.get("speaker", "不明")
        orig["speaker"] = config.SPEAKER_NAMES.get(raw_speaker, raw_speaker)

    # ログ: 話者別発話数
    speaker_counts: dict[str, int] = {}
    for s in segments:
        sp = s["speaker"]
        speaker_counts[sp] = speaker_counts.get(sp, 0) + 1
    logger.info(f"[話者分離] 完了: {speaker_counts}")

    return segments
