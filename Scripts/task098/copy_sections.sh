#!/bin/sh
# Task 098: 解いた組みの区間（Task 097 の書き出し）を、アプリの資源へ写す。
#
# 正本は研究側の Scripts/task097/export/ である。**アプリ側の写しを直接書き換えないこと。**
#
#     sh Scripts/task098/copy_sections.sh           # 写す
#     sh Scripts/task098/copy_sections.sh --check   # 写しが正本と同じかだけを見る（違えば 1 で終わる）
set -eu

root=$(cd "$(dirname "$0")/../.." && pwd)
from="$root/Scripts/task097/export"
to="$root/Kumihimo/Resources/BraidSections"

if [ "${1:-}" = "--check" ]; then
    diff -r "$from" "$to" && echo "写しは正本と同じ（$(ls "$to" | wc -l | tr -d ' ') ファイル）"
    exit
fi

mkdir -p "$to"
rm -f "$to"/*.json "$to"/*.f32
cp "$from"/*.json "$from"/*.f32 "$to"/
diff -r "$from" "$to"
echo "写した（$(ls "$to" | wc -l | tr -d ' ') ファイル）: $to"
