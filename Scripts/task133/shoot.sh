#!/bin/sh
# Task 133: 鎖つなぎ組と八つ土筆組の絵を、アプリの比較画面から撮る（read_photos.py app が読む）。
#   sh Scripts/task133/shoot.sh <Kumihimo.app> <simulator UDID>
# 渡すのは、比較画面を入れた Release のビルド（作り方は Scripts/task104/README.md）。
# **機体は iPad を渡す。**iPhone の画面には紐が幅の 4.4 倍しか写らず、段の周期を読むのに足りない（iPad は約 6.7 倍）。
set -e
cd "$(dirname "$0")/../.."
app=$1; udid=$2
id=com.example.Kumihimo
xcrun simctl install "$udid" "$app"
xcrun simctl launch "$udid" "$id" >/dev/null; sleep 5        # 入れた直後の最初の起動は遅い
shot() {  # 置き場 名前 solid/card 組み 配色 [回す角]
  mkdir -p ".build/task133/$1/shots"
  file=.build/task133/$1/shots/$2.png
  xcrun simctl terminate "$udid" "$id" 2>/dev/null || true
  xcrun simctl launch "$udid" "$id" "--ui-testing-yatsu-kongo-$3" "--yatsu-kongo-recipe=$4" "--yatsu-kongo-colouring=$5" \
    --yatsu-kongo-zoom=0.65 "--yatsu-kongo-roll=${6:-0}" >/dev/null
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
  echo "$2: 15 秒たっても紐が出ない"; exit 1
}
# 教科書の頭の写真は、組みはじめの図と同じ2色（桃・青緑）なので、見本配色のまま撮る。
# レシピ本の写真（鎖つなぎ）は、糸の色にいちばん近い 30 色で、場所 1 から 129・101・129・131 の順に2度（101 → 501、129 → 522、131 → 504）。
# 写真は正面（1面）から 21° 回った所から写っている（read_photos.py の SHOTS の front）。
shot kusari r solid kusari 522,501,522,504,522,501,522,504 -21
shot kusari t solid kusari book
shot kusari card card kusari book
shot tsukushi t solid tsukushi book
shot tsukushi card card tsukushi book
xcrun simctl terminate "$udid" "$id" 2>/dev/null || true
