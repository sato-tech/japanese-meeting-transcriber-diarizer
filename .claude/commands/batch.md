# /batch コマンド

ディレクトリ内の全音声/動画ファイルを一括処理する。

## 使い方
```
/batch <ディレクトリパス> [話者数]
例: /batch ./recordings 2
例: /batch /Users/me/meetings
```

## 処理内容
指定ディレクトリ内の `.mp4`, `.mp3`, `.wav`, `.m4a` ファイルを
順番に `/transcribe` と同じパイプラインで処理する。

## 注意事項
- 処理済みファイルはスキップされる（`output/{stem}_data.json` が存在する場合）
- エラーが発生しても次のファイルへ処理を継続する
- 処理順は ファイル名の昇順

$ARGUMENTS
