#!/bin/bash
# install.sh — セットアップスクリプト

set -e
echo "🎙️  文字起こしパイプライン セットアップ"
echo "========================================"

# ── ffmpeg チェック ──
if ! command -v ffmpeg &>/dev/null; then
  echo "📦 ffmpeg をインストールします..."
  if [[ "$OSTYPE" == "darwin"* ]]; then
    brew install ffmpeg
  elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
    sudo apt-get update && sudo apt-get install -y ffmpeg
  else
    echo "⚠️  Windows の場合: https://ffmpeg.org/download.html からインストールしてください"
  fi
else
  echo "✅ ffmpeg: $(ffmpeg -version 2>&1 | head -1)"
fi

# ── Python バージョン確認（3.10以上が必須）──
PYTHON_BIN=""
for candidate in python3.12 python3.11 python3.10 python3.13 python3; do
  if command -v "$candidate" &>/dev/null; then
    VER=$("$candidate" -c 'import sys; print("{}.{}".format(sys.version_info[0], sys.version_info[1]))')
    MAJ=${VER%.*}; MIN=${VER#*.}
    if [ "$MAJ" -eq 3 ] && [ "$MIN" -ge 10 ]; then
      PYTHON_BIN=$(command -v "$candidate")
      break
    fi
  fi
done
if [ -z "$PYTHON_BIN" ]; then
  echo "❌ Python 3.10以上が見つかりません。brew install python@3.11 を実行してください。"
  exit 1
fi
echo "✅ Python: $("$PYTHON_BIN" --version) ($PYTHON_BIN)"

# ── 仮想環境 ──
if [ ! -d "venv" ]; then
  echo "📦 仮想環境を作成します..."
  "$PYTHON_BIN" -m venv venv
fi
source venv/bin/activate
echo "✅ 仮想環境: $(which python)"

# ── pip インストール ──
echo "📦 依存ライブラリをインストールします..."
pip install --upgrade pip -q
pip install -r requirements.txt

# ── .env ファイル ──
if [ ! -f ".env" ]; then
  cp .env.example .env
  echo ""
  echo "⚠️  .env ファイルを作成しました。"
  echo "   HUGGINGFACE_TOKEN を設定してください:"
  echo "   → .env ファイルを開いて hf_xxx... を入力"
  echo ""
else
  echo "✅ .env ファイル: 存在確認済み"
fi

# ── output ディレクトリ ──
mkdir -p output
echo "✅ output/ ディレクトリ: 準備完了"

echo ""
echo "========================================"
echo "✅ セットアップ完了!"
echo ""
echo "次のステップ:"
echo "  1. .env に HUGGINGFACE_TOKEN を設定"
echo "  2. python check_env.py で動作確認"
echo "  3. python run.py <音声ファイル> で実行"
echo ""
echo "Claude Code で使う場合:"
echo "  claude --model claude-sonnet-4-5 ."
