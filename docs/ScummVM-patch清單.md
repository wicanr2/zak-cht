# ScummVM patch 清單

`patches/scummvm-zhtw.patch` 修改了 3 個檔，9 處改動，全部包在 `ZH_CHN` / `ZH_TWN` 條件分支內，理論上不影響其他語言遊戲。

## 改動位置與原因

### `engines/scumm/charset.cpp`

1. **`loadCJKFont`**：把 `GID_ZAK` 加進 ZH_CHN 白名單，`numChar = 23940`（GBK 全 range，含繁中擴展字）
2. **`get2byteCharPtr`**：對 FMTowns + ZH_CHN/ZH_TWN 不再 early return null；ZAK case 用 GBK 線性 index
3. **`CharsetRendererV3::getDrawWidthIntern`**：CJK 返回 `_2byteWidth`（12px）
4. **`CharsetRendererV3::getDrawHeightIntern`**：CJK 返回 `_2byteHeight`（12px）— **最關鍵的高度 fix**
5. **`CharsetRendererTownsV3::getFontHeight`**：ZH 回 `_2byteHeight + 1` 而非硬寫 8，否則對話行間距 8px 中文 12px → 上下行重疊 4px
6. **`addLinebreaks`**：兩個改動：
    - CJK byte-level break point（每個 CJK 字都是合法 break，原本只 break 在 ASCII 空格）
    - wrap 點從 `0xD` newline 改成 `0xFF 0x03` click-to-continue（避免第 2 行擠進 main virtscreen 被覆蓋）

### `engines/scumm/string.cpp`

7. **`drawString` 0xFE 處理**：ZH 模式下，`0xFE` 不再視為 SCUMM v3 escape（避免吃掉 GB18030 lead byte）
8. **`convertMessageToString`** `@` strip 例外：ZH + lastChr 是 CJK lead 時，`@` (0x40) 視為 GBK trail，不 strip。否則「這」(0xDF40) 的 0x40 被當 padding 砍掉，整行 byte 對齊崩潰。

### `engines/scumm/verbs.cpp`

9. **`drawVerb` row spacing**：CJK 把 verb 從 row × 8 重新對齊到 row × `_2byteHeight`，避免 12px verb 字擠在 8px 行內互相黏住
10. **`findVerbAtPos` hit-test**：同步把 `curRect.top` 從 8-aligned read-time 換算為 12-aligned，使滑鼠 hover 行能對到實際畫面位置

## 為什麼不改 `initScreens` 把 main 下移

試過 — 靜態擴大 text area（16→24），main 跟著下移 8px，但 SCUMM script 進 room 時會自己呼叫 `initScreens(16, 144)` 把設定洗掉。即使改在 `initScreens` 入口 hook，房間背景圖、物件 hit-box 也仍預設 main 從 y=16 開始 → 整個畫面糊掉。

最後採用 **click-to-continue 方案**（patch #6）：長對話自動分段顯示，每段 1 行，永遠不會撞 main。
