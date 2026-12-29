#!/bin/sh
# Task 137: 十六金剛返し組の絵を、アプリの比較画面から撮る（peek.py app が読む）。
#   sh Scripts/task137/shoot137.sh <Kumihimo.app> <iPad の UDID>
# 渡すのは、比較画面を入れた Release のビルド（作り方は Scripts/task104/README.md）。Scripts/task136/shoot136.sh と同じ撮り方。
set -e
cd "$(dirname "$0")/../.."
app=$1; udid=$2
id=com.example.Kumihimo; out=.build/task137/shots
mkdir -p "$out"
xcrun simctl install "$udid" "$app"
xcrun simctl launch "$udid" "$id" >/dev/null; sleep 5        # 入れた直後の最初の起動は遅い
shot() {  # 名前 solid/card 配色 [回す角]
  file=$out/$1.png
  xcrun simctl terminate "$udid" "$id" 2>/dev/null || true
  xcrun simctl launch "$udid" "$id" "--ui-testing-yatsu-kongo-$2" --yatsu-kongo-recipe=kongo16-gaeshi "--yatsu-kongo-colouring=$3" \
    --yatsu-kongo-zoom=0.65 "--yatsu-kongo-roll=${4:-0}" >/dev/null
  for wait in 1 2 3 4 5; do                                  # 紐が出るまで、3 秒ごとに撮り直す
    sleep 3
    xcrun simctl io "$udid" screenshot "$file" 2>/dev/null
    if .build/task075/venv/bin/python -c "
import sys
from PIL import Image
im = Image.open(sys.argv[1]).convert('RGB').resize((200, 400))
px = list(im.get_flattened_data())
sys.exit(sum(max(p) - min(p) > 60 for p in px) < 400 and sum(max(p) < 210 for p in px) < 3000)" "$file"; then return; fi
  done
  echo "$1: 15 秒たっても紐が出ない"; exit 1
}
# 写真（レシピ本 p.20 の 17）は、図の置き方より対がずれた所から組みはじめてある（返し目の真ん中が金）。場所 1〜16 の色をそれに合わせたもの
photo=503,503,504,504,530,530,512,512,503,503,504,504,530,530,512,512
shot card card book
shot book solid book
for roll in 0 22.5 45 67.5 90 112.5 135 157.5; do shot "photo-$roll" solid "$photo" "$roll"; done    # 4色で半周なので、半周ぶんでよい
xcrun simctl terminate "$udid" "$id" 2>/dev/null || true
