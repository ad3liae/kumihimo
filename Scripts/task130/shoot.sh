#!/bin/sh
# Task 130: 十二金剛組 S・Z の絵を、アプリの比較画面から撮る（read_photos.py app が読む）。
#   sh Scripts/task130/shoot.sh <Kumihimo.app> <simulator UDID>
# 渡すのは、比較画面を入れた Release のビルド（作り方は Scripts/task104/README.md）。
# **機体は iPad を渡す。**iPhone の画面には紐が幅の 4.4 倍しか写らず、色の周期を2回くり返して読めない（iPad は約 6.7 倍）。
set -e
cd "$(dirname "$0")/../.."
app=$1; udid=$2
id=com.example.Kumihimo; out=.build/task130/shots
mkdir -p "$out"
xcrun simctl install "$udid" "$app"
xcrun simctl launch "$udid" "$id" >/dev/null; sleep 5        # 入れた直後の最初の起動は遅い
shot() {  # 名前 solid/card 組み 配色
  xcrun simctl terminate "$udid" "$id" 2>/dev/null || true
  xcrun simctl launch "$udid" "$id" "--ui-testing-yatsu-kongo-$2" "--yatsu-kongo-recipe=$3" "--yatsu-kongo-colouring=$4" \
    --yatsu-kongo-zoom=0.65 >/dev/null
  for wait in 1 2 3 4 5; do                                  # 紐が出るまで、3 秒ごとに撮り直す
    sleep 3
    xcrun simctl io "$udid" screenshot "$out/$1.png" 2>/dev/null
    if .build/task075/venv/bin/python -c "
import sys
from PIL import Image
im = Image.open(sys.argv[1]).convert('RGB').resize((200, 400))
sys.exit(sum(max(p) - min(p) > 60 for p in im.get_flattened_data()) < 400)" "$out/$1.png"; then return; fi
  done
  echo "$1: 15 秒たっても紐が出ない"; exit 1
}
# 教科書の頭の写真の糸の色にいちばん近い 30 色（Task 071 が測ったもの）、場所 1 から: 朱・サーモン・灰みの藤。S と Z は同じスリットに同じ色。
heading=506,506,504,504,529,529,506,506,504,504,529,529
shot tS solid kongo12-s $heading
shot tZ solid kongo12-z $heading
shot card-s card kongo12-s book
shot card-z card kongo12-z book
xcrun simctl terminate "$udid" "$id" 2>/dev/null || true
