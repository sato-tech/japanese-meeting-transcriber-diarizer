"""
run.py — CLIエントリーポイント
使い方:
  python run.py meeting.mp4
  python run.py meeting.mp4 --speakers 2
  python run.py ./recordings/ --batch --speakers 2
"""
import argparse
import sys
import glob
from datetime import datetime
from pathlib import Path
from pipeline import run_pipeline
import config


def make_run_dir(base: str, stem: str) -> str:
    """1実行ごとに base/{YYYYMMDD_HHMMSS}_{stem}/ を作成してパスを返す。"""
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    run_dir = Path(base) / f"{ts}_{stem}"
    run_dir.mkdir(parents=True, exist_ok=True)
    return str(run_dir)


def prompt_num_speakers(default: int | None, lo: int = 2, hi: int = 5) -> int | None:
    """対話プロンプトで参加人数を選択。TTYでなければ default を返す。"""
    if not sys.stdin.isatty():
        return default
    d_label = f"デフォルト={default}" if default else "空Enter=自動推定"
    while True:
        raw = input(f"参加人数は？ [{lo}-{hi}] ({d_label}): ").strip()
        if not raw:
            return default
        if raw.isdigit() and lo <= int(raw) <= hi:
            return int(raw)
        print(f"  ⚠️  {lo}〜{hi} の数字で入力してください")


def main():
    parser = argparse.ArgumentParser(
        description="🎙️  高精度・無料 話者分離付き文字起こしパイプライン",
        formatter_class=argparse.RawTextHelpFormatter,
    )
    parser.add_argument(
        "input",
        help="入力ファイルパス（mp4/mp3/wav/m4a）またはディレクトリ（--batch時）",
    )
    parser.add_argument(
        "--speakers", "-s",
        type=int,
        default=None,
        help="話者数を固定指定（省略=config値、例: --speakers 2）",
    )
    parser.add_argument(
        "--output", "-o",
        default="output",
        help="出力ディレクトリ（デフォルト: output/）",
    )
    parser.add_argument(
        "--batch", "-b",
        action="store_true",
        help="ディレクトリ内の全ファイルを一括処理",
    )
    args = parser.parse_args()

    # --speakers が未指定なら対話プロンプトで選択（TTYのみ）
    if args.speakers is None:
        args.speakers = prompt_num_speakers(config.NUM_SPEAKERS)
        if args.speakers is not None:
            print(f"→ 参加人数: {args.speakers}名で処理します\n")

    SUPPORTED = ["*.mp4", "*.mp3", "*.wav", "*.m4a", "*.ogg", "*.flac"]

    if args.batch:
        # バッチモード
        d = Path(args.input)
        if not d.is_dir():
            print(f"❌ ディレクトリが見つかりません: {args.input}", file=sys.stderr)
            sys.exit(1)

        files = []
        for pat in SUPPORTED:
            files.extend(d.glob(pat))
        files = sorted(set(files))

        if not files:
            print(f"❌ 対応ファイルが見つかりません: {args.input}", file=sys.stderr)
            sys.exit(1)

        print(f"📂 バッチ処理: {len(files)}件")
        ok, ng = 0, 0
        for f in files:
            try:
                print(f"\n  ▶️  処理中: {f.name}")
                run_dir = make_run_dir(args.output, f.stem)
                print(f"     出力先: {run_dir}")
                run_pipeline(str(f), run_dir, args.speakers)
                ok += 1
            except Exception as e:
                print(f"  ❌ エラー: {f.name} — {e}", file=sys.stderr)
                ng += 1
                continue

        print(f"\n✅ バッチ完了: 成功{ok}件 / 失敗{ng}件")

    else:
        # シングルファイルモード
        if not Path(args.input).exists():
            print(f"❌ ファイルが見つかりません: {args.input}", file=sys.stderr)
            sys.exit(1)

        try:
            stem = Path(args.input).stem
            run_dir = make_run_dir(args.output, stem)
            print(f"📁 出力先: {run_dir}\n")
            result = run_pipeline(args.input, run_dir, args.speakers)
            print("\n✅ 完了!")
            for fmt, path in result["paths"].items():
                print(f"  [{fmt.upper()}] {path}")
        except Exception as e:
            print(f"\n❌ パイプラインエラー: {e}", file=sys.stderr)
            sys.exit(1)


if __name__ == "__main__":
    main()
