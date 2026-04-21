"""
skills/audio_preprocess.py
Skill: 音声前処理
責務: ノイズ除去・ラウドネス正規化・16kHz モノラル WAV への変換
依存: noisereduce, librosa, soundfile
"""
import logging
import librosa
import noisereduce as nr
import numpy as np
import soundfile as sf
from pathlib import Path

logger = logging.getLogger(__name__)


def preprocess_audio(
    src_path: str,
    dst_path: str,
    target_sr: int = 16000,
    noise_reduce_strength: float = 0.8,
    noise_sample_sec: float = 1.0,
) -> str:
    """
    音声ファイルをノイズ除去・正規化して16kHz モノラル WAVに変換する。

    Args:
        src_path: 入力ファイルパス（mp4/mp3/wav/m4a等）
        dst_path: 出力WAVファイルパス
        target_sr: 出力サンプリングレート（デフォルト16000Hz）
        noise_reduce_strength: ノイズ除去強度 0〜1（デフォルト0.8）
        noise_sample_sec: ノイズプロファイルを取得する冒頭秒数

    Returns:
        dst_path: 処理済みWAVファイルのパス

    Raises:
        FileNotFoundError: 入力ファイルが存在しない場合
        RuntimeError: 音声処理に失敗した場合
    """
    if not Path(src_path).exists():
        raise FileNotFoundError(f"入力ファイルが見つかりません: {src_path}")

    logger.info(f"[前処理] 開始: {src_path}")

    # モノラル・target_sr で読み込み（ffmpegが変換を担当）
    try:
        audio, sr = librosa.load(src_path, sr=target_sr, mono=True)
    except Exception as e:
        raise RuntimeError(f"音声読み込み失敗: {e}") from e

    logger.info(f"[前処理] 読み込み完了: {len(audio)/sr:.1f}秒 / {sr}Hz")

    # ノイズ除去（冒頭N秒をノイズプロファイルとして使用）
    noise_samples = int(noise_sample_sec * sr)
    noise_profile = audio[:noise_samples]
    try:
        audio = nr.reduce_noise(
            y=audio,
            y_noise=noise_profile,
            prop_decrease=noise_reduce_strength,
            sr=sr,
        )
        logger.info(f"[前処理] ノイズ除去完了 (強度={noise_reduce_strength})")
    except Exception as e:
        logger.warning(f"[前処理] ノイズ除去スキップ（エラー: {e}）")

    # ラウドネス正規化（-1〜+1 の範囲に正規化）
    if np.max(np.abs(audio)) > 0:
        audio = librosa.util.normalize(audio)
        logger.info("[前処理] ラウドネス正規化完了")

    # 出力
    Path(dst_path).parent.mkdir(parents=True, exist_ok=True)
    sf.write(dst_path, audio, sr, subtype="PCM_16")
    logger.info(f"[前処理] 保存完了: {dst_path}")

    return dst_path
