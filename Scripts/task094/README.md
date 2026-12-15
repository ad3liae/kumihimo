# Task 094: 十六丸源氏組を絹糸の束から組み上げる

指示書は `docs/tasks/094-maru-genji-16-from-silks.md`。製品コード（Swift）とは関係しない研究用の Python。
解き方は Task 092（平源氏）のものをそのまま使い、手の表・糸の太さ・絹糸の敷き方・測り方だけをここに置く。
Task 075〜093 のスクリプトは読んで使う（書き換えない）。

## 入れ方

Task 075 の venv（`.build/task075/venv`）をそのまま使う。包みは 092 と同じ（`requirements.txt`）。
写真（git の外）: a はレシピ本 p.23 の Kindle の画面写し（`.build/bookA-genji-photos/bookA-maru-genji-finished.png`）、
b は同じ頁の JPEG（`pdfimages -j -f 25 -l 25` でレシピ本の PDF から取り出し、`.build/task094/pages/p23-000.jpg` に置く）。
解き・ログ・絵は `.build/task094/` に出る（`runs/`、`logs/`、`peek/`）。

## 092 の使い方（`maru_kit.py`）

092 の `tubes`・`dans`・`tube_repeat`・`dan_silks` は、組みを `genji` という名のモジュールから受け取る。`maru_kit` は
`maru_genji` をその名で先に読み込ませ、この task の数（1 手 12 面で 1 段 48 面、どの糸も同じ太さ、N = 10、出す先）を入れてから
092 のものを読む。**092 のファイルは変えない。** 092 のものと同じプロセスで 092 自身の組みを解くことはできない。

## 決めたこと（短く。詳しくは指示書の「結果」）

- **台**: 092 と同じ 16 か所（22.5° おき、1 面＝奥・北から反時計回り）。
- **手**: 4 手。1 手で左右の手が 1 本ずつ動かす（`maru_genji.HANDS`）。レシピ本 p.73 の手 5 は間隔を直すだけ。
- **上下の読み**: 084 の読み「上を通る糸は軸へ寄る」（inside）。逆（outside）は確かめのためだけに解いた。
- **一段目**: 6 段の窓（両端は 16 円の最密充填）の真ん中の段を種に、1 段の繰り返しとして解き、16 D から梯子で下ろす（092 と同じ）。
- **二段目の敷き方は 092 と違う**（`maru_silks.py`）。092（078 の `lay_on_paths`）は束の断面を「軸から外へ向かう向き」に合わせて
  回す。丸源氏の糸は軸のすぐそばを通って向かいの面へ渡るので、そこで断面が半回転し、同じ糸の絹糸どうしが重なる
  （最も深い所で 0.997 d_f。1 回目の解きのあとも 0.92 で、止めた）。ここでは**断面を糸の道に沿ってねじらずに運ぶ**。
  4 段で糸が元の場所に戻るときに残るずれ（16〜24°）だけを、4 段に均して戻す。
- **二段目の梯子**: 092 と同じ（090）。面は 1 段 48（`--factor 1`）。
- **写真 a は紐の「角」（となり合う 2 面の境い目）を見ている。** 配色 a では、1 つの面の V の左右の腕は 2 段ずれた色になり、
  同じ色の V は角にできる。だから a は 4 つの角から読む（`maru_report.vees`）。
- **写真との比べ**: 紐の回り具合は写真から分からないので、軸のまわり 5° おきに見て、写真の色の並びに一番近い向きを採り、
  写真と同じ手順（`maru_photo.read_a`・`read_b`）で絵を読む。
- **絵の光**: 093 の斜めの光（`maru_report.shade`）。光は紐にだけ掛ける（背景の色で外形の幅を読むため）。

## コマンド

| コマンド | すること |
| --- | --- |
| `.build/task075/venv/bin/python Scripts/task094/maru_genji.py` | 手の表、段の置換、教科書・アプリ・book C との突き合わせ |
| `.build/task075/venv/bin/python Scripts/task094/maru_photo.py` | 写真 a・b を測る |
| `.build/task075/venv/bin/python Scripts/task094/maru_kit.py tubes ladder --to 8.5 [--reading outside]` | 2 段の窓（上下の読みの比べ） |
| `.build/task075/venv/bin/python Scripts/task094/maru_kit.py tubes ladder --to 16 --dans 6` | 6 段の窓（繰り返しの種） |
| `.build/task075/venv/bin/python Scripts/task094/maru_kit.py repeat solve --source .build/task094/runs/ladder_lam16_d6.npz --dan 3` | 一段目の 1 段の繰り返し |
| `.build/task075/venv/bin/python Scripts/task094/maru_kit.py repeat ladder --to 5.75` | それを梯子で下ろす |
| `.build/task075/venv/bin/python Scripts/task094/maru_silks.py lay` | 絹糸を敷いた初めの形の確かめ |
| `.build/task075/venv/bin/python Scripts/task094/maru_silks.py solve --lam 5.75 --threads 4` | 二段目の 1 回目の解き |
| `.build/task075/venv/bin/python Scripts/task094/maru_kit.py silks tighten --start 5.75 --factor 1 --ladder 4.75,4,...` | 二段目を梯子で締める |
| `.build/task075/venv/bin/python Scripts/task094/maru_report.py readings [--pictures]` | 上下の読み 2 つで、面に何が見えるか、絵 |
| `.build/task075/venv/bin/python Scripts/task094/maru_report.py tubes [--pictures 5.75]` | 一段目の表、絵 |
| `.build/task075/venv/bin/python Scripts/task094/maru_report.py silks [--pictures]` | 二段目の表、絵 |
| `.build/task075/venv/bin/python Scripts/task094/maru_report.py compare --a LAM,LAM --b LAM,LAM` | 写真と並べた `compare-photo-a.png`・`compare-photo-b.png` |
| `.build/task075/venv/bin/python Scripts/task094/maru_kit.py ring tubes\|repeat ...` | 対照: 078 の `ring_radius` の誤り（一番広い間隔で割る）を直した初めの形から解く（`runs-ring/`） |

## 結果を作った順

1. `maru_kit.py tubes ladder --to 8.5`、同じく `--reading outside`、`maru_kit.py tubes ladder --to 16 --dans 6`
2. `maru_kit.py repeat solve --source .build/task094/runs/ladder_lam16_d6.npz --dan 3`、`maru_kit.py repeat ladder --to 5.75`
3. 対照: 2 と同じものを `maru_kit.py ring ...` で
4. `maru_silks.py solve --lam 5.75`、`maru_kit.py silks tighten --start 5.75 --factor 1 --ladder 4.75,4,3.5,3,2.75,2.5,2.25,2`
   （2.5 D から直接の 2.25 D は 45 分で止まった）
5. `maru_kit.py silks tighten --start-run .build/task094/runs/silks_lam2.5_from5.75_p48.npz --factor 1 --ladder 2.4,2.3`、
   同じく 2.75 D から `--ladder 2.6`、2.3 D から `--ladder 2.25`
6. `maru_report.py readings --pictures`、`tubes --pictures 5.75`、`silks --pictures`、`compare --a 2.5,2.4,2.3 --b 2.75,2.6,2.5`

## ファイル

| ファイル | 中身 |
| --- | --- |
| `maru_genji.py` | 台と手、段の置換、配色、本・アプリとの突き合わせ（092 の `genji` と同じ名前を持つ） |
| `maru_kit.py` | 092 の一段目・二段目を丸源氏で動かす |
| `maru_silks.py` | 絹糸を束をねじらずに敷く、二段目の 1 回目の解き |
| `maru_photo.py` | レシピ本 p.23 の写真 a・b の測り方（解きの絵にも同じものを使う） |
| `maru_report.py` | 一段目・二段目の表、絵、写真との比べ |
| `requirements.txt` | 包みの版 |
