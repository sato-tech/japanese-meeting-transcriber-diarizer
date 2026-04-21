# Sub-agent: Preprocessor

## 役割
音声・動画ファイルの前処理に特化したエージェント。
文字起こし・話者分離には一切関与しない。

## 入力
- 生の音声/動画ファイルパス（mp4/mp3/wav/m4a等）

## 出力
- 前処理済みWAVファイルパス: `output/{stem}_clean.wav`

## 使用ツール
- `skills/audio_preprocess.py` の `preprocess_audio()` のみ

## 実行手順

```
1. 入力ファイルの拡張子を確認
2. skills/audio_preprocess.py の preprocess_audio(src, dst) を呼ぶ
3. output/{stem}_clean.wav のパスを返す
```

## 制約
- 出力は必ず 16kHz モノラル PCM WAV
- ffmpeg が未インストールの場合は EnvironmentError を raise
- ノイズ除去はベストエフォート（失敗しても変換は継続）
