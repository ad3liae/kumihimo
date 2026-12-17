# Task 113: 八つ金剛返し組をアプリに載せる

指示書と結果は `docs/tasks/113-app-yatsu-kongo-gaeshi.md`。形は Task 112 の書き出し（`Scripts/task112/export/`）のままで、解き直していない。
ここにあるのは、色選び、重さの測り、写真と並べる道具。Python は Task 075 の venv（`.build/task075/venv`）。
追補1 で、描き方を替えた前後を比べる道具（`every_braid.sh`・`differ.py`）を足した。頁の画像の取り出し方は `Scripts/task112/README.md`。絵と録画はどれも git の外に出る（本の写真が入るため）。

`P=.build/task075/venv/bin/python` として、リポジトリの根から。

| コマンド | すること |
| --- | --- |
| `$P Scripts/task113/choose_colouring.py` | 教科書 p.38「組みはじめ」の図の糸の色を測り、30色からいちばん近い色を選ぶ。頁の頭の写真の糸も測って比べる |
| `sh Scripts/task113/weigh.sh <UDID> <巡> [組み…]` | `footprint` と、起こしてから絵が出るまで。既定は八つ金剛 S と返し組を交互に |
| `sh Scripts/task104/frames.sh <UDID> <巡> s gaeshi` | コマ数を、組みを交互に何巡も |
| `sh Scripts/task113/shoot.sh <Kumihimo.app> <UDID>` | 返し組の3Dとカードを、写真の色と見本配色で撮る（`.build/task113/shots/`）。追補1 から見本配色が写真の色（503・505）になったので、図の色（504・505）も並べて撮る |
| `sh Scripts/task113/every_braid.sh <Kumihimo.app> <UDID> <folder> [組み…]` | 追補1。9つの組みの3D（正面と 30° 回した所）とカードを、糸を1本ずつ別の色にして撮る。時計を 9:41 に止める |
| `$P Scripts/task113/differ.py <前の folder> <後の folder>` | 追補1。`every_braid.sh` で撮った前と後を、画素ごとに比べる（違う画素の数と、いちばん大きな差） |
| `$P Scripts/task113/beside.py` | 教科書 p.38 の写真と並べる（`.build/task113/peek/textbook.png`） |

渡すのは、比較画面を入れた Release のビルド（作り方は `Scripts/task104/README.md`）。`weigh.sh` は、それを先に機体へ入れておく。
**機体は縦にしておくこと。** 録画を読む `opened.swift` は紐が画面の横いっぱいに出る前提で、横向きの機体の録画（縦のまま残る）では「紐が出ていない」になる。
