#!/bin/sh
# Task 129: 十六金剛組 S・Z の絵を、アプリの比較画面から撮る（read_photos.py app が読む）。
#   sh Scripts/task129/shoot.sh <Kumihimo.app> <simulator UDID>
# 渡すのは、比較画面を入れた Release のビルド（作り方は Scripts/task104/README.md）。
# **機体は iPad を渡す。**iPhone の画面には紐が幅の 4.4 倍しか写らず、色の周期（約 3.7 倍）が読めない（iPad は約 6.7 倍）。
set -e
cd "$(dirname "$0")/../.."
app=$1; udid=$2
id=com.example.Kumihimo; out=.build/task129/shots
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
# 写真の糸の色（peek.py の AS）にいちばん近い 30 色、場所 1 から。S と Z は同じスリットに同じ色（どちらの本も）。
recipe=505,505,530,530,512,512,520,520,505,505,530,530,512,512,520,520      # レシピ本: 桃・黄緑・水色・金
heading=501,501,504,504,505,505,512,512,501,501,504,504,505,505,512,512     # 教科書の頭: 灰・藤鼠・桃・水色
shot rS solid kongo16-s $recipe
shot rZ solid kongo16-z $recipe
shot tS solid kongo16-s $heading
shot tZ solid kongo16-z $heading
shot card-s card kongo16-s book
shot card-z card kongo16-z book
xcrun simctl terminate "$udid" "$id" 2>/dev/null || true
