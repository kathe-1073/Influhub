#!/usr/bin/env bash
# ============================================================
# build.sh — Render 雲端部署用的 build 指令
#
# Render 是 Linux 環境，這支 script 會：
#   1. 安裝 Python 套件
#   2. 用 gcc 把 matcher.c / analytics.c 編成 Linux 執行檔
# ============================================================
set -o errexit  # 任何一步失敗就中止

echo "===> 安裝 Python 套件"
pip install -r backend/requirements.txt

echo "===> 編譯 C 引擎 (Linux)"
cd c_engine
gcc matcher.c   -o matcher   -O2
gcc analytics.c -o analytics -O2
cd ..

echo "===> 編譯完成"
ls -la c_engine/matcher c_engine/analytics
