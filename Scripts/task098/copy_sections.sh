#!/bin/sh
# Task 098: 解いた組みの区間（研究側の書き出し）を、アプリの資源へ写す。
#
# 正本は研究側の、それを書いた Task の export/ である（Task 102 から複数。下の sources）。
# **アプリ側の写しを直接書き換えないこと。**同じ名前のファイルが2つの正本にあれば、写さずに止まる。
#
#     sh Scripts/task098/copy_sections.sh           # 写す
#     sh Scripts/task098/copy_sections.sh --check   # 写しが正本と同じかだけを見る（違えば 1 で終わる）
set -eu

root=$(cd "$(dirname "$0")/../.." && pwd)
# 丸四つ組・八つ金剛組 S/Z・平源氏組・丸源氏組は 097（099 が書いた3つも同じ所）、角八つ組は 101、
# 十六金剛ねじり組 Z/S は 110（105 の w = 0.5 の解とその鏡）、八つ金剛返し組は 112、江戸八つ組は 123、八つ瀬組は 124、唐八つ組は 125、江戸源氏組は 126、十二平唐組は 127、綾杉組は 128、内記組は 131（平らにつぶした形）、鎖つなぎ組と八つ土筆組は 133、変わり唐八つ組は 134、平唐組は 135、丸唐組は 136（丸く押さえた形）、十六金剛組 S/Z・十二金剛組 S/Z（どちらも Z は S の鏡）・十六金剛返し組は 139、十二金剛返し組は 140。103・104・105 の export/ は研究の記録、129・130・137 のは 139 の前の形の記録で、写さない。
# **足したら KumihimoTests/BraidSilkSectionTests.swift の sources にも足すこと。**
sources="Scripts/task097/export Scripts/task101/export Scripts/task110/export Scripts/task112/export Scripts/task123/export Scripts/task124/export Scripts/task125/export Scripts/task126/export Scripts/task127/export Scripts/task128/export Scripts/task131/export Scripts/task133/export Scripts/task134/export Scripts/task135/export Scripts/task136/export Scripts/task139/export Scripts/task140/export"
to="$root/Kumihimo/Resources/BraidSections"

# 正本を1つに集めたもの。これと写しを比べる。
gathered=$(mktemp -d)
trap 'rm -rf "$gathered"' EXIT
for source in $sources; do
    for file in "$root/$source"/*.json "$root/$source"/*.f32; do
        name=$(basename "$file")
        if [ -e "$gathered/$name" ]; then
            echo "$name が2つの正本にある（$source とその前）" >&2
            exit 1
        fi
        cp "$file" "$gathered/"
    done
done

if [ "${1:-}" = "--check" ]; then
    diff -r "$gathered" "$to" && echo "写しは正本と同じ（$(ls "$to" | wc -l | tr -d ' ') ファイル）"
    exit
fi

mkdir -p "$to"
rm -f "$to"/*.json "$to"/*.f32
cp "$gathered"/* "$to"/
diff -r "$gathered" "$to"
echo "写した（$(ls "$to" | wc -l | tr -d ' ') ファイル）: $to"
