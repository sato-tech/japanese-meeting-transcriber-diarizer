# /transcribe コマンド

指定した音声/動画ファイルを文字起こしして話者分離を行う。

## 使い方
```
/transcribe <ファイルパス> [話者数]
例: /transcribe meeting.mp4 2
例: /transcribe ./recordings/session.m4a
```

## 処理内容
1. `hooks/pre_transcribe.py` でバリデーション
2. `skills/audio_preprocess.py` で音声前処理
3. `skills/transcribe.py` で文字起こし
4. `skills/diarize.py` で話者分離
5. `skills/correct_terms.py` で用語補正
6. `skills/postprocess.py` で後処理・保存
7. `hooks/post_pipeline.py` でサマリー出力

## 出力ファイル
- `output/{stem}_transcript.txt`
- `output/{stem}_data.json`
- `output/{stem}.srt`

$ARGUMENTS
