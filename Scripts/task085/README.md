# Task 085: 八つ金剛組を内側の読みで詰め、絹糸まで解く

指示書は `docs/tasks/085-yatsu-kongo-inside-tight.md`。製品コード（Swift）とは関係しない研究用の Python。
Task 084 の `inside`（ディスクの上を通った糸は組みの内側に入る）、ψ = 0°、右端の φ 自由の一段目を、
λ = 4 D から梯子で 1.5 D まで下ろし、二段目（絹糸）まで解く。Task 075〜084 のスクリプトは読んで使う（書き換えない）。

## 入れ方

Task 075 の venv（`.build/task075/venv`）をそのまま使う。包みは 084 と同じ（`requirements.txt`）。
比べる写真は Task 084 が出したもの（`.build/task084/recipe/p8-7S-lying.png`。無ければ
`Scripts/task084/recipe_photo.py` を走らせる）。

## 読み込み

`tight.py` は 084 の `overin` を、その名前で、ファイルの場所を指して読む（`_load`。同じ名前が別のファイルで既に読まれていたら止まる）。
`overin` は 083 の `freeturn` を、`freeturn` は 082・081 のモジュールを、同じやり方で読む。
`table_tight.py` は `tight` を先に読み、そのあとで 084 の `table_overin` を読む（`table_overin` の `import overin` は、
`tight` が読んだものを受け取る。違うものなら止まる）。このフォルダのモジュール名（`tight`・`table_tight`）は、どれとも重ならない。

## 決めたこと（短く。詳しくは指示書の「結果」）

- **読みは `inside` だけ、ψ = 0°**（084 の選んだ枠）。それ以外の解き方は 083・084 のまま。
- **キャッシュはこの task のもの**（`overin.BUILD` を `.build/task085` に向ける）。084 の 8S の段（16〜4 D）を一度だけ写して（`tight.seed`）、
  その続きから下ろす。084 のファイルは変えない。
- **梯子の刻み**: 082 の梯子（16 … 2 D）に 1.75・1.5 D を足した（`tight.TIGHT`。前の段の 0.875・0.857 倍で、082 の刻み 0.8〜0.875 倍の中）。
  このプロセスのあいだだけ 083 のモジュールに足す（`freeturn.LADDER`）。
- **段の止め方**: めり込みが管の 1e-3 を超えて残った段で止める（084 の検査の値）。45 分で打ち切られたときも止まる。
- **二段目**は 083 の `freeturn.load`（082 の二段目、1手 8 面、絹糸を管の太さから 1.1 倍ずつ太らせる、45 分）。N ごとに一段目から解く。
- **表**（`table_tight.py`）: 一段目は 084 の `table_overin.row` を λ ごとに。二段目は 083 の `table_free.row` に、
  読みを `inside` にした交差の検査（084 の `meeting_orders`・`crossing_orders` を、一段目の管と二段目の糸の重心に）を足す。
  083 の交差の検査（078 の読み、上＝外）は使わない。

## コマンド

| コマンド | すること |
| --- | --- |
| `.build/task075/venv/bin/python Scripts/task085/tight.py seed` | 084 の段を写すだけ |
| `.build/task075/venv/bin/python Scripts/task085/tight.py list --jobs 2 --threads 2 --list one:8S:1.5,one:8Z:4` | 一段目の梯子（8S は 1.5 D まで、8Z は 16 D から 4 D まで） |
| `.build/task075/venv/bin/python Scripts/task085/tight.py list --jobs 1 --threads 2 --list two:8S:3:3` | 二段目（N = 3、λ = 3 D） |
| `.build/task075/venv/bin/python Scripts/task085/table_tight.py [--no-band] [--no-pictures]` | 表、検査、`.build/task085/peek/compare-photo.png`（解かない） |

**解き方を変えたら `.build/task085/cache/` を消すこと。**ファイル名は 083 と同じ決め方。

## ファイル

- `tight.py` — 084・083 の読み込み、キャッシュの向け先と写し、梯子の延長と止め方、解き（ジョブ）、コマンド。
- `table_tight.py` — 表、検査、写真と並べた絵。

## 結果の要点（2026-12-14。詳しくは指示書の「結果」）

- 一段目は 1.5 D まで組めた（指示書の下限）。2.5 D から輪っかが戻る（2〜1.5 D で 3 本あたり）。8Z は 2.5 D を除いて 8S の鏡。
- 帯は 2 D で +53.0°（写真 +54.5°、8Z −51.5° / 写真 −51.0°）、比は 1.5 D で 0.826（写真 0.403）。1つの λ で両方は合わない。
  一段目の比は λ / (0.54 λ + D) で、管を D の太さで描くことで決まる。
- 二段目は N = 3・10 を 1.5・3 D で解き、4本とも 45 分で時間切れ。足した N = 3、4 D も全体の太さで詰まった（途中で止めた）。
  N = 10、3 D だけは詰まらずに進んでいた（0.694 d_f まで）。
