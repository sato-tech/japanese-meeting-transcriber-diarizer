# 🎙️ 高精度・無料 話者分離付き文字起こしパイプライン

## 採用スタック（すべて無料・ローカル実行）

| ステップ | ツール | 役割 |
|---|---|---|
| ① | noisereduce + librosa | 音声前処理・ノイズ除去 |
| ② | faster-whisper large-v3 | 文字起こし + ハルシネーション3層防御 |
| ③ | WhisperX align | 単語レベルタイムスタンプ精度向上 |
| ④ | pyannote/speaker-diarization-3.1 | 話者分離（HFトークン無料） |
| ⑤ | 正規表現TERM_DICT | 専門用語・固有名詞の確定置換 |
| ⑥ | merge_short_segments | 短セグメントマージ・後処理 |

> Claude API は使用しない（コストゼロ）。LLM補正は任意フラグで後から追加可能。

---

## 実装タスク一覧

### Phase 1: 環境セットアップ
- [x] `requirements.txt` 生成
- [x] `install.sh` 生成（ffmpeg含む、Python 3.10+ 自動検出）
- [x] `.env.example` 生成（HF_TOKEN設定用）
- [x] 動作確認スクリプト `check_env.py` 生成

### Phase 2: Skillモジュール実装
- [x] `skills/audio_preprocess.py` — ノイズ除去・正規化・16kHz変換
- [x] `skills/transcribe.py` — faster-whisper + ハルシネーション防御
- [x] `skills/diarize.py` — WhisperX align + pyannote話者分離
- [x] `skills/correct_terms.py` — TERM_DICT辞書補正 + 繰り返し除去
- [x] `skills/postprocess.py` — セグメントマージ・出力整形

### Phase 3: パイプライン統合
- [x] `pipeline.py` — 全Skillを統合したメインパイプライン
- [x] `config.py` — 設定の一元管理（話者名・辞書・閾値）

### Phase 4: 出力・フォーマット
- [x] TXT形式出力（話者付き・タイムスタンプ付き）
- [x] JSON形式出力（後続処理・スプレッドシート連携用）
- [x] SRT形式出力（字幕・確認用）

### Phase 5: CLI・自動化
- [x] `run.py` — CLIエントリーポイント（argparse）
- [x] バッチ処理対応（ディレクトリ一括処理）
- [x] 処理ログ出力

---

## ディレクトリ構造

```
transcription-pipeline/
├── PLAN.md                        ← このファイル
├── CLAUDE.md                      ← Claude Code プロジェクト指示
├── requirements.txt
├── install.sh
├── .env.example
├── config.py                      ← 全設定の一元管理
├── pipeline.py                    ← メインパイプライン
├── run.py                         ← CLIエントリーポイント
├── check_env.py                   ← 環境確認スクリプト
├── skills/
│   ├── __init__.py
│   ├── audio_preprocess.py        ← Skill: 音声前処理
│   ├── transcribe.py              ← Skill: 文字起こし
│   ├── diarize.py                 ← Skill: 話者分離
│   ├── correct_terms.py           ← Skill: 専門用語補正
│   └── postprocess.py             ← Skill: 後処理
├── prompts/
│   ├── system.md                  ← システムプロンプト
│   └── correction.md              ← LLM補正用プロンプト（将来用）
├── hooks/
│   ├── pre_transcribe.py          ← Hook: 文字起こし前処理
│   └── post_pipeline.py           ← Hook: パイプライン完了後処理
├── .claude/
│   ├── settings.json              ← Claude Code Hooks設定
│   ├── commands/
│   │   ├── transcribe.md          ← /transcribe スラッシュコマンド
│   │   ├── diarize.md             ← /diarize スラッシュコマンド
│   │   ├── batch.md               ← /batch スラッシュコマンド
│   │   └── check.md               ← /check スラッシュコマンド
│   └── agents/
│       ├── preprocessor.md        ← Sub-agent: 音声前処理
│       ├── transcriber.md         ← Sub-agent: 文字起こし
│       ├── diarizer.md            ← Sub-agent: 話者分離
│       └── corrector.md           ← Sub-agent: 用語補正
└── output/                        ← 出力ディレクトリ（自動生成）
```

---

## 制約・注意事項

- Python 3.10以上が必要
- ffmpeg がシステムにインストール済みであること
- HuggingFace トークンは `.env` ファイルで管理（コミット禁止）
- pyannote モデル利用規約への同意が必要（HFページで手動同意）
- 初回起動時にモデルが自動ダウンロードされる（合計約5GB）
- CPU実行を前提とする（GPUがある場合は config.py で切替可能）

---

## 期待する精度目安

| 条件 | 話者分離精度 | 用語認識精度 |
|---|---|---|
| クリアな録音・2名会話 | 92〜96% | 95%以上 |
| ノイズあり・2名会話 | 80〜88% | 90%以上 |
| 3名以上の会話 | 75〜85% | 90%以上 |
