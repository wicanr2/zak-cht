#!/usr/bin/env bash
# 把 GBK 譯文 import 進遊戲 LFL 檔
#
# 用法:
#   import-to-game.sh <GAME_DIR> <SCUMMTR_TXT>
#
# 範例:
#   ./import-to-game.sh ~/zak-zh/sandbox_final ~/zak-cht/translations/zh_verb_zh.txt
#
# 流程：
#   1. encode-gbk.py 把 UTF-8 → GBK + CRLF + 0x5C escape
#   2. 複製字型到遊戲目錄
#   3. 清掉舊的 scummio-tmp（partial-import 殘留）
#   4. 跑 scummtr -A ao -i

set -e

GAME_DIR="${1:-}"
TXT_INPUT="${2:-}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [[ -z "$GAME_DIR" || -z "$TXT_INPUT" ]]; then
    echo "用法: $0 <GAME_DIR> <UTF-8 譯文.txt>"
    exit 1
fi

# encode
TMP_GBK="$(mktemp -t scummtr-XXXXXX.txt)"
trap "rm -f $TMP_GBK" EXIT
python3 "$SCRIPT_DIR/encode-gbk.py" "$TXT_INPUT" "$TMP_GBK"

# copy to game dir
cp "$TMP_GBK" "$GAME_DIR/scummtr.txt"

# clean any partial-import junk
cd "$GAME_DIR"
rm -f *scummio-tmp

# import (scummtr 必須在 PATH 或者你自己 alias)
SCUMMTR_BIN="${SCUMMTR_BIN:-scummtr}"
"$SCUMMTR_BIN" -g zaktowns -rwh -A ao -i
echo "完成"
