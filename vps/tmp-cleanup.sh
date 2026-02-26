#!/usr/bin/env bash
set -euo pipefail

# 1 saatten eski geçici dosyaları temizle
TARGET_DIR="/tmp"
AGE_MINUTES=60

find "$TARGET_DIR" -type f \( -name "*.pdf" -o -name "*.docx" -o -name "*.txt" -o -name "*.png" -o -name "*.jpg" \) \
  -mmin "+${AGE_MINUTES}" \
  -print -delete || true
