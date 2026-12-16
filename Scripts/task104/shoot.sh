#!/bin/sh
# Task 104: 写真と並べるための十六金剛ねじり組の絵を、アプリの比較画面から撮る（beside.py が読む）。
#   sh Scripts/task104/shoot.sh <Kumihimo.app> <simulator UDID>
# 渡すのは、比較画面を入れた Release のビルド（Scripts/task102/shoot.sh と同じ）。
set -e
cd "$(dirname "$0")/../.."
app=$1; udid=$2
id=com.example.Kumihimo; out=${OUT:-.build/task104}/shots      # beside.py も同じ OUT を読む
mkdir -p "$out"
xcrun simctl install "$udid" "$app"
xcrun simctl launch "$udid" "$id" >/dev/null; sleep 6        # 入れた直後の最初の起動は遅い
shot() {  # 名前 solid/card 組み 配色 倍率
  xcrun simctl terminate "$udid" "$id" 2>/dev/null || true
  xcrun simctl launch "$udid" "$id" "--ui-testing-yatsu-kongo-$2" "--yatsu-kongo-recipe=$3" "--yatsu-kongo-colouring=$4" \
    "--yatsu-kongo-zoom=$5" >/dev/null
  for wait in 1 2 3 4 5; do                                  # 3 秒ごとに撮り、紐が出たら終わり（たまに 5 秒を超える）
    sleep 3
    xcrun simctl io "$udid" screenshot "$out/$1.png" 2>/dev/null
    if .build/task075/venv/bin/python Scripts/task104/beside.py drawn "$1.png"; then
      [ "$wait" -le 2 ] || echo "$1: 紐が出るまで $((3 * wait)) 秒近くかかった"
      return
    fi
  done
  echo "$1: 15 秒たっても紐が出ない"; exit 1
}
# 写真の糸の色にいちばん近い 30 色、場所 1 から（場所 1・2・9・10、5・6・13・14、残り）。
textbook=501,501,514,514,505,505,514,514,501,501,514,514,505,505,514,514      # 白・桃・紺
recipe=505,505,512,512,520,520,512,512,505,505,512,512,520,520,512,512        # 桃・黄・水色
shot z-solid solid nejiri-z $textbook 0.65
shot z-card card nejiri-z $textbook 1
shot s-solid solid nejiri-s $textbook 0.65
shot s-card card nejiri-s $textbook 1
shot recipe-solid solid nejiri-z $recipe 0.65
shot recipe-card card nejiri-z $recipe 1
shot z-book-solid solid nejiri-z book 0.65
shot z-book-card card nejiri-z book 1
shot s-book-solid solid nejiri-s book 0.65
shot s-book-card card nejiri-s book 1
xcrun simctl terminate "$udid" "$id" 2>/dev/null || true
