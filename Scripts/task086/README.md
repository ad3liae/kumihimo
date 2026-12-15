# Task 086: 八つ金剛組の写真との比を測り直し、絹糸を 1 本だけ長く解く

指示書は `docs/tasks/086-yatsu-kongo-photo-ratio-and-silks.md`。製品コード（Swift）とは関係しない研究用の Python。
Task 085 の一段目（inside、ψ = 0°、φ 自由）を、Task 031 が写真で測ったのと同じ量（**色の縦周期 ÷ 幅**）で測り直し（1.）、
写真に最も近い λ で N = 10 の二段目を1本だけ、上限 120 分で解く（2.）。Task 031・075〜085 のスクリプトは読んで使う（書き換えない）。

## 入れ方

Task 075 の venv（`.build/task075/venv`）をそのまま使う。包みは 085 と同じ（`requirements.txt`）。
写真は Task 031 のもの（`.build/task031-photos/bookA-p8-9-zoom-b-a-S.png`、git の外）。

## 読み込み

`photo_period.py` は 085 の `table_tight` を読み（それが 085 の `tight`、084 の `table_overin`・`overin`、083 の `freeturn` を読む）、
031 の `measure_photographs.py` をファイルの場所を指して `task086_task031_photos` の名前で読む。
`long_silks.py` は 085 の `tight` を読み、そのあとで `overin.BUILD` を `.build/task086` に向け直す。
このフォルダのモジュール名（`photo_period`・`long_silks`）は、どれとも重ならない。

## 決めたこと（短く。詳しくは指示書の「結果」）

- **写真は 031 の手順そのもの**で測り直す（`photographs`）。031 の 1.614（S）と 2.023（Z-a）が出直すことを検査にした。
- **解の絵**は 085 と同じ（管を D の太さで、中央の2サイクルを解自身のねじれで繰り返し、横から平行投影）。変えたのは2つだけ:
  色を p.54 の配色（縦の対＝北と南の糸 0・1・4・5 が黄、横の対が橙）に、p.8 の S の写真の黄と橙で塗ったことと、
  幅を S の写真と同じ 235 px にしたこと（031 の手順は px で書いてある）。
- **解では 031 の `braidness`・`body` を使わない**（白地の絵は全部「糸」に見える）。紐は絵の真ん中の列に、横から見た輪郭の幅で立つので、
  全部の行をそのまま使う（082 の `read_band` と同じ）。帯の中心から ±22%、色の場 (R − B) / (R + B)、自己相関は 031 のまま。
- **031 の「面の一歩」は管の絵では見つからない**（縫い目が無い）。そのときは剪断しない（031 の `band_slope` が 0 を返す）。
  剪断しないもの、色の帯で剪断したものと3通りで周期を出し、差が 3% 未満であることを検査にした。
- **二段目**は 085 のやり方のまま（083 の `freeturn.load`、1手 8 面、1.1 倍ずつ）で、上限だけを 120 分にした（`load(limit=7200)`）。
  スレッドは 4（085 は 2）。キャッシュはこの task のもの（`.build/task086/cache/inside`）で、085 の 8S の段（16〜2 D）を写してから解く。

## コマンド

| コマンド | すること |
| --- | --- |
| `.build/task075/venv/bin/python Scripts/task086/photo_period.py [--no-pictures]` | 写真と解を測り、表・検査・`.build/task086/peek/compare-photo.png`（解かない） |
| `.build/task075/venv/bin/python Scripts/task086/long_silks.py run --lam 2 --n 10 --threads 4` | 二段目を1本（085 の段を写してから。上限 120 分） |
| `.build/task075/venv/bin/python Scripts/task086/long_silks.py report --lam 2 --n 10` | 時間切れのとき、止まった所（絹糸の太さ、めり込み、軸から 2 D を超えた絹糸の数） |

## ファイル

- `photo_period.py` — 031 の手順で写真と解（一段目、解けていれば二段目）を測る。表、検査、写真と並べた絵。
- `long_silks.py` — 二段目を1本、上限 120 分で解く。時間切れのときの様子。
