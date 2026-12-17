#!/bin/sh
# Task 113: 八つ金剛 S と返し組の、起こしてから絵が出るまでと記憶の量を、交互に何巡も測る。コマ数は Scripts/task104/frames.sh で測る。
#   sh Scripts/task113/weigh.sh <simulator UDID> <巡> [組み…]       # 比較画面入りの Release を先に入れ、機体を縦にしておく（opened.swift が縦を前提にする）
# 104 の weigh.sh は 1 巡で、起こして 4 秒で録画を止める。返し組の 3D は 4 秒で出ないことがあるので、9 秒待つ。
set -e
cd "$(dirname "$0")/../.."
udid=$1; rounds=$2; shift 2
id=com.example.Kumihimo; out=.build/task113/weight
mkdir -p "$out"
[ -x "$out/opened" ] || xcrun swiftc -suppress-warnings -O -o "$out/opened" Scripts/task104/opened.swift
quit() { xcrun simctl terminate "$udid" "$id" 2>/dev/null || true; sleep 1; }
memory() { footprint -p "$1" 2>/dev/null | awk '/phys_footprint:/{a=$2 $3} /phys_footprint_peak:/{b=$2 $3} END{printf "いま %s 最多 %s", a, b}'; }
for round in $(seq "$rounds"); do for screen in solid card; do for braid in ${@:-s gaeshi}; do
  quit
  film=$out/$braid-$screen-$round.mov
  rm -f "$film"
  xcrun simctl io "$udid" recordVideo --codec h264 --force "$film" >/dev/null 2>&1 &
  recorder=$!
  sleep 2
  pid=$(xcrun simctl launch "$udid" "$id" "--ui-testing-yatsu-kongo-$screen" "--yatsu-kongo-recipe=$braid" --yatsu-kongo-colouring=book | awk '{print $2}')
  sleep 9
  used=$(memory "$pid")
  kill -INT $recorder; wait $recorder 2>/dev/null || true
  echo "$round $braid $screen: $used、$("$out/opened" "$film")"
done; done; done
quit
