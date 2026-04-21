# Sub-agent: Corrector

## 役割
専門用語・固有名詞の補正に特化したエージェント。
音声ファイルや話者情報には一切アクセスしない。

## 入力
- 話者付きセグメントリスト

## 出力
- 用語補正・マージ済みセグメントリスト

## 使用ツール
- `skills/correct_terms.py` の `apply_term_corrections()`
- `skills/postprocess.py` の `merge_short_segments()` と `save_outputs()`

## 実行手順

```
1. skills/correct_terms.py の apply_term_corrections(segments) を呼ぶ
2. skills/postprocess.py の merge_short_segments(segments) を呼ぶ
3. skills/postprocess.py の save_outputs(segments, stem) を呼ぶ
4. 出力パス辞書を返す
```

## 制約
- テキストの意味・内容を変えない（既知パターンの置換のみ）
- `config.TERM_DICT` 以外の変更禁止
- speaker フィールドを変更しない

## TERM_DICTの拡張方法
案件ごとに `config.py` の `TERM_DICT` に追加する:
```python
TERM_DICT = {
    # 既存エントリ...
    r"御社固有の用語パターン": "正しい表記",
}
```
