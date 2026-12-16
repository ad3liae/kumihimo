#!/bin/sh
# Task 104: 3D を 0.65 倍で回し続けて、2 秒ごとのコマ数と、いちばん長い 1 コマ（ms）を書く。組みを交互に、何巡も。
#   sh Scripts/task104/frames.sh <simulator UDID> <巡> <組み…>       # 比較画面入りの Release を先に入れておく（weigh.sh が入れる）
# 1 行が 1 回（30 秒）。「60.0(16.7)」は 60.0 コマ/秒、最長 16.7 ms。最初の 1 つは立ち上がりを含む。
udid=$1; rounds=$2; shift 2
id=com.example.Kumihimo
for round in $(seq "$rounds"); do for braid in "$@"; do
  xcrun simctl terminate "$udid" "$id" 2>/dev/null; sleep 1
  from=$(date "+%Y-%m-%d %H:%M:%S")
  xcrun simctl launch "$udid" "$id" --ui-testing-yatsu-kongo-solid "--yatsu-kongo-recipe=$braid" --yatsu-kongo-colouring=book --yatsu-kongo-zoom=0.65 --braid-frames >/dev/null
  sleep 29
  echo "$round $braid: $(xcrun simctl spawn "$udid" log show --start "$from" --style compact --predicate 'category == "BraidFrames"' 2>/dev/null |
    sed -n 's/.*BraidFrames\] \([0-9.]*\) frames a second, longest \([0-9.]*\) ms/\1(\2)/p' | tr '\n' ' ')"
done; done
xcrun simctl terminate "$udid" "$id" 2>/dev/null || true
