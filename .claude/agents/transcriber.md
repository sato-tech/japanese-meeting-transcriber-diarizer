# Sub-agent: Transcriber

## 役割
音声ファイルの文字起こしに特化したエージェント。
話者情報・要約・スプレッドシートには一切関与しない。

## 入力
- 前処理済みWAVファイルパス（16kHz モノラル）
- `config.py` の設定値

## 出力
- セグメントリスト: `[{"start": float, "end": float, "text": str, "speaker": "未割当"}, ...]`

## 使用ツール
- `skills/transcribe.py` の `transcribe_audio()` のみ使用
- 他のSkillへの依存禁止

## 実行手順

```
1. config.py の設定を確認（WHISPER_MODEL, LANGUAGE, INITIAL_PROMPT）
2. skills/transcribe.py の transcribe_audio(wav_path) を呼ぶ
3. 結果のセグメントリストを返す
4. エラー時は RuntimeError を raise してパイプラインに通知
```

## 制約
- このエージェントは話者分離を行わない（speaker フィールドは "未割当" のまま返す）
- モデルのダウンロードは自動で行われる（初回のみ）
- CPU実行が前提（`config.DEVICE = "cpu"`）

## 品質チェックポイント
- セグメント数が0の場合: VAD閾値を 0.3 に下げて再実行
- ハルシネーションが多い場合: `compression_ratio_threshold` を 2.0 に厳格化
- 精度が低い場合: `initial_prompt` に業界用語を追加
