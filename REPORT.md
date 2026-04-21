# 話者分離付き文字起こし — 基盤選定レポート

作成日: 2026-04-18

---

## 1. 現状の HuggingFace 依存

HF token が必要なのは **`skills/diarize.py:29-32`** の **1 箇所のみ**です。

| モデル | 用途 | ゲート | Token |
|---|---|---|---|
| `pyannote/speaker-diarization-3.1` | 話者分離 | **あり（規約同意必須）** | **必要** |
| `pyannote/segmentation-3.0` | 上記の内部依存 | **あり** | **必要** |
| `Systran/faster-whisper-large-v3` | 文字起こし | なし | 不要 |
| `WAV2VEC2_ASR_BASE_960H` 系 | WhisperX alignment | なし | 不要 |

すなわち **「HF 回避 = pyannote を置き換える」** と同義です。

---

## 2. 代替案 総合比較（40分音声基準）

| 案 | 話者分離精度 | 処理時間 | HF 依存 | ローカル完結 | Web公開適性 | ライセンス | 初期費用 |
|---|---|---|---|---|---|---|---|
| **0** CPU + pyannote（現状） | ★★★★★ (92-96%) | 1.5〜2時間 | 必要 | ◯ | ✕ | Apache 2.0 | $0 |
| **A** Google Colab GPU + pyannote | ★★★★★ | 5〜10分 | 必要 | ✕ | ✕ 開発用途 | 同上 | $0 |
| **B** Apple Silicon MPS + pyannote | ★★★★★ | 40〜60分 | 必要 | ◯ | ✕ M-Mac縛り | 同上 | $0 |
| **C** Resemblyzer 置換（HF完全回避） | ★★★ (75-85%) | 1.5〜2時間 | **不要** | ◯ | △ CPU律速 | MIT | $0 |
| **D** NVIDIA NeMo + ローカルGPU | ★★★★★ | GPU次第 | **不要** | GPU有り時◯ | △ | Apache 2.0 | GPU代 |
| **E** Modal Labs + pyannote | ★★★★★ | 5〜10分 | 必要 | ✕ | **◎** | 同上 | **$0**（無料枠） |
| **F** Modal Labs + NeMo | ★★★★★ | 5〜10分 | **不要** | ✕ | ◯ | Apache 2.0 | **$0**（無料枠） |

---

## 3. Web 公開を視野に入れた評価

### 要件
- **スループット**: 同時多数リクエストを捌ける
- **コスト**: 使用量ゼロ時は課金ゼロ（秒課金/無料枠）
- **プライバシー**: 音声は個人情報扱い、保管リージョンを制御可能
- **スケール**: バースト時の自動スケール
- **運用負荷**: インフラ人員ゼロで回せる

### 非推奨の理由

| 案 | 非推奨理由 |
|---|---|
| 0（CPU） | 1推論1.5〜2時間は Web サービス不可能 |
| A（Colab） | セッション切断・API 非対応、本番前提でない |
| B（MPS） | M-Mac の物理環境に縛られる、スケールしない |
| C（Resemblyzer） | CPU 推論で遅い＋精度不足（B2B 会議では致命的） |
| D（ローカル NeMo） | 自前 GPU は待機コスト高（A100 ~$2/h 常時起動＝月数万円） |

### 推奨候補: **Serverless GPU**

| プロバイダ | 特徴 | 無料枠 | pyannote親和性 |
|---|---|---|---|
| **Modal Labs** | Python デコレータで GPU 関数化、cold start 短い | **月 $30** | ◎ そのまま動く |
| **Replicate** | モデル公開 → HTTP API、UI 直結 | 少額クレジット | ◯ |
| **RunPod Serverless** | 最安、GPU 秒課金 | クレジット式 | ◯ |
| **HF Inference Endpoints** | pyannote 公式推論 | なし（有料） | ◎ |

**本命は Modal**: 現状コードをほぼそのまま `@stub.function(gpu="T4")` でラップ可能、Python ネイティブ。

### ライセンス確認

| ライブラリ | ライセンス | 商用可 | 備考 |
|---|---|---|---|
| pyannote.audio 3.x | MIT | ◯ | モデル利用規約の同意は必要（商用OK） |
| Whisper / faster-whisper | MIT | ◯ | 無制限 |
| WhisperX | BSD-2-Clause | ◯ | 無制限 |
| Resemblyzer | MIT | ◯ | 無制限 |
| NVIDIA NeMo | Apache 2.0 | ◯ | モデル毎に個別ライセンスあり |

### プライバシー観点

- 会議音声は個人情報 → リージョン管理が重要（Modal は `ap-northeast-1` 相当も指定可）
- pyannote/Whisper の**推論はローカル（Modal コンテナ内）で完結**し、HF には初回モデル DL しか行かない → 許容範囲
- **Colab は NG**（データが Google 社に渡る、B2B 案件では非推奨）

---

## 4. 推奨

### ★ 現状（今すぐ試したい）

**B 案: `config.py` の `DEVICE = "cpu"` → `"mps"`**

- 工数: **1行変更**
- 効果: 1.5〜2倍高速（40分音声 → 約40〜60分処理）
- `pyannote` と `whisperx` alignment が Apple Silicon GPU を利用
- `faster-whisper` は CTranslate2 で CPU のまま（ただし Apple Accelerate BLAS で最適化済み）

> より速くしたいなら **A 案（Colab）** に一度だけ移植するのが現実解。

### ★ Web 公開を視野に入れた場合

**E 案: Modal Labs + 現状パイプライン**

理由:
1. **現状コードを変更せずに済む**（ラッピングのみ）
2. **月 $30 の無料枠**（T4 GPU で約 50〜100 時間相当）
3. **Python デコレータだけで GPU 関数化**（Dockerfile 不要）
4. **HTTP エンドポイント化も 1 デコレータ**（`@web_endpoint`）
5. **HF token は Modal Secrets で安全管理**

**移行ステップ:**
1. `pipeline.run_pipeline` を `@stub.function(gpu="T4", secrets=[hf_secret])` でラップ
2. MP4 入力を Modal Volume または S3 経由に変更（長尺対応）
3. `@web_endpoint` で HTTP API 化
4. 認証 + レート制限を前段（Cloudflare Workers / Vercel Edge Functions）で実装
5. 簡易 UI（Next.js, ~1日）を追加

**将来の分岐点:**
- HF 依存が運用負担になった or 規約変更リスクを避けたい → **F 案（NeMo 置換）** へ
- 精度/ライセンス双方問題なければ pyannote で継続

---

## 5. 段階的ロードマップ

| Phase | 期間 | 目的 | アクション | 環境 |
|---|---|---|---|---|
| **Now** | 当日 | 品質確認 | MPS 切替 + 40分 MP4 で動作確認 | ローカル |
| **PoC** | 1〜2週間 | API 化 | Modal にデプロイ、HTTP エンドポイント化、curl で動作確認 | Modal 無料枠 |
| **MVP** | 1ヶ月 | ユーザー動作 | 簡易 UI、認証、レート制限、エラーハンドリング | Modal + Supabase 等 |
| **Beta** | 2〜3ヶ月 | 商用前 | 長尺対応、決済（Stripe）、利用規約、SLA | 同上 |
| **Prod** | 3ヶ月〜 | 本番 | NeMo 評価、コスト最適化、多言語対応 | Modal / Replicate |

---

## 6. 次のアクション

1. **今日**: `config.py:DEVICE = "mps"` に変更して 40分 MP4 で動作確認
2. 出力 TXT から**専門用語候補**を抽出 → `config.py:TERM_DICT` に追加
3. 品質 OK なら **Modal PoC** 開始（別 PR）

---

## 付録 A: コマンド比較

### 現状（CPU）
```bash
source venv/bin/activate
python run.py recordings/meeting.mp4 --speakers 2
# → 約 1.5〜2 時間
```

### B 案（MPS）
```bash
# config.py を編集: DEVICE = "mps"
python run.py recordings/meeting.mp4 --speakers 2
# → 約 40〜60 分
```

### E 案（Modal; 将来像）
```bash
# 開発: modal serve deploy.py
# 本番: modal deploy deploy.py
curl -X POST https://xxx.modal.run/transcribe \
  -F "file=@meeting.mp4" \
  -F "speakers=2"
# → 約 5〜10 分（非同期）
```

---

## 付録 B: コスト試算（Web 公開後）

| 想定ユーザー | 月間音声時間 | Modal 実処理時間 (T4) | 月額 |
|---|---|---|---|
| 個人/無料 | 10時間 | ~1.5h | **$0**（無料枠内）|
| スタートアップ | 100時間 | ~15h | 約 $8 |
| 中小企業 | 1000時間 | ~150h | 約 $80 |
| 大規模 | 10000時間 | ~1500h | 約 $800 |

T4 GPU 単価: **$0.000164/s ≒ $0.59/h**、1時間音声あたり約 9分処理と仮定。
