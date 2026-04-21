"""
hooks/pre_transcribe.py
Hook: 文字起こし前バリデーション
責務: 入力ファイルの存在・形式チェック、環境変数確認
副作用のみ（データ変換は行わない）
"""
import os
import logging
from pathlib import Path
import config

logger = logging.getLogger(__name__)

SUPPORTED_EXTENSIONS = {".mp4", ".mp3", ".wav", ".m4a", ".ogg", ".flac", ".webm"}


def validate_input(input_path: str) -> None:
    """
    入力ファイルの存在・拡張子・サイズをチェックする。

    Args:
        input_path: 検証する入力ファイルパス

    Raises:
        FileNotFoundError: ファイルが存在しない
        ValueError: 非対応の拡張子またはファイルサイズが0
    """
    p = Path(input_path)

    if not p.exists():
        raise FileNotFoundError(f"入力ファイルが見つかりません: {input_path}")

    if p.suffix.lower() not in SUPPORTED_EXTENSIONS:
        raise ValueError(
            f"非対応のファイル形式: {p.suffix}\n"
            f"対応形式: {', '.join(SUPPORTED_EXTENSIONS)}"
        )

    size_mb = p.stat().st_size / (1024 * 1024)
    if size_mb == 0:
        raise ValueError(f"ファイルサイズが0です: {input_path}")

    logger.info(f"[バリデーション] ✓ 入力ファイル: {p.name} ({size_mb:.1f}MB)")


def validate_env() -> None:
    """
    必須環境変数が設定されているかチェックする。

    Raises:
        EnvironmentError: HF_TOKENが未設定
    """
    if not config.HF_TOKEN:
        raise EnvironmentError(
            "HUGGINGFACE_TOKEN が設定されていません。\n"
            "1. huggingface.co でアカウント作成・トークン取得\n"
            "2. .env ファイルに HUGGINGFACE_TOKEN=hf_xxx を記載\n"
            "3. pyannote/speaker-diarization-3.1 の利用規約に同意"
        )
    logger.info("[バリデーション] ✓ HuggingFaceトークン確認済み")


def check_ffmpeg() -> None:
    """
    ffmpegがインストールされているか確認する。

    Raises:
        EnvironmentError: ffmpegが見つからない場合
    """
    import shutil
    if not shutil.which("ffmpeg"):
        raise EnvironmentError(
            "ffmpeg が見つかりません。\n"
            "  Mac:   brew install ffmpeg\n"
            "  Linux: sudo apt install ffmpeg\n"
            "  Win:   https://ffmpeg.org/download.html"
        )
    logger.info("[バリデーション] ✓ ffmpeg 確認済み")


def run_pre_hooks(input_path: str) -> None:
    """全Preフックを実行する。"""
    check_ffmpeg()
    validate_env()
    validate_input(input_path)
    logger.info("[Hook] Pre-transcribeフック完了")
