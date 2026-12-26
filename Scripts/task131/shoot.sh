#!/bin/sh
# Task 131: 内記組の絵を、アプリの比較画面から撮る（read_photos.py sheet が読む）。見本配色がレシピ本の写真の色なので、配色は1つでよい。
#   sh Scripts/task131/shoot.sh <Kumihimo.app> <simulator UDID> [出力の folder]
# 渡すのは、比較画面を入れた Release のビルド（作り方は Scripts/task104/README.md）。
# 3D は正面・裏（180°）・斜め（45°）・真横（90°）と、写真と並べる 0.65 倍。平たい紐なので、横から見たときの薄さも見る。
set -e
cd "$(dirname "$0")/../.."
app=$1; udid=$2; out=${3:-.build/task131/shots}
id=com.example.Kumihimo
mkdir -p "$out"
xcrun simctl install "$udid" "$app"
xcrun simctl launch "$udid" "$id" >/dev/null; sleep 5        # 入れた直後の最初の起動は遅い
shot() {  # 名前 solid/card 回す角 倍
  xcrun simctl terminate "$udid" "$id" 2>/dev/null || true
  xcrun simctl launch "$udid" "$id" "--ui-testing-yatsu-kongo-$2" --yatsu-kongo-recipe=naiki --yatsu-kongo-colouring=book \
    "--yatsu-kongo-roll=$3" "--yatsu-kongo-zoom=$4" >/dev/null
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
shot front solid 0 1
shot back solid 180 1
shot aslant solid 45 1
shot edge solid 90 1
shot far solid 0 0.65
shot card card 0 1
xcrun simctl terminate "$udid" "$id" 2>/dev/null || true
