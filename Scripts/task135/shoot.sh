#!/bin/sh
# Task 135: 平唐組の絵を、アプリの比較画面から撮る（read_photos.py app が読む）。
#   sh Scripts/task135/shoot.sh <Kumihimo.app> <simulator UDID>
# 渡すのは、比較画面を入れた Release のビルド（作り方は Scripts/task104/README.md）。
# 機体は iPad を渡す（iPhone の画面には、段の周期を読むだけの長さが写らない。task133/shoot.sh と同じ）。
set -e
cd "$(dirname "$0")/../.."
app=$1; udid=$2
id=com.example.Kumihimo; out=.build/task135/hira/shots
mkdir -p "$out"
xcrun simctl install "$udid" "$app"
xcrun simctl launch "$udid" "$id" >/dev/null; sleep 5        # 入れた直後の最初の起動は遅い
shot() {  # 名前 solid/card 組み 配色 [回す角]
  file=$out/$1.png
  xcrun simctl terminate "$udid" "$id" 2>/dev/null || true
  xcrun simctl launch "$udid" "$id" "--ui-testing-yatsu-kongo-$2" "--yatsu-kongo-recipe=$3" "--yatsu-kongo-colouring=$4" \
    --yatsu-kongo-zoom=0.65 "--yatsu-kongo-roll=${5:-0}" >/dev/null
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
# 場所 1〜16 の色。見本配色（レシピ本の b）のほかは a（1面の4本 158・132・132・120、残り12本 105。1面は場所 15・16・1・2）。
a=503,503,503,503,503,503,530,505,505,512,503,503,503,503,503,503
for braid in kara16-hira; do
  shot card card $braid book
  shot b solid $braid book
  shot b-behind solid $braid book 180
  shot a solid $braid $a
done
xcrun simctl terminate "$udid" "$id" 2>/dev/null || true
