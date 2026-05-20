# Zak McKracken FM-Towns 繁體中文化

把 Steam 上的 [Zak McKracken and the Alien Mindbenders (FM-Towns 版)](https://store.steampowered.com/app/293560/) 透過自製 patch 的 ScummVM + scummtr + 自製字型 + 譯文，做成可玩的繁體中文版本。

不含遊戲本體（受版權保護），只放中文化相關的工具、patch、譯文與文件。

> **遊戲版權聲明**：《Zak McKracken and the Alien Mindbenders》原版權屬 **LucasArts / Lucasfilm Games / The Walt Disney Company**。本專案不包含、不重新發布任何遊戲原始檔；所有中文化內容（patch / 譯文 / 字型 / 工具）皆為衍生作品，僅供已合法購買原版遊戲的玩家使用。

## 畫面

| | |
|---|---|
| ![boss-dialog](screenshots/01-boss-dialog.png) | ![verb](screenshots/02-verb-zhcht.png) |
| 老闆對話 — 兩行中文自動分頁 | Verb 介面中文化（給 / 讀） |

![room](screenshots/03-room-overview.png)

## 成果

- ✅ 對話、物件名、verb 介面全中文
- ✅ 真實 12×12 點陣字（WenQuanYi Zen Hei Sharp embedded bitmap）
- ✅ 自動換頁（CJK auto-wrap → click-to-continue）
- ✅ 保留 FM-Towns 雙層彩色畫面
- ✅ Verb 滑鼠 hit-test 對齊 12px 行距

## 環境

- Linux（測試於 Ubuntu）
- ScummVM 源碼 (master)
- scummtr 0.6.0 (用來 export/import LFL 文字)
- Python 3 + freetype-py
- 字型：`fonts-wqy-zenhei` apt 套件

## 步驟概覽

1. **準備源碼樹**：clone ScummVM 與 scummtr，套用 `patches/` 下兩個 patch
2. **產字型**：`tools/build-zh-font-wqysharp.py` 跑出 `chinese_gb16x12.fnt`（23940 GBK 字）
3. **編碼譯文**：`tools/encode-gbk.py` 把 UTF-8 譯文轉成 scummtr 吃的 GBK + CRLF
4. **匯入遊戲檔**：`tools/import-to-game.sh` 跑 scummtr 把譯文寫進 *.LFL
5. **啟動**：用 patched ScummVM 載入該目錄即可

詳細指南見 [`docs/`](./docs/) 內各篇。

## 目錄結構

```
zak-cht/
├── README.md                  本檔
├── docs/                      設計文件
│   ├── 進度與里程碑.md
│   ├── ScummVM-patch清單.md
│   ├── 字型方案.md
│   ├── 譯文編碼與import.md
│   └── 控制碼與物件名速查.md
├── patches/
│   ├── scummvm-zhtw.patch     ScummVM 中文化 patch (3 個檔，9 處改動)
│   └── scummtr-cjk.patch      scummtr CJK-tolerant patch (funcLenSafe)
├── tools/
│   ├── build-zh-font-wqysharp.py   字型 generator
│   ├── encode-gbk.py               UTF-8 → GBK + CRLF + 0x5C escape
│   ├── translate-objects.py        批次翻譯物件名
│   └── import-to-game.sh           整套 import wrapper
├── translations/
│   └── zh_verb_zh.txt         UTF-8 主譯文（含 verb / 對話 / 物件名）
└── scripts/
    └── start.sh.example       啟動範例（請改成你自己的路徑）
```

## 快速開始

```bash
# 1. 安裝相依
sudo apt install build-essential fonts-wqy-zenhei python3-pip
pip install freetype-py

# 2. clone + patch ScummVM
git clone https://github.com/scummvm/scummvm.git
cd scummvm && git apply /path/to/zak-cht/patches/scummvm-zhtw.patch
./configure && make -j$(nproc)

# 3. clone + patch scummtr
git clone https://github.com/dwatteau/scummtr.git
cd scummtr && git apply /path/to/zak-cht/patches/scummtr-cjk.patch
make

# 4. 把 Steam Zak FM-Towns 遊戲檔複製到工作目錄
cp -r "<STEAM_ZAK_PATH>"/* ~/zak-game/

# 5. 產字型
python3 /path/to/zak-cht/tools/build-zh-font-wqysharp.py ~/zak-game/chinese_gb16x12.fnt

# 6. import 譯文
/path/to/zak-cht/tools/import-to-game.sh ~/zak-game /path/to/zak-cht/translations/zh_verb_zh.txt

# 7. 啟動
/path/to/scummvm/scummvm --no-aspect-ratio -p ~/zak-game zaktowns
```

## 已知議題

- 譯文還有少數冷僻物件名（如 `Y A K - 1`）未翻
- 對話會分頁顯示（auto-wrap → click-to-continue，這是設計選擇而非 bug）
- 報紙標題、save/load 介面字型還可再優化

## 相關專案

- [ScummVM](https://github.com/scummvm/scummvm) — 遊戲引擎
- [scummtr](https://github.com/dwatteau/scummtr) — SCUMM 文字 import/export
- [文泉驛字型](http://wenq.org/) — 12px embedded bitmap 來源

## 授權

中文化 patch、譯文、工具腳本以 MIT License 釋出。

遊戲本身版權屬 LucasArts / Disney，本專案不含任何遊戲檔。
