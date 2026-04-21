# 高精度・無料 話者分離付き文字起こしパイプライン

## プロジェクト概要

録音・録画ファイルを入力し、話者分離付きの文字起こしテキストとJSONを出力するパイプライン。
すべて無料ツールで構成し、ローカル完結で動作する。

## 技術スタック

- **文字起こし**: faster-whisper large-v3（CPU: int8量子化）
- **アライメント**: WhisperX（単語レベルタイムスタンプ）
- **話者分離**: pyannote/speaker-diarization-3.1
- **前処理**: noisereduce + librosa（ノイズ除去・16kHz変換）
- **用語補正**: 正規表現TERM_DICT（config.pyで管理）
- **後処理**: merge_short_segments（1秒未満セグメントのマージ）

## コーディング規約

- Python 3.10以上
- 型ヒント必須（`def func(x: str) -> dict:`）
- 各関数にdocstring必須
- エラーはすべて `try/except` で捕捉し、ログに記録
- 出力ファイルはすべて `output/` ディレクトリへ
- 設定値は `config.py` に集約し、ハードコーディング禁止
- 環境変数は `python-dotenv` で `.env` から読み込む

## ファイル命名規則

- 入力: `{stem}.mp4` / `.mp3` / `.wav` / `.m4a`
- 前処理後: `output/{stem}_clean.wav`
- 文字起こし: `output/{stem}_transcript.txt`
- JSON: `output/{stem}_data.json`
- SRT: `output/{stem}.srt`

## 重要な実装ルール

1. **VADは必ず有効化**: `vad_filter=True` は省略不可
2. **話者数は設定から取得**: `config.NUM_SPEAKERS` を使う（ハードコード禁止）
3. **TERM_DICTはconfig.pyで定義**: スクリプト内に辞書を書かない
4. **セグメントのデータ構造統一**:
   ```python
   {
     "start": float,      # 開始時刻（秒）
     "end": float,        # 終了時刻（秒）
     "text": str,         # 発話テキスト
     "speaker": str,      # 話者名（SPEAKER_NAMESでマッピング済み）
   }
   ```
5. **Skills は単一責任**: 各skillは1つの処理のみ担当する
6. **Hookは副作用のみ**: Hookはログ・通知・バリデーションのみ、データ変換はSkillで行う

## Sub-agentsへの指示

このプロジェクトでは以下のSub-agentが存在する:
- `preprocessor`: 音声前処理のみ担当。Whisperやpyannoteへの依存を持たない
- `transcriber`: 文字起こしのみ担当。話者情報は持たない
- `diarizer`: 話者分離のみ担当。テキスト内容に関与しない
- `corrector`: テキスト補正のみ担当。音声ファイルに直接アクセスしない

各Sub-agentは独立して動作可能であること。

## よくあるエラーと対処

| エラー | 原因 | 対処 |
|---|---|---|
| `ffmpeg not found` | ffmpeg未インストール | `install.sh` を実行 |
| `HUGGINGFACE_TOKEN not set` | .envファイル未設定 | `.env.example` をコピーして設定 |
| `CUDA out of memory` | GPU不足 | `config.DEVICE = "cpu"` に変更 |
| `No module named 'nemo'` | NeMo未インストール | `pip install nemo_toolkit[asr]` |
| セグメントが空 | VAD閾値が厳しすぎ | `vad_parameters.threshold` を0.3に下げる |
