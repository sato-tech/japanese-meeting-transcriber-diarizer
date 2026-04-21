# /check コマンド

環境が正しく設定されているか確認する。

## 使い方
```
/check
```

## チェック内容
- Python バージョン（3.10以上）
- ffmpeg インストール確認
- 全依存ライブラリの import チェック
- HUGGINGFACE_TOKEN の設定確認

## 実行コマンド
```bash
python check_env.py
```

問題があった場合は `install.sh` を実行して解決してください。
