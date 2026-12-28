#!/bin/sh
# Task 136: 丸唐組（と、並べる平唐組）の絵を、アプリの比較画面から撮る（look136.py app・pair が読む）。
#   sh Scripts/task136/shoot136.sh <Kumihimo.app> <iPad の UDID>
# 渡すのは、比較画面を入れた Release のビルド（作り方は Scripts/task104/README.md）。Scripts/task135/shoot.sh と同じ撮り方。
set -e
cd "$(dirname "$0")/../.."
app=$1; udid=$2
id=com.example.Kumihimo; out=.build/task136/shots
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
# 場所 1〜16 の色。a（レシピ本 p.66）は、どの面も左の2本が 105 黄、右の2本が 120 黄緑。1面は場所 15・16・1・2、次の面は 3〜6。
y=503; g=516
a=$g,$g,$y,$y,$g,$g,$y,$y,$g,$g,$y,$y,$g,$g,$y,$y
shot card card kara16-maru book
shot b solid kara16-maru book
shot b-behind solid kara16-maru book 180
shot a solid kara16-maru "$a"
shot flat-b solid kara16-hira book
xcrun simctl terminate "$udid" "$id" 2>/dev/null || true
