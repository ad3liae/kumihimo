#!/bin/sh
# Task 128: 綾杉組の絵を、アプリの比較画面から撮る（read_photos.py app が読む）。
#   sh Scripts/task128/shoot.sh <Kumihimo.app> <simulator UDID>
# 渡すのは、比較画面を入れた Release のビルド（作り方は Scripts/task104/README.md）。
set -e
cd "$(dirname "$0")/../.."
app=$1; udid=$2
id=com.example.Kumihimo; out=.build/task128/shots
mkdir -p "$out"
xcrun simctl install "$udid" "$app"
xcrun simctl launch "$udid" "$id" >/dev/null; sleep 5        # 入れた直後の最初の起動は遅い
shot() {  # 名前 solid/card 配色 回す角
  xcrun simctl terminate "$udid" "$id" 2>/dev/null || true
  xcrun simctl launch "$udid" "$id" "--ui-testing-yatsu-kongo-$2" --yatsu-kongo-recipe=ayasugi "--yatsu-kongo-colouring=$3" \
    "--yatsu-kongo-roll=$4" --yatsu-kongo-zoom=0.65 >/dev/null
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
# 写真の糸の色にいちばん近い 30 色、場所 1 から。
yabane=525,511,514,514,511,525,525,511,514,514,511,525       # p.77 左「矢絣模様」: 赤紫・紫・紺
six=515,527,510,501,501,501,503,512,516,501,501,501          # p.77 右「6色のらせん模様」
# 正面は右前の角（追補1）。そこから 45° 回すと4面の側、-45° で1面の側。p.77 左の輪に写っているのは4面（か2面）の側。
shot loop solid $yabane 45
shot arm solid $six 0
shot head solid book 0
shot face solid book -45
shot card card book 0
xcrun simctl terminate "$udid" "$id" 2>/dev/null || true
