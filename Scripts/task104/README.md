# Task 104: 十六金剛ねじり組（Z・S）をアプリに載せる

指示書と結果は `docs/tasks/104-app-jyuroku-kongo-nejiri.md`。Z の形は Task 103 の書き出し（`Scripts/task103/export/`）のままで、解き直していない。
ここにあるのは、S の鏡を書く道具とその書き出し、色選び、重さの測り、写真と並べる道具。
Python は Task 075 の venv（`.build/task075/venv`）。写真と頁の画像の取り出し方は `Scripts/task103/README.md`。絵と録画はどれも git の外に出る（本の写真が入るため）。

`export/jyuroku-kongo-nejiri-s-16.json`・`.f32` は、Task 103 の解（w = 1）の鏡で、**Task 110 までアプリの S の正本だった。** いまの正本は `Scripts/task110/export/`（w = 0.5 の解）で、ここのものは写さない。

`P=.build/task075/venv/bin/python` として、リポジトリの根から。

| コマンド | すること |
| --- | --- |
| `$P Scripts/task104/mirror.py`、`mirror.py check` | Z の書き出しから S を書く（y の符号を返し、番号 n を 3 − n にし、ねじを逆に）。`check` は2つの教科書の表と、点・継ぎ目・絹糸の隙間を確かめる |
| `$P Scripts/task104/choose_colouring.py` | 教科書 p.88・p.89「組みはじめ」の図の糸の色を測り、30色からいちばん近い色を選ぶ |
| `sh Scripts/task104/weigh.sh <Kumihimo.app> <UDID> [組み…]` | コマ数、`footprint`、起こしてから絵が出るまで。既定は平源氏・Z・S |
| `sh Scripts/task104/frames.sh <UDID> <巡> <組み…>` | コマ数だけを、組みを交互に何巡も |
| `sh Scripts/task104/shoot.sh <Kumihimo.app> <UDID>` | 3Dとカードを、写真に近い色と見本配色で撮る（`.build/task104/shots/`） |
| `$P Scripts/task104/beside.py` | 2冊の写真3枚と並べる（`.build/task104/peek/textbook-z.png`、`textbook-s.png`、`recipe.png`） |

`weigh.sh` と `shoot.sh` に渡すのは、比較画面（`#if DEBUG`）を入れた Release のビルド:

```
xcodebuild build -scheme Kumihimo -project Kumihimo.xcodeproj -configuration Release -destination 'generic/platform=iOS Simulator' \
  -derivedDataPath .build/dd-release-compare ARCHS=arm64 'SWIFT_ACTIVE_COMPILATION_CONDITIONS=DEBUG' -quiet
```

`opened.swift` は `weigh.sh` がその場で組み立てる。画面の録画から「アプリの画面が出てから、紐の帯が出てそのまま残るまで」を読む。
コマ数を測る間は、ほかのビルドや機体を動かさない（立ち上がりのあとに 1 コマだけ 50〜120 ms 止まることがあり、どの組みにも出る）。
