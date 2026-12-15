# Task 092: 十六平源氏組を絹糸の束から組み上げる

指示書は `docs/tasks/092-hira-genji-16-from-silks.md`。製品コード（Swift）とは関係しない研究用の Python。
組み方の手順（7 手）を 16 か所の角度で書き下し、一段目（糸を丸い管）で λ の梯子と 1 段の繰り返し、二段目（絹糸の束）で
1 段の繰り返しを解いて締め、レシピ本 p.23 の写真と比べる。Task 075〜091 のスクリプトは読んで使う（書き換えない）。

## 入れ方

Task 075 の venv（`.build/task075/venv`）をそのまま使う。包みは 091 と同じ（`requirements.txt`）。
写真はレシピ本 p.23 の Kindle の画面写し（`.build/bookA-genji-photos/bookA-hira-genji-finished.png`、git の外）。
解き・ログ・絵は `.build/task092/` に出る（`runs/`、`logs/`、`peek/`）。

## 読み込み

`tubes.py` は 084 の `overin` を道から読み（`_load`）、それを通して 083・082・081・078 のものを使う。`dan_silks.py` は
089 の `periodic` を道から読み、それを通して 088・087 のものを使う。**この task のファイル名は、前の task のモジュール名と
ぶつけない**（`silks`・`measure`・`photo`・`recipe_photo` は 080〜084 が使っている。ぶつけると別のファイルを読むか、
読み込みが循環する）。

## 決めたこと（短く。詳しくは指示書の「結果」）

- **台**: 16 か所を 22.5° おきの角度に置く（`genji.py`）。1 面（奥・北）から反時計回りに 2 面（左・西）、3 面（手前・南）、
  4 面（右・東）。y が東、z が北、角度は上から見て反時計回りが正。糸 p は場所 p から始まる。
- **手**: 本の 1〜6 手を、どの糸がどこからどこへ、どの糸の上を通るかで書く。7 手目は間隔を直すだけで、糸の上を通らない。
  輪の模型（Task 078）では、k 本の上を通る糸は k か所動き、上を通られた糸は 1 か所ずつ戻る。
- **糸の太さ**: 縦（1・3 面、紺、45 本）を D、横（2・4 面、白、30 本）を √(30/45) D = 0.816 D。一段目は管どうしの接する距離を
  2 本の半径の和にする（`tubes.Mixed`）。管は λ / 5.75 まで（Task 082）。
- **両端**: 16 円の最密充填（Packomania N = 16、Task 075 の表）。糸が互いを越えずに輪へ出られるよう回して割り当てる。
- **一段目**: 084 の読み「上を通る糸は軸へ寄る」（inside）。窓 0 は 16 D から梯子で下ろす（082）。
  **窓を 1 段ずつ進める（087）のは通らなかった**（4 D の窓 1 が詰まった。ぴんと張った糸は両端の拘束が全長に伝わり、
  2 段・4 段の窓 0 では隣どうしの段が 1〜2 D 違う）。**6 段の窓 0 の真ん中の段を種にして、1 段の繰り返しとして解き**
  （`tube_repeat.py`、089 の `Relabelled` を管の太さつきに）、それを梯子で下ろす（090 の x を縮める梯子）。
  `tubes.py windows` は窓を進める作り（写して差し込む `insert` も）を残してある。
- **二段目**: 1 段を、段の置換で番号を付け替えてつなぐ繰り返しとして解く（089 の Periodic を `Relabelled` に）。
  絹糸は縦 10 本、横 7 本（指示書）。面は既定で一段目の 2 倍（1 段 96 面）、`--factor 1` で 1 段 48 面（解きが約半分の時間。
  ファイル名に `_p48` が付く）。一段目の繰り返しの λ から直接解くか、解けた λ から 090 の梯子で締める
  （`tighten --start L`、ファイル名は `silks_lam{λ}_from{L}`）。
- **渡りの向き**: 角度で数える「出会い」（084）は、平らな組で軸のそばを通る糸に向かない（角度が飛ぶ）。代わりに、2 本の糸の
  巻き数を面ごとに足していき、初めの形と比べる（`dans.pass_senses`）。逆向きに渡った組は、そこから先で 1 回ずれる。

## コマンド

| コマンド | すること |
| --- | --- |
| `.build/task075/venv/bin/python Scripts/task092/genji.py` | 手の表、段の置換、本・アプリとの突き合わせ、上を通る数、輪の模型 |
| `.build/task075/venv/bin/python Scripts/task092/tubes.py first` | 両端の割り当てと初めの形の確かめ |
| `.build/task075/venv/bin/python Scripts/task092/tubes.py ladder --to 4 --threads 3` | 窓 0 を 16 D から梯子で下ろす |
| `.build/task075/venv/bin/python Scripts/task092/tubes.py ladder --to 16 --threads 4 --dans 6` | 6 段の窓 0（繰り返しの種） |
| `.build/task075/venv/bin/python Scripts/task092/tubes.py windows --lam 4 --windows 8 --threads 3` | 1 段ずつ進める（通らなかった。残してある） |
| `.build/task075/venv/bin/python Scripts/task092/dans.py ladder\|windows\|table [--lam L] [--dans N] [--reading R] [--pictures]` | 一段目の窓を段ごとに測る（幅 ÷ 厚さ、Σℓ、輪っか、内と外、落ち着き）、絵 |
| `.build/task075/venv/bin/python Scripts/task092/tube_repeat.py solve --source .build/task092/runs/ladder_lam16_d6.npz --dan 3` | 一段目の 1 段の繰り返しを 16 D で解く |
| `.build/task075/venv/bin/python Scripts/task092/tube_repeat.py ladder --to 2 --threads 3` | それを梯子で下ろす |
| `.build/task075/venv/bin/python Scripts/task092/tube_repeat.py table [--pictures]` | 一段目の繰り返しを測る、絵 |
| `.build/task075/venv/bin/python Scripts/task092/dan_silks.py periodic --lam 4 --source .build/task092/runs/repeat_lam4.npz --threads 3` | 二段目（1 段の繰り返し）を解く |
| `.build/task075/venv/bin/python Scripts/task092/dan_silks.py tighten --start 5.75 --factor 1 --ladder 4.75,4,3.5,3,2.5 --threads 3` | 二段目を梯子で締める |
| `.build/task075/venv/bin/python Scripts/task092/dan_silks.py tighten --start-run .build/task092/runs/silks_lam3_from5.75_p48.npz --factor 1 --ladder 2.75` | 梯子の途中の段から続ける |
| `.build/task075/venv/bin/python Scripts/task092/dan_silks.py table [--pictures]` | 二段目を測る（柄の周期は写真と同じ読み）、絵 |
| `.build/task075/venv/bin/python Scripts/task092/dan_silks.py compare --run RUN.npz --one 4` | 写真と並べた `compare-photo.png` |
| `.build/task075/venv/bin/python Scripts/task092/p23_photo.py` | 写真の幅・模様の周期・紺の割合 |

## 結果を作った順

1. `tubes.py ladder --to 2`（2 段の窓 0、inside）、`tubes.py ladder --to 4 --reading outside`（8.5 D で止めた）
2. `tubes.py ladder --to 16 --dans 6`（6 段の窓 0。梯子は 5.75 D の途中で止めた）
3. `tube_repeat.py solve --source .build/task092/runs/ladder_lam16_d6.npz --dan 3`、`tube_repeat.py ladder --to 2`
4. `dan_silks.py periodic --lam 5.75 --factor 1 --source .build/task092/runs/repeat_lam5.75.npz`
5. `dan_silks.py tighten --start 5.75 --factor 1 --ladder 4.75,4,3.5,3,2.5`、続けて上の `--start-run ... --ladder 2.75`
6. `dan_silks.py table`、`dan_silks.py compare --run .build/task092/runs/silks_lam2.5_from5.75_p48.npz --one 2.5`、`p23_photo.py`

## ファイル

| ファイル | 中身 |
| --- | --- |
| `genji.py` | 台と手、段の置換、本・アプリとの突き合わせ、輪の模型 |
| `tubes.py` | 一段目（管）：両端、初めの形、梯子、窓 |
| `tube_repeat.py` | 一段目（管）の 1 段の繰り返しと、その梯子 |
| `dans.py` | 一段目を段ごとに測る、見える面の色、柄の周期（写真と同じ読み）、絵 |
| `dan_silks.py` | 二段目（絹糸）：1 段の繰り返し、梯子、測る、絵 |
| `p23_photo.py` | レシピ本 p.23 の写真を測る、比べる絵 |
| `requirements.txt` | 包みの版 |
