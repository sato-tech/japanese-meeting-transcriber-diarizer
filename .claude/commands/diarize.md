# /diarize コマンド

既存の文字起こし JSON に対して話者分離のみを再実行する。
文字起こしをやり直さずに話者情報だけ更新したい場合に使用。

## 使い方
```
/diarize <JSONファイルパス> <WAVファイルパス> [話者数]
例: /diarize output/meeting_data.json output/meeting_clean.wav 2
```

## 処理内容
1. JSON からセグメントを読み込む
2. `skills/diarize.py` で話者分離のみ再実行
3. 更新されたJSONとTXTを上書き保存

## 活用シーン
- `config.SEGMENTATION_THRESHOLD` を変更して再チューニングしたい
- `config.SPEAKER_NAMES` のマッピングを更新したい
- 話者数の設定を変更して再分離したい

$ARGUMENTS
