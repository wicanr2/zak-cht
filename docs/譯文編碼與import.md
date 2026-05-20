# 譯文編碼與 import 流程

## 譯文格式

`translations/zh_verb_zh.txt` 是 UTF-8 文字檔，每行格式：

```
[<room>:<type>#<id>]<譯文>
```

- `<room>`：3 位數房間號（001-099）
- `<type>`：`LS` (local script)、`ON` (object name)、`OC` (object class)、`SC` (script)
- `<id>`：物件/腳本 id

範例：

```
[001:LS#0214]這裡是電話公司。\255\001您的電話已停話。\255\003請來本公司結清帳單。
[002:ON#0111]門
[049:SC#0036]推
```

## SCUMM 控制碼

譯文裡會看到 `\<255>\<n>` 序列，是 SCUMM 引擎的控制碼。詳見 [`控制碼與物件名速查.md`](./控制碼與物件名速查.md)。

## 編碼流程（UTF-8 → scummtr 吃的 GBK）

`tools/encode-gbk.py` 做三件事：

1. **UTF-8 → GBK** — 用 Python `text.encode('gbk', errors='replace')`，可 cover GBK 全 range
2. **0x5C escape** — GBK trail 若剛好是 `0x5C`（backslash），scummtr 會誤以為是 escape 起點。轉成字面 `\134`
3. **LF → CRLF** — scummtr `-w` 旗標需要 Windows 換行

用法：

```bash
python3 tools/encode-gbk.py translations/zh_verb_zh.txt /tmp/scummtr.txt
```

## 匯入遊戲 LFL

`tools/import-to-game.sh` 把 GBK 譯文寫進 *.LFL：

```bash
./tools/import-to-game.sh ~/zak-game translations/zh_verb_zh.txt
```

內部跑：

```bash
cp /tmp/scummtr.txt ~/zak-game/scummtr.txt
cd ~/zak-game
rm -f *scummio-tmp   # 清掉 partial-import 殘留
scummtr -g zaktowns -rwh -A ao -i
```

### 參數說明

- `-g zaktowns`：FM-Towns 版 game id
- `-r`：raw mode（保留原始字節，不做 Win-1252 轉換）
- `-w`：CRLF 行尾
- `-h`：include context（行首 `[room:type#id]`）
- `-A ao`：保護 actors / objects 不被誤改 size，但 **允許 verbs resize**（中文 verb 通常比英文短）
  - 注意：不要用 `-A aov`，否則 verb 短於英文的內容寫不進去
- `-i`：import mode

## Sandbox import quirks

幾個踩過的坑：

1. **`cp` 不覆蓋 executable mode files** — 用 `rsync --delete -av src/ dst/` 或 `rm -f` + `cp`
2. **scummtr 中途 fail 會 partial-modify LFL** — 之後 import 撞 stale state，必須 fresh copy LFL
3. **`scummio-tmp` 殘留** — import 失敗會留下 `*.LFL~~scummio-tmp`，下次 import 報「already exists」，要 `rm -f *scummio-tmp`
4. **不要直接動 Steam 目錄** — Steam 完整性檢查會把你的修改覆蓋掉。所有操作都在獨立工作目錄
