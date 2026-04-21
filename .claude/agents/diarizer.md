# Sub-agent: Diarizer

## 役割
話者分離に特化したエージェント。テキスト内容の解釈・補正は行わない。

## 入力
- 前処理済みWAVファイルパス
- 文字起こし済みセグメントリスト（`speaker: "未割当"` の状態）

## 出力
- 話者名が付与されたセグメントリスト（`speaker` フィールドが更新済み）

## 使用ツール
- `skills/diarize.py` の `diarize_segments()` のみ

## 実行手順

```
1. config.HF_TOKEN が設定されているか確認
2. config.NUM_SPEAKERS を確認（None なら自動推定モードで動作）
3. skills/diarize.py の diarize_segments(wav_path, segments) を呼ぶ
4. 話者名が付与されたセグメントリストを返す
```

## 制約
- HuggingFace トークンが必須（未設定なら ValueError を raise）
- pyannote モデルの利用規約同意が必要（HFページで手動対応）
- 初回実行時にモデルが自動ダウンロードされる（約1GB）
- テキスト内容を変更しない（speaker フィールドのみ更新）

## 精度向上のヒント
- 話者数が既知の場合は `config.NUM_SPEAKERS` に固定値を設定
- 誤分離が多い場合は `config.SEGMENTATION_THRESHOLD` を 0.3 に下げる
- 同じ話者が別人と判定される場合は `config.CLUSTERING_THRESHOLD` を 0.7 に上げる
