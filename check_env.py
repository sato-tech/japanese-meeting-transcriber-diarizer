"""
check_env.py — 環境確認スクリプト
実行: python check_env.py
"""
import sys

def check(label: str, fn):
    try:
        result = fn()
        print(f"  ✅ {label}: {result}")
        return True
    except Exception as e:
        print(f"  ❌ {label}: {e}")
        return False

print("\n🔍 環境確認")
print("=" * 44)

results = []

# Python バージョン
results.append(check("Python", lambda: sys.version.split()[0]))

# ffmpeg
results.append(check("ffmpeg", lambda: __import__("shutil").which("ffmpeg") or (_ for _ in ()).throw(Exception("未インストール"))))

# 各ライブラリ
for lib in ["librosa", "soundfile", "noisereduce", "torch", "faster_whisper", "whisperx", "pyannote.audio"]:
    results.append(check(lib, lambda l=lib: __import__(l) and "OK"))

# HuggingFace トークン
from dotenv import load_dotenv
import os
load_dotenv()
hf = os.getenv("HUGGINGFACE_TOKEN", "")
results.append(check(
    "HF_TOKEN",
    lambda: (hf[:8] + "...") if hf.startswith("hf_") else (_ for _ in ()).throw(Exception(".env に HUGGINGFACE_TOKEN を設定してください"))
))

print("=" * 44)
ok = sum(results)
print(f"\n{'✅ 全チェック通過! run.py を実行できます。' if ok == len(results) else f'⚠️  {len(results)-ok}件の問題があります。install.sh を再実行してください。'}\n")
