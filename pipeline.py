"""
pipeline.py — メインパイプライン
全Skillを統合してオーケストレーションする。
"""
import time
import logging
from pathlib import Path
from typing import Any

import config
from skills.audio_preprocess import preprocess_audio
from skills.transcribe      import transcribe_audio
from skills.diarize         import diarize_segments
from skills.correct_terms   import apply_term_corrections
from skills.postprocess     import merge_short_segments, merge_consecutive_speakers, save_outputs
from hooks.pre_transcribe   import run_pre_hooks
from hooks.post_pipeline    import run_post_hooks

logging.basicConfig(
    level=getattr(logging, config.LOG_LEVEL),
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)


def run_pipeline(
    input_path: str,
    output_dir: str = config.OUTPUT_DIR,
    num_speakers: int | None = None,
) -> dict[str, Any]:
    """
    録音/録画ファイルを受け取り、話者付き文字起こしを生成して保存する。

    Args:
        input_path:   入力ファイルパス（mp4/mp3/wav/m4a等）
        output_dir:   出力ディレクトリ（デフォルト: config.OUTPUT_DIR）
        num_speakers: 話者数を上書きする場合に指定（None=config値を使用）

    Returns:
        {
          "segments": list[dict],   # 全セグメント
          "paths":    dict[str,str] # 出力ファイルパス
        }
    """
    start = time.time()
    stem  = Path(input_path).stem

    # 話者数の上書き
    if num_speakers is not None:
        config.NUM_SPEAKERS = num_speakers

    logger.info("=" * 50)
    logger.info(f"🎙️  パイプライン開始: {input_path}")
    logger.info(f"   話者数: {config.NUM_SPEAKERS or '自動推定'}")
    logger.info(f"   モデル: {config.WHISPER_MODEL} / {config.DEVICE}")
    logger.info("=" * 50)

    # ── [Hook] Pre ──────────────────────────────
    run_pre_hooks(input_path)

    # ── [1] 音声前処理 ───────────────────────────
    logger.info("[1/6] 音声前処理...")
    wav_path = f"{output_dir}/{stem}_clean.wav"
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    preprocess_audio(input_path, wav_path)

    # ── [2] 文字起こし ───────────────────────────
    logger.info("[2/6] 文字起こし（ハルシネーション3層防御）...")
    segments = transcribe_audio(wav_path)

    if not segments:
        logger.warning("セグメントが0件です。VAD閾値を下げて再試行します...")
        config.VAD_THRESHOLD = 0.3
        segments = transcribe_audio(wav_path)

    # ── [3] 話者分離 ─────────────────────────────
    logger.info("[3/6] 話者分離（WhisperX + pyannote）...")
    try:
        segments = diarize_segments(wav_path, segments)
    except Exception as e:
        logger.warning(f"話者分離スキップ（エラー: {e}）")

    # ── [4] 専門用語補正 ─────────────────────────
    logger.info("[4/6] 専門用語・辞書補正...")
    segments = apply_term_corrections(segments)

    # ── [5] 後処理（短セグメントマージ + 同一話者連続マージ）─────────
    logger.info("[5/6] 後処理（短セグメントマージ + 同一話者連続マージ）...")
    segments = merge_short_segments(segments)
    segments = merge_consecutive_speakers(segments)

    # ── [6] ファイル保存 ─────────────────────────
    logger.info("[6/6] ファイル保存...")
    paths = save_outputs(segments, stem, output_dir)

    elapsed = time.time() - start

    # ── [Hook] Post ─────────────────────────────
    run_post_hooks(segments, paths, elapsed)

    return {"segments": segments, "paths": paths}
