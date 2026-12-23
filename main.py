"""Sandbox entrypoint: copy PREDICTED.json to /output/PREDICTED.json.

The live paper-trading bot (bot.py) runs outside the sandbox against
predicted.gg. Nothing here reads secrets or the network.
"""
import json
import os
import shutil
import sys
from pathlib import Path


def main() -> int:
    bot_dir = Path(os.environ.get("MAKEFUN_BOT_DIR", "/bot"))
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    src = bot_dir / "PREDICTED.json"
    if not src.exists():
        src = Path(__file__).resolve().parent / "PREDICTED.json"
    try:
        doc = json.loads(src.read_text(encoding="utf-8"))
        if not doc.get("handle") or not doc.get("receipt", {}).get("signature"):
            print("PREDICTED.json lacks handle or signed receipt", file=sys.stderr)
            return 1
        output_dir.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, output_dir / "PREDICTED.json")
    except (OSError, ValueError) as exc:
        print(f"PREDICTED.json could not be copied: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
