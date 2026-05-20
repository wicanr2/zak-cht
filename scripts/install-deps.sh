#!/bin/bash
# ScummVM build dependencies for Ubuntu 22.04
# 跑法: sudo bash /home/anr2/tmp/zak/install-deps.sh
set -e

echo "=== 更新 apt cache ==="
apt update

echo ""
echo "=== 安裝 ScummVM build deps ==="
apt install -y \
    build-essential \
    libsdl2-dev \
    libsdl2-net-dev \
    libfreetype6-dev \
    libpng-dev \
    libjpeg-dev \
    libogg-dev \
    libvorbis-dev \
    libflac-dev \
    libmad0-dev \
    libmpeg2-4-dev \
    liba52-dev \
    libfaad-dev \
    libfluidsynth-dev \
    libcurl4-openssl-dev \
    libgtk-3-dev \
    nasm \
    pkg-config

echo ""
echo "=== 驗證 ==="
pkg-config --modversion sdl2 && echo "✅ SDL2"
pkg-config --modversion freetype2 && echo "✅ freetype"
pkg-config --modversion libpng && echo "✅ libpng"

echo ""
echo "=== 完成 ==="
echo "可以告訴 Claude '裝好了'，他會接著 patch + build ScummVM"
