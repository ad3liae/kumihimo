#!/bin/sh
# Task 139: 替える前と後のアプリで、組みごとに 3D（正面と 30° 回した所）とカードを撮る。
#   sh Scripts/task139/shoot139.sh <Kumihimo.app> <simulator UDID> <出し先のフォルダ> <組み…>
# 渡すのは、比較画面を入れた Release のビルド（作り方は Scripts/task104/README.md）。別の機体なら並べて走らせてよい。1枚 5 秒ほど。
set -e
app=$1; udid=$2; out=$3; shift 3
root=$(cd "$(dirname "$0")/../.." && pwd)
id=com.example.Kumihimo
mkdir -p "$out"
xcrun simctl install "$udid" "$app"
xcrun simctl status_bar "$udid" override --time 9:41 --batteryState charged --batteryLevel 100
xcrun simctl launch "$udid" "$id" >/dev/null; sleep 4        # 入れた直後の最初の起動は遅い
shot() {  # 名前 solid/card 組み 角
  file=$out/$1.png
  xcrun simctl terminate "$udid" "$id" 2>/dev/null || true
  xcrun simctl launch "$udid" "$id" "--ui-testing-yatsu-kongo-$2" "--yatsu-kongo-recipe=$3" --yatsu-kongo-colouring=book "--yatsu-kongo-roll=$4" >/dev/null
  for wait in 1 2 3 4 5 6; do                                # 紐が出るまで、2.5 秒ごとに撮り直す
    sleep 2.5
    xcrun simctl io "$udid" screenshot "$file" 2>/dev/null
    if "$root/.build/task075/venv/bin/python" -c "
import sys
from PIL import Image
im = Image.open(sys.argv[1]).convert('RGB').resize((200, 400))
px = list(im.crop((0, 40, 200, 200)).get_flattened_data())      # 時計の欄と注記を除く
sys.exit(sum(max(p) - min(p) > 60 for p in px) < 400)" "$file"; then return; fi
  done
  echo "$1: 15 秒たっても紐が出ない"; exit 1
}
for braid in "$@"; do
  shot "$braid-solid" solid "$braid" 0
  shot "$braid-solid-30" solid "$braid" 30
  shot "$braid-card" card "$braid" 0
done
xcrun simctl terminate "$udid" "$id" 2>/dev/null || true
xcrun simctl status_bar "$udid" clear
