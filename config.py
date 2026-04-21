"""
config.py — パイプライン全設定の一元管理
ここ以外にハードコードされた設定値を置かないこと。
"""
import os
from dotenv import load_dotenv

load_dotenv()

# ═══════════════════════════════════════
# 実行環境
# ═══════════════════════════════════════
DEVICE       = "cpu"         # "cpu" or "cuda"
COMPUTE_TYPE = "int8"        # CPU: "int8" / GPU: "float16"
BATCH_SIZE   = 8

# ═══════════════════════════════════════
# モデル設定
# ═══════════════════════════════════════
WHISPER_MODEL   = "large-v3"            # faster-whisper モデルサイズ
WHISPER_ALIGN   = "large-v2"            # WhisperX アライメント用モデル
DIARIZE_MODEL   = "pyannote/speaker-diarization-3.1"
HF_TOKEN        = os.getenv("HUGGINGFACE_TOKEN", "")

# ═══════════════════════════════════════
# 話者設定
# ═══════════════════════════════════════
NUM_SPEAKERS = 3             # 固定人数（None にすると自動推定）
MIN_SPEAKERS = 2             # NUM_SPEAKERS=None の場合に使用
MAX_SPEAKERS = 4

SPEAKER_NAMES: dict[str, str] = {
    "SPEAKER_00": "徳山",
    "SPEAKER_01": "佐藤",
    "SPEAKER_02": "濱田",
    "SPEAKER_03": "担当者D",
}

# ═══════════════════════════════════════
# ハルシネーション防御パラメータ
# ═══════════════════════════════════════
VAD_ENABLED                  = True
VAD_MIN_SILENCE_MS           = 300      # 無音スキップ閾値（ミリ秒）
VAD_SPEECH_PAD_MS            = 200      # 音声前後バッファ（ミリ秒）
VAD_THRESHOLD                = 0.5      # 音声検出感度（0〜1）
NO_SPEECH_THRESHOLD          = 0.6      # 無音セグメント除去閾値
LOG_PROB_THRESHOLD           = -1.0     # 低確信度除去閾値
COMPRESSION_RATIO_THRESHOLD  = 2.4      # 繰り返し除去閾値
CONDITION_ON_PREVIOUS_TEXT   = False    # 前セグメント文脈引き継ぎ（Falseで安全）

# ═══════════════════════════════════════
# 話者分離 pyannote パラメータ
# ═══════════════════════════════════════
SEGMENTATION_THRESHOLD  = 0.4           # 話者変化点検出感度（低い=敏感）
CLUSTERING_THRESHOLD    = 0.65          # 話者統合閾値
MIN_CLUSTER_SIZE        = 15            # 最小クラスタサイズ

# ═══════════════════════════════════════
# Whisper 推論パラメータ
# ═══════════════════════════════════════
LANGUAGE     = "ja"
BEAM_SIZE    = 5
WORD_TIMESTAMPS = True

INITIAL_PROMPT = """
日本語の会議・商談の録音です。
頻出用語: SaaS、MRR、ARR、KPI、OKR、PoC、ROI、
チャーンレート、オンボーディング、スケールアウト、
マルチテナント、クラウド、API連携、ダッシュボード
"""

# ═══════════════════════════════════════
# 専門用語辞書（誤変換パターン → 正しい表記）
# ═══════════════════════════════════════
TERM_DICT: dict[str, str] = {
    # 英語略語の読み誤り
    r"サース|サーズ|サアス":             "SaaS",
    r"ピーオーシー|ポック":              "PoC",
    r"エムアールアール":                 "MRR",
    r"エーアールアール":                 "ARR",
    r"ケーピーアイ":                     "KPI",
    r"オーケーアール":                   "OKR",
    r"アールオーアイ":                   "ROI",
    r"エーピーアイ":                     "API",
    # ビジネス用語の揺れ
    r"チャーン率|チャン率|チャーン$":    "チャーンレート",
    r"オンボ$|オンボー$":               "オンボーディング",
    r"スケール$":                        "スケールアウト",
    # 敬称・社名の揺れ（案件ごとに追加）
    # ── プロジェクト固有の用語（2026-04-18 IT事業部+金融事業MTG から抽出）──
    r"ノートブックエレム":               "NotebookLM",
    r"ノーション":                       "Notion",
    r"マークダウン":                     "Markdown",
    r"グループライン":                   "LINEグループ",
    r"コンプラ(?!イ)":                   "コンプライアンス",
    r"パワポ|パワーポイント":            "PowerPoint",
    # ── 社内固有表記 ──
    r"浜田":                             "濱田",
    r"ウォルフ(?!ェ)":                   "WOLFE",
    r"EFC":                              "ESC",
}

# ハルシネーション除去パターン
HALLUCINATION_PATTERNS: list[str] = [
    r"ご視聴ありがとうございました",
    r"字幕は.*?が担当",
    r"お問い合わせは",
    r"チャンネル登録",
    r"(.{3,})\1{3,}",               # 3文字以上が3回以上繰り返す
]

# ═══════════════════════════════════════
# 後処理パラメータ
# ═══════════════════════════════════════
MIN_SEGMENT_DURATION = 1.0          # これ以下のセグメントをマージ（秒）
MIN_TEXT_LENGTH      = 2            # これ以下の文字数のセグメントを除去

# ═══════════════════════════════════════
# 出力設定
# ═══════════════════════════════════════
OUTPUT_DIR       = "output"
OUTPUT_TXT       = True
OUTPUT_JSON      = True
OUTPUT_SRT       = True
LOG_LEVEL        = "INFO"           # DEBUG / INFO / WARNING / ERROR
