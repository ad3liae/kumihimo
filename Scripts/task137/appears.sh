#!/bin/sh
# Task 137 追補2: 3D が出る瞬間を録って、紐が一部だけ先に見えるコマが無いかを読む（appears.swift）。
#   sh Scripts/task137/appears.sh <simulator UDID> <巡> <組み…>       # 比較画面入りの Release を先に入れておく
# 1回 9 秒。録画は .build/task137/appears/（git の外）。
cd "$(dirname "$0")/../.."
udid=$1; rounds=$2; shift 2
id=com.example.Kumihimo; out=.build/task137/appears
mkdir -p "$out"
[ "$out/appears" -nt Scripts/task137/appears.swift ] || xcrun swiftc -suppress-warnings -O -o "$out/appears" Scripts/task137/appears.swift
for round in $(seq "$rounds"); do for braid in "$@"; do
  xcrun simctl terminate "$udid" "$id" 2>/dev/null
  film=$out/$braid-$round.mov; rm -f "$film"
  xcrun simctl io "$udid" recordVideo --codec h264 --force "$film" >/dev/null 2>&1 &
  recorder=$!
  sleep 1.5
  xcrun simctl launch "$udid" "$id" --ui-testing-yatsu-kongo-solid "--yatsu-kongo-recipe=$braid" --yatsu-kongo-colouring=each >/dev/null
  sleep 6
  kill -INT $recorder; wait $recorder 2>/dev/null
  echo "$round $braid: $("$out/appears" "$film")"
done; done
xcrun simctl terminate "$udid" "$id" 2>/dev/null
