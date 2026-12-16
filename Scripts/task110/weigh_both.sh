#!/bin/sh
# Task 110: 十六金剛ねじり組の、前の形（w = 1）と今の形（w = 0.5）の重さを、Task 104 の道具で交互に測る（20 分）。
#   sh Scripts/task110/weigh_both.sh <前の Kumihimo.app> <今の Kumihimo.app> <simulator UDID> > 記録.txt
# 渡すのは比較画面を入れた Release のビルド（Scripts/task104/README.md）。録画は .build/task110/（git の外）。
# 測る間は、ほかのビルドや機体を動かさない。
cd "$(dirname "$0")/../.."
old=$1; new=$2; udid=$3; id=com.example.Kumihimo
export OUT=.build/task110; mkdir -p $OUT
put() { xcrun simctl install "$udid" "$1"; xcrun simctl launch "$udid" $id >/dev/null; sleep 6; }
uptime
echo "== weigh, new"; sh Scripts/task104/weigh.sh "$new" "$udid" hira nejiri-z nejiri-s; rm -rf $OUT/weight-new; mv $OUT/weight $OUT/weight-new
echo "== weigh, old"; sh Scripts/task104/weigh.sh "$old" "$udid" nejiri-z; rm -rf $OUT/weight-old; mv $OUT/weight $OUT/weight-old
for turn in 1 2 3; do
  put "$new"; echo "== frames, new, $turn"; sh Scripts/task104/frames.sh "$udid" 2 hira nejiri-z nejiri-s
  put "$old"; echo "== frames, old, $turn"; sh Scripts/task104/frames.sh "$udid" 2 nejiri-z
done
xcrun simctl install "$udid" "$new"
uptime
