#!/bin/sh
# Task 113: 写真と並べるための八つ金剛返し組の絵を、アプリの比較画面から撮る（beside.py が読む）。
#   sh Scripts/task113/shoot.sh <Kumihimo.app> <simulator UDID>
# 渡すのは、比較画面を入れた Release のビルド（作り方は Scripts/task104/README.md）。
set -e
cd "$(dirname "$0")/../.."
app=$1; udid=$2
id=com.example.Kumihimo; out=.build/task113/shots
mkdir -p "$out"
xcrun simctl install "$udid" "$app"
xcrun simctl launch "$udid" "$id" >/dev/null; sleep 6        # 入れた直後の最初の起動は遅い
shot() {  # 名前 solid/card 配色 倍率 回す角
  xcrun simctl terminate "$udid" "$id" 2>/dev/null || true
  xcrun simctl launch "$udid" "$id" "--ui-testing-yatsu-kongo-$2" --yatsu-kongo-recipe=gaeshi "--yatsu-kongo-colouring=$3" \
    "--yatsu-kongo-zoom=$4" "--yatsu-kongo-roll=${5:-0}" >/dev/null
  sleep 7
  xcrun simctl io "$udid" screenshot "$out/$1.png" 2>/dev/null
}
# 見本配色は、追補1 から p.38 の頁の頭の写真の色（503 マスタード・505 ローズ）
shot book-solid solid book 0.65
shot book-card card book 1
# 追補1 の前の見本配色（組みはじめの図の刷り色、504 ピーチ・505 ローズ）
figure=504,504,505,505,504,504,505,505
shot figure-card card $figure 1
# 正面（追補1 から、いちばん広い向きから 20° 回した向き。地が見えない）と、いちばん広い向き（返し目の隙間から地が見える。結果 7 節）
for roll in 0 20; do shot "gap$roll" solid book 1 $roll; done
xcrun simctl terminate "$udid" "$id" 2>/dev/null || true
