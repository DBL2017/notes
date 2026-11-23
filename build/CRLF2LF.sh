#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 1 || ! -d $1 ]]; then
  echo "用法: $0 <目录路径>" >&2
  exit 1
fi

find "$1" -type f -exec sed -i 's/\r$//' -- {} +
