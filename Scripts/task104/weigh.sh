#!/bin/sh
# Task 104: 十六金剛ねじり組の重さを、平源氏組と同じ操作で測って並べる。
#   sh Scripts/task104/weigh.sh <Kumihimo.app> <simulator UDID> [組み…]
# 渡すのは、比較画面を入れた Release のビルド（Scripts/task100/shoot.sh と同じ作り方）。
# 組みごとに: 3D を 1 倍・0.65 倍で回し続けて 12 秒（コマ数と `footprint`）、カードを 1 枚（`footprint`）、
# それに 3D とカードを、止めた所から起こして絵が出るまで（画面の録画を opened.swift が読む）。3 回ずつ。
set -e
cd "$(dirname "$0")/../.."
app=$1; udid=$2; shift 2
id=com.example.Kumihimo; out=${OUT:-.build/task104}/weight      # OUT: 別の Task が測るとき、104 の記録に重ねない
mkdir -p "$out"
xcrun swiftc -O -o "$out/opened" Scripts/task104/opened.swift
xcrun simctl install "$udid" "$app"
xcrun simctl launch "$udid" "$id" >/dev/null; sleep 6        # 入れた直後の最初の起動は遅い
start() { xcrun simctl launch "$udid" "$id" "--ui-testing-yatsu-kongo-$1" "--yatsu-kongo-recipe=$2" --yatsu-kongo-colouring=book "--yatsu-kongo-zoom=$3" $4; }
quit() { xcrun simctl terminate "$udid" "$id" 2>/dev/null || true; sleep 1; }
memory() { footprint -p "$1" 2>/dev/null | awk '/phys_footprint:/{a=$2 $3} /phys_footprint_peak:/{b=$2 $3} END{printf "いま %s 最多 %s\n", a, b}'; }
for braid in ${@:-hira nejiri-z nejiri-s}; do
  for zoom in 1 0.65; do
    quit
    from=$(date "+%Y-%m-%d %H:%M:%S")
    pid=$(start solid "$braid" $zoom --braid-frames | awk '{print $2}')
    sleep 13
    echo "$braid 3D ${zoom}倍: $(memory "$pid")"
    xcrun simctl spawn "$udid" log show --start "$from" --style compact --predicate 'category == "BraidFrames"' 2>/dev/null | sed -n 's/.*BraidFrames\] /    /p'
  done
  quit
  pid=$(start card "$braid" 1 | awk '{print $2}')
  sleep 5
  echo "$braid カード: $(memory "$pid")"
  for screen in solid card; do
    for time in 1 2 3; do
      quit
      film=$out/$braid-$screen-$time.mov
      rm -f "$film"
      xcrun simctl io "$udid" recordVideo --codec h264 --force "$film" 2>/dev/null &
      recorder=$!
      sleep 2
      start $screen "$braid" 1 >/dev/null
      sleep 4
      kill -INT $recorder; wait $recorder 2>/dev/null || true
      echo "$braid $screen $time 回目: $("$out/opened" "$film")"
    done
  done
done
quit
