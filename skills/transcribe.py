"""
skills/transcribe.py
Skill: 文字起こし + ハルシネーション3層防御
責務: faster-whisper による音声→テキスト変換
依存: faster-whisper, config
"""
import re
import logging
from typing import Any
from faster_whisper import WhisperModel
import config

logger = logging.getLogger(__name__)

# モデルのシングルトンキャッシュ（再ロードを防ぐ）
_model_cache: dict[str, WhisperModel] = {}


def _get_model(model_size: str = config.WHISPER_MODEL) -> WhisperModel:
    """WhisperModelをキャッシュして返す（2回目以降は再ロードしない）。"""
    key = f"{model_size}_{config.DEVICE}_{config.COMPUTE_TYPE}"
    if key not in _model_cache:
        logger.info(f"[文字起こし] モデル読み込み中: {model_size} ({config.DEVICE})")
        _model_cache[key] = WhisperModel(
            model_size,
            device=config.DEVICE,
            compute_type=config.COMPUTE_TYPE,
        )
        logger.info("[文字起こし] モデル読み込み完了")
    return _model_cache[key]


def _is_hallucination(text: str) -> bool:
    """
    ハルシネーションと判定されるテキストかチェックする（層2）。

    Args:
        text: チェック対象のテキスト

    Returns:
        True ならハルシネーションと判定
    """
    if len(text.strip()) < config.MIN_TEXT_LENGTH:
        return True
    for pat in config.HALLUCINATION_PATTERNS:
        if re.search(pat, text):
            logger.debug(f"[HAL検出] パターン一致: '{text[:30]}'")
            return True
    return False


def _remove_repetition(text: str) -> str:
    """
    繰り返しループを除去する（層3）。
    例: 「そうですそうですそうです」→「そうです」
    """
    return re.sub(r"(.{2,20})\1+", r"\1", text)


def transcribe_audio(
    wav_path: str,
    model_size: str = config.WHISPER_MODEL,
) -> list[dict[str, Any]]:
    """
    音声ファイルを文字起こしし、ハルシネーションを除去したセグメントリストを返す。

    Args:
        wav_path: 入力WAVファイルパス（16kHz モノラル推奨）
        model_size: 使用するWhisperモデルサイズ

    Returns:
        セグメントリスト: [{"start": float, "end": float, "text": str, "speaker": str}, ...]

    Raises:
        FileNotFoundError: ファイルが存在しない場合
    """
    model = _get_model(model_size)

    logger.info(f"[文字起こし] 開始: {wav_path}")
    logger.info(f"[文字起こし] 設定: VAD={config.VAD_ENABLED}, beam={config.BEAM_SIZE}")

    # ── 層1: Whisperパラメータでハルシネーションを予防 ──
    segments_gen, info = model.transcribe(
        wav_path,
        language=config.LANGUAGE,
        beam_size=config.BEAM_SIZE,
        initial_prompt=config.INITIAL_PROMPT,
        word_timestamps=config.WORD_TIMESTAMPS,
        # VAD: 無音区間のハルシネーション根本防止
        vad_filter=config.VAD_ENABLED,
        vad_parameters=dict(
            min_silence_duration_ms=config.VAD_MIN_SILENCE_MS,
            speech_pad_ms=config.VAD_SPEECH_PAD_MS,
            threshold=config.VAD_THRESHOLD,
        ),
        # 無音・低確信度・繰り返しセグメントの閾値
        no_speech_threshold=config.NO_SPEECH_THRESHOLD,
        log_prob_threshold=config.LOG_PROB_THRESHOLD,
        compression_ratio_threshold=config.COMPRESSION_RATIO_THRESHOLD,
        # 前セグメントの文脈引き継ぎを無効（ハルシネーション連鎖防止）
        condition_on_previous_text=config.CONDITION_ON_PREVIOUS_TEXT,
    )

    segments: list[dict] = []
    hal_count = 0

    for seg in segments_gen:
        text = seg.text.strip()

        # ── 層2: セグメント単位のハルシネーション検出 ──
        if _is_hallucination(text):
            hal_count += 1
            logger.debug(f"[HAL除去] '{text[:40]}'")
            continue

        # ── 層3: 繰り返しループの後処理除去 ──
        text = _remove_repetition(text)

        segments.append({
            "start":   round(seg.start, 2),
            "end":     round(seg.end, 2),
            "text":    text,
            "speaker": "未割当",
        })

    logger.info(
        f"[文字起こし] 完了: {len(segments)}セグメント "
        f"(ハルシネーション{hal_count}件除去)"
    )
    return segments
