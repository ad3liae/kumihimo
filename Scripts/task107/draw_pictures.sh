#!/bin/sh
# Task 107: カードの「色を含まない絵」を描いて、アプリの資源（Kumihimo/Resources/BraidPictures）に置く。
#
# 描くのはアプリのコードそのもの（下の sources）で、この Mac の上で動かす。**区間ファイルを書き出し直したとき
# （Scripts/task098/copy_sections.sh のあと）と、下の sources の描き方・大きさを変えたときに、作り直すこと。**
# 忘れると KumihimoTests/BraidSilkPictureFileTests.swift が落ちる。
#
#     sh Scripts/task107/draw_pictures.sh           # 描いて置く
#     sh Scripts/task107/draw_pictures.sh --check   # 描き直して、置いてあるものと1バイトも違わないかを見る（違えば 1）
set -eu

root=$(cd "$(dirname "$0")/../.." && pwd)
to="$root/Kumihimo/Resources/BraidPictures"
app="$root/Kumihimo"
sources="$app/Domain/ThreadColor.swift
$app/Domain/BraidSilk/BraidSilkSection.swift
$app/Domain/BraidSilk/BraidSilkSectionFile.swift
$app/Features/BraidSimulation/BraidSolidLayout.swift
$app/Features/BraidSimulation/BraidSilkOpenness.swift
$app/Features/BraidSimulation/BraidSilkMesh.swift
$app/Features/BraidSimulation/BraidSilkTubes.swift
$app/Features/BraidSimulation/BraidSilkPicture.swift
$app/Features/BraidSimulation/BraidSilkPictureFile.swift"

work=$(mktemp -d)
trap 'rm -rf "${work:?}"' EXIT
mkdir "$work/pictures"
echo "$sources" | tr '\n' '\0' |
    xargs -0 xcrun swiftc -O -swift-version 6 -o "$work/draw" "$root/Scripts/task107/main.swift"
"$work/draw" "$app/Resources/BraidSections" "$work/pictures"

count=$(ls "$work/pictures" | wc -l | tr -d ' ')
if [ "${1:-}" = "--check" ]; then
    diff -r "$work/pictures" "$to" && echo "置いてある絵は、描き直したものと同じ（$count ファイル）"
    exit
fi

mkdir -p "$to"
rm -f "${to:?}"/*.picture
cp "$work/pictures"/* "$to"/
echo "描いた（$count ファイル、$(du -sk "$to" | cut -f1) KB）: $to"
