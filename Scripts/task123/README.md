# Task 123: 江戸八つ組を絹糸から解いて、アプリに載せる

指示書と結果は `docs/tasks/123-edo-yatsu-from-silks.md`。段階1（研究）の Python と、段階2の色選び。

**決まりは Task 095〜112 のまま**（絹糸 10 本、曲げ無し、張力は全部 1、重なり無しで長さの和が最小、台の上で上を通る糸は内側、束はねじる・ねじらないの短い方）。
接触と巻き数の数え方は Task 105 の直したもの。**区間は 1 段**（教科書の10手。1段で全部の糸が組みはじめのスリットに戻る）。

| ファイル | すること |
| --- | --- |
| `hands.py` | 教科書 p.64–65 の10手を符号にする。置き換え、上を通る糸、色の戻り、レシピ本 p.48 の順と同じ紐か。初めの形 |
| `one.py` | 一段目（糸 1 本 ＝ 太さ D の管）。ねじの角は自由か 0、区間は 1 段か 2 段 |
| `two.py` | 二段目（1 糸に絹糸 10 本）。梯子、1 段だけ、広げて・詰めて戻す、節点の間隔をそろえる、表 |
| `shape.py` | 形を測る（2・4・8 倍の波、角 ÷ 辺、横から見た幅、2 本のらせん）。角八つ（101）・八つ金剛 S（097）の書き出しも同じ物差しで |
| `look.py` | 2 冊の写真と、解を写真と同じ配色・斜めの光で描いた絵を、同じ読み方で読む。並べた絵 |
| `out.py` | Task 097 の形式で `export/` に書く（git に入れる）。097 の検査 |
| `choose_colouring.py` | 段階2。教科書 p.64 の組みはじめの図の糸の色を測り、30 色から選ぶ |
| `film_frames.swift` | 追補1。画面の録画から、決まった時刻ごとのコマを書き出す |
| `sheet.py` | 追補1。取り出したコマを、時刻を添えて1枚に並べる |

## 作り直す順

`P=.build/task075/venv/bin/python` として、リポジトリの根から。解きは `.build/task123/runs/`、記録は `.build/task123/logs/`、絵は `.build/task123/peek/`（どれも git の外）。

| コマンド | すること | 時間（M1） |
| --- | --- | --- |
| 頁を画像にする（`docs/sources.md` の「頁を画像にするとき」）: 教科書 p.64・p.65 を 600 dpi で `.build/task123/photo/t-000.jpg`・`t-001.jpg`、その頭の写真の切り抜きを `t64-braid.png`。レシピ本 p.4 の 3 の拡大（作者の Kindle）を `r04-enlarged-braid.png`、p.48 を `r50-000.jpg` | 写真（git に入れない） | — |
| `$P Scripts/task123/hands.py` | 手順の表と照らし合わせ | 数秒 |
| `$P Scripts/task123/one.py ladder …`（`--dans 1\|2`、`--turn free\|zero`） | 管の梯子 5 D → 1 D | 合わせて数分 |
| `$P Scripts/task123/two.py ladder least`、`ladder own` | 絹糸の梯子 5 → 1.25 D（5 D の管の芯から） | 2 本並べて 25 分 |
| `$P Scripts/task123/look.py photos`、`solves` | 写真の読みと、解の読み（λ を写真へ合わせる） | 10 秒、5 分 |
| `$P Scripts/task123/two.py rung least 2.75 2.6 --turn zero`、`rung own 2.75 2.6 --turn zero` | 写真（レシピ本）に合う 2.6 D | 各 20 秒 |
| `$P Scripts/task123/two.py rung least 2.6 2.6 --turn free --frm silks_least_zero_lam2.6 --tag least_free` | ねじの角を自由に | 30 秒 |
| `$P Scripts/task123/two.py back loose --by 1.25 --frm silks_least_zero_lam2.6`、`back tight --by 0.9 …` | 広げて戻す、詰めて戻す | 各 1.5 分 |
| `$P Scripts/task123/two.py respace --frm <名> --step 0.45`（2.6 D の 5 つ） | 比べる解の節点の間隔をそろえる | 各 40 秒 |
| `$P Scripts/task123/two.py table`、`one.py table` | 絹糸の表、管の表 | 1 分 |
| `$P Scripts/task123/shape.py` | 形の表（全部の解と 2 つの書き出し） | 2 分 |
| `$P Scripts/task123/look.py beside silks_least_zero_lam2.6` | 写真と並べた絵（`.build/task123/peek/beside-…png`） | 30 秒 |
| `$P Scripts/task123/out.py`、`out.py check` | 書き出しと検査 | 数秒、1 分 |
| 比較画面入りの Release を iPad (A16) に入れ（`Scripts/task104/README.md`）、`simctl launch … --ui-testing-yatsu-kongo-card\|solid --yatsu-kongo-recipe=edo --yatsu-kongo-colouring=book --yatsu-kongo-zoom=1\|0.65` を `simctl io … screenshot` で `.build/task123/shots/book-card.png`・`book-solid.png`（0.65 倍）・`book-solid-1.png`（1 倍）に撮る | アプリの絵 | 1 分 |
| `$P Scripts/task123/look.py app` | 写真とアプリのカード・3D を並べた絵（`.build/task123/peek/app-beside.png`） | 10 秒 |
| `$P Scripts/task123/choose_colouring.py` | 見本配色 | 数秒 |

段階2 の重さ・画素の比べは Task 113 の道具のまま（`Scripts/task113/weigh.sh <UDID> 3 s edo`、`Scripts/task104/frames.sh <UDID> 2 s edo`、`Scripts/task113/every_braid.sh` を前と後のビルドで2回と `differ.py`）。

**追補1（段の変わり目の番号）の見た目**は、組む画面で 1段目 10 / 10 まで進め、`xcrun simctl io <UDID> recordVideo --codec=h264 --force <録画.mov>` を
走らせてから1手進め、数秒後に録画を `kill -INT` で止めて、次で絵にする（絵は `.build/task123/a1/`）。iPad (A16) の横の録画は、手が 5.3〜7.7 秒にあった。

| コマンド | すること |
| --- | --- |
| `swift Scripts/task123/film_frames.swift <録画> <場所> 5.3 7.7 0.15` | 0.15 秒ごとのコマ |
| `$P Scripts/task123/sheet.py <場所> 5.3 0.15 ipad-hand10.png --turn -90 --crop 0 0.098 1 0.94` | iPad の横（録画は倒れているので立てる）。台と文 |
| `$P Scripts/task123/sheet.py <場所> 6.15 0.075 ipad-fade.png --turn -90 --crop 0 0.098 0.578 0.94 --width 380` | 番号が溶ける所の拡大（台だけ） |
| `$P Scripts/task123/sheet.py <場所> 6.0 0.15 iphone-hand10.png --crop 0 0.12 1 0.95 --width 236 --across 6` | iPhone 16 の縦 |

**採った解は `silks_least_zero_lam2.6`**（ねじらない敷き方、ねじ 0、λ 2.6 D）。`out.py` は、同じ λ のねじる敷き方より短いことを確かめてから書く。
