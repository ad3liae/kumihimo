#!/bin/sh
# Task 100: the five braids photographed on a simulator, for `gaps.py shots` and `gaps.py bright`.
#   sh Scripts/task100/shoot.sh <Kumihimo.app> <label> <ipad|iphone> <simulator UDID> [braids]
# The app has to have the comparison screen in it, which is #if DEBUG. Release code with the screen:
#   xcodebuild build ... -configuration Release 'SWIFT_ACTIVE_COMPILATION_CONDITIONS=DEBUG'
set -e
cd "$(dirname "$0")/../.."
app=$1; label=$2; device=$3; udid=$4; braids=${5:-hira maru yotsu s z}
id=com.example.Kumihimo; out=.build/task100/shots
mkdir -p "$out"
xcrun simctl install "$udid" "$app"
xcrun simctl launch "$udid" "$id" >/dev/null; sleep 6        # the first start after an install is slow
for braid in $braids; do
  for zoom in 0.65 1 1.8; do
    xcrun simctl terminate "$udid" "$id" 2>/dev/null || true
    xcrun simctl launch "$udid" "$id" --ui-testing-yatsu-kongo-solid --yatsu-kongo-recipe="$braid" --yatsu-kongo-zoom=$zoom --yatsu-kongo-colouring=book >/dev/null
    sleep 4
    xcrun simctl io "$udid" screenshot "$out/$label-$device-$braid-$zoom.png" 2>/dev/null
  done
done
