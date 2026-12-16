#!/bin/sh
# Task 102: 写真と並べるための角八つ組の絵を、アプリの比較画面から撮る（beside.py が読む）。
#   sh Scripts/task102/shoot.sh <Kumihimo.app> <simulator UDID>
# 比較画面は #if DEBUG なので、Release の最適化のまま画面だけ入れたビルドを渡す（Scripts/task100/shoot.sh と同じ）:
#   xcodebuild build ... -configuration Release 'SWIFT_ACTIVE_COMPILATION_CONDITIONS=DEBUG'
set -e
cd "$(dirname "$0")/../.."
app=$1; udid=$2
id=com.example.Kumihimo; out=.build/task102/shots
mkdir -p "$out"
xcrun simctl install "$udid" "$app"
xcrun simctl launch "$udid" "$id" >/dev/null; sleep 6        # the first start after an install is slow
shot() {  # 名前 solid/card 配色 紐の軸まわりの角
  xcrun simctl terminate "$udid" "$id" 2>/dev/null || true
  xcrun simctl launch "$udid" "$id" "--ui-testing-yatsu-kongo-$2" --yatsu-kongo-recipe=kaku "--yatsu-kongo-colouring=$3" \
    --yatsu-kongo-zoom=0.8 "--yatsu-kongo-roll=$4" >/dev/null
  sleep 4
  xcrun simctl io "$udid" screenshot "$out/$1.png" 2>/dev/null
}
# 写真の色（Scripts/task101/photo.py の threads_colours・as_shot）にいちばん近い 30 色、場所 1 から。
recipe=504,505,505,504,504,501,501,504          # 桃・サーモン・サーモン・桃・桃・白・白・桃
textbook=502,506,506,527,516,506,506,502        # 黄・橙・橙・青・緑・橙・橙・黄（写真は図と配色が逆）
shot recipe-solid solid $recipe 0
shot recipe-card card $recipe 0
shot textbook-solid solid $textbook 90
shot figure-solid solid book 0
shot figure-card card book 0
