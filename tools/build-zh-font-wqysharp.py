#!/usr/bin/env python3
"""
chinese_gb16x12.fnt generator - 用 WenQuanYi Zen Hei Sharp 12px embedded bitmap
真實點陣字 (face 2 of wqy-zenhei.ttc)，比 TTF outline rasterize 清晰

ScummVM ZH_CHN ZAK: 12x12 點陣，GBK linear index
"""
import os
import freetype

NUM_CHAR = 23940
WIDTH = 12
HEIGHT = 12
ROW_BYTES = (WIDTH + 7) // 8  # = 2
BYTES_PER_GLYPH = ROW_BYTES * HEIGHT  # = 24

FONT_PATH = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'
FACE_INDEX = 2  # WenQuanYi Zen Hei Sharp (embedded bitmap)
SIZE_INDEX = 0  # 12px


def trail_offset(trail):
    return trail - 0x40 if trail < 0x7F else trail - 0x41


def gbk_index(lead, trail):
    return (lead - 0x81) * 190 + trail_offset(trail)


def render_char_bitmap(face, char):
    """用 freetype embedded bitmap render，回傳 24 bytes (12x12 1-bit)"""
    out = bytearray(BYTES_PER_GLYPH)
    try:
        face.load_char(char, freetype.FT_LOAD_RENDER | freetype.FT_LOAD_MONOCHROME | freetype.FT_LOAD_TARGET_MONO)
    except Exception:
        return bytes(out)  # empty

    bitmap = face.glyph.bitmap
    bw = bitmap.width
    bh = bitmap.rows
    pitch = bitmap.pitch
    # bitmap_left/top 是 baseline 相對位置
    bl = face.glyph.bitmap_left
    bt = face.glyph.bitmap_top  # top y of bitmap relative to baseline
    # 我們把 bitmap 對齊到 12x12 cell - vertical center 對齊
    # baseline 大約在 cell 第 10 row 左右 (12px font, ascender ~ 10)
    # 用 cell offset: dst_y = (12 - bh) // 2 (centerY) - bt + bh ? 太複雜
    # 簡化：左對齊 + 上對齊 (bitmap_top 是 baseline 高，bitmap 從 (top - height) 開始)
    # 一般做法：dst_y_start = 12 - bt (使 baseline 對齊 cell 底)
    # 對 12px 字 baseline 一般在 row 10 左右
    # 我們用 dst_y_start = 10 - bt
    dst_y_start = max(0, 10 - bt)
    dst_x_start = max(0, bl)

    # 把 bitmap (mono, MSB-first) 寫進 out (mono, MSB-first byte 0 = col 0-7, byte 1 = col 8-11)
    for row in range(bh):
        dst_y = dst_y_start + row
        if dst_y < 0 or dst_y >= HEIGHT:
            continue
        for col in range(bw):
            dst_x = dst_x_start + col
            if dst_x < 0 or dst_x >= WIDTH:
                continue
            # Read pixel from bitmap
            byte_offset = row * pitch + col // 8
            bit = (bitmap.buffer[byte_offset] >> (7 - (col % 8))) & 1
            if bit:
                # Write to out
                if dst_x < 8:
                    out[dst_y * ROW_BYTES] |= (1 << (7 - dst_x))
                else:
                    out[dst_y * ROW_BYTES + 1] |= (1 << (7 - (dst_x - 8)))
    return bytes(out)


def main():
    face = freetype.Face(FONT_PATH, FACE_INDEX)
    # 用 embedded bitmap (select size by ppem)
    face.select_size(SIZE_INDEX)

    data = bytearray(NUM_CHAR * BYTES_PER_GLYPH)
    rendered = 0
    no_glyph = 0

    for lead in range(0x81, 0xFF):
        for trail in range(0x40, 0xFF):
            if trail == 0x7F:
                continue
            idx = gbk_index(lead, trail)
            gb_bytes = bytes([lead, trail])
            try:
                ch = gb_bytes.decode('gbk')
            except UnicodeDecodeError:
                no_glyph += 1
                continue
            if not ch or ch == '�':
                no_glyph += 1
                continue
            glyph = render_char_bitmap(face, ch)
            if any(b != 0 for b in glyph):
                data[idx * BYTES_PER_GLYPH:idx * BYTES_PER_GLYPH + 24] = glyph
                rendered += 1
            else:
                no_glyph += 1

    out_path = '/home/anr2/zak-zh/working/ScummVM/enhanced/chinese_gb16x12.fnt'
    with open(out_path, 'wb') as f:
        f.write(data)
    print(f"已寫入: {out_path}")
    print(f"渲染: {rendered}, 無 glyph: {no_glyph}")
    print(f"檔案大小: {len(data)} bytes")


if __name__ == '__main__':
    main()
