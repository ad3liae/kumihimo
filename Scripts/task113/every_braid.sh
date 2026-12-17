#!/bin/sh
# Task 113 追補1: 9つの組みの3Dとカードを、比較画面から同じ条件で撮る。描き方を替えた前と後で
# 撮り、differ.py で画素ごとに比べる。
#   sh Scripts/task113/every_braid.sh <Kumihimo.app> <simulator UDID> <出力の folder> [組み…]
# 渡すのは、比較画面を入れた Release のビルド（作り方は Scripts/task104/README.md）。機体は縦に置く。
# 配色は each（糸を1本ずつ別の色）: 組みの見本配色を替えても、描き方の差だけが比べられる。
set -e
cd "$(dirname "$0")/../.."
app=$1; udid=$2; out=$3; shift 3
braids=${*:-s z gaeshi yotsu maru hira kaku nejiri-z nejiri-s}
id=com.example.Kumihimo
mkdir -p "$out"
xcrun simctl status_bar "$udid" override --time 9:41 --batteryState charged --batteryLevel 100
xcrun simctl install "$udid" "$app"
xcrun simctl launch "$udid" "$id" >/dev/null; sleep 6        # 入れた直後の最初の起動は遅い
shot() {  # 名前 solid/card 組み 回す角
  xcrun simctl terminate "$udid" "$id" 2>/dev/null || true
  xcrun simctl launch "$udid" "$id" "--ui-testing-yatsu-kongo-$2" "--yatsu-kongo-recipe=$3" \
    --yatsu-kongo-colouring=each "--yatsu-kongo-roll=${4:-0}" >/dev/null
  sleep 8
  xcrun simctl io "$udid" screenshot "$out/$1.png" 2>/dev/null
}
for braid in $braids; do
  shot "$braid-solid" solid "$braid"
  shot "$braid-solid-30" solid "$braid" 30
  shot "$braid-card" card "$braid"
done
xcrun simctl terminate "$udid" "$id" 2>/dev/null || true
xcrun simctl status_bar "$udid" clear
