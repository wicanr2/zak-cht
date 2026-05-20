#!/usr/bin/env python3
"""
把 UTF-8 譯文轉成 scummtr 可吃的格式：
- 編碼從 UTF-8 → GBK（會 cover GBK 全 range，包含繁中擴展字）
- GBK trail 若為 0x5C (`\`) 會被 scummtr 視為 escape 起點，轉成 `\134` 字面 escape
- 行尾從 LF → CRLF（scummtr `-w` 旗標需要）

用法:
    python3 encode-gbk.py <input.txt> <output.txt>

範例:
    python3 encode-gbk.py translations/zh_verb_zh.txt /tmp/scummtr.txt
"""
import sys

def encode_gbk(in_path, out_path):
    with open(in_path, 'rb') as f:
        data = f.read()
    text = data.decode('utf-8')
    gbk = text.encode('gbk', errors='replace')

    out = bytearray()
    prev_high = False
    for b in gbk:
        if prev_high:
            if b == 0x5C:
                out.extend(b'\\134')  # escape backslash that's actually GBK trail
            else:
                out.append(b)
            prev_high = False
        else:
            if 0x81 <= b <= 0xFE:
                out.append(b)
                prev_high = True
            else:
                out.append(b)

    text2 = bytes(out)
    text2 = text2.replace(b'\r\n', b'\n').replace(b'\n', b'\r\n')

    with open(out_path, 'wb') as f:
        f.write(text2)
    print(f'寫入 {out_path}: {len(text2)} bytes')

if __name__ == '__main__':
    if len(sys.argv) != 3:
        print('用法: encode-gbk.py <UTF-8 input> <GBK output>')
        sys.exit(1)
    encode_gbk(sys.argv[1], sys.argv[2])
