#!/bin/sh
# Task 134: 変わり唐八つ組の絵を、アプリの比較画面から撮る（read_photos.py app と both が読む）。唐八つ組も同じ条件で撮る。
#   sh Scripts/task134/shoot.sh <Kumihimo.app> <simulator UDID>
# 渡すのは、比較画面を入れた Release のビルド（作り方は Scripts/task104/README.md）。
# 機体は iPad を渡す（iPhone の画面には、段の周期を読むだけの長さが写らない。task133/shoot.sh と同じ）。
set -e
cd "$(dirname "$0")/../.."
app=$1; udid=$2
id=com.example.Kumihimo; out=.build/task134/shots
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
# 場所 1〜8 の色。見本配色のほかは p.63 の配色の例 2 つ: 20・21（場所 5・6）だけ違う色、向こう側（4・5・12・29 ＝ 場所 1・2・3・8）と手前。
tail=511,511,511,511,501,501,511,511
halves=508,508,508,511,511,511,511,508
for braid in kawari kara; do
  shot $braid-card card $braid book
  for side in front:0 behind:180; do
    shot $braid-figure-${side%:*} solid $braid book ${side#*:}
    shot $braid-tail-${side%:*} solid $braid $tail ${side#*:}
    shot $braid-halves-${side%:*} solid $braid $halves ${side#*:}
  done
done
xcrun simctl terminate "$udid" "$id" 2>/dev/null || true
