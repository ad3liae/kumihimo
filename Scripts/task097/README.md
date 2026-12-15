# Task 097: アプリに載せる 4 組みを解き直し、アプリが読む形で書き出す

指示書と結果は `docs/tasks/097-export-for-app.md`、書き出した形の説明は `FORMAT.md`。研究用の Python で、製品コード（Swift）は読むだけである。
Task 075〜096 のスクリプトは読んで使う（書き換えない）。解く決まり（長さの和が最小、重なり無し、曲げ無し、点は 3 次元で自由、繰り返し）は Task 095、敷き方と C の核は Task 096 のまま。

**書き出したもの（`export/`）はコミットしてある。**読むだけなら `read.py` と numpy で足り、下の入れ方は要らない。

## 入れ方

- Task 075 の venv（`.build/task075/venv`）をそのまま使う（`requirements.txt`）。C のコンパイラ（`/usr/bin/clang`）が要る。
- 出発点は git の外にある: 081 の N = 19 の解（`.build/task081/cache/`）、090 の 8Z、095 の 10 本の解（`.build/task095/runs/`）。
- 写真は本のスキャンで、これも git の外にある（`draw.py` と `values.py` だけが読む）。

解き・ログ・絵は `.build/task097/` に出る（`starts/`、`runs/`、`logs/`、`peek/`）。

## 作り直す順

`P=.build/task075/venv/bin/python` として。

| コマンド | すること |
| --- | --- |
| `$P Scripts/task097/starts.py` | 095 に解の無い 2 つ（丸四つ組、8Z）の出発の区間を作る |
| `$P Scripts/task097/resolve.py laid` | 2 通りの敷き方で束がどれだけ回るか。解かない |
| `$P Scripts/task097/resolve.py solve <yotsu / yatsu / hira / maru / yatsuZ> <own / least> [--threads 3] [--limit 3600]` | 1 本解く（1.5〜4 分）。`own` は出発の解と同じ回り方、`least` は一番回らない敷き方 |
| `$P Scripts/task097/export.py layings` | 2 通りの Σℓ と、採った方 |
| `$P Scripts/task097/export.py` | 5 組みを `export/` に書く。同じ解からは同じバイトが出る |
| `$P Scripts/task097/read.py` | 書き出したファイルの中身 |
| `$P Scripts/task097/check.py <cords / numbers / mirror / sees / weight>` | 10 区間の紐の継ぎ目と重なり / 番号とアプリの手順表 / 鏡 / わざと壊したファイルに気づくか / 描く重さ |
| `$P Scripts/task097/app.py` | アプリの手順表（`BraidMethodCatalog.swift`）から、区間のあとの番号を出す |
| `$P Scripts/task097/values.py <yotsu / yatsu / hira / maru>` | 前の解と同じ測り方で並べる |
| `$P Scripts/task097/draw.py [id]` | 写真・前の解・書き出したファイルを並べた絵 |

## 気をつけること

- 092 の `genji`、094 の `maru_kit`、081・082 の `solve` は、同じプロセスで一緒に読めない。組みごと・仕事ごとにプロセスを分けてある。
- **丸四つ組だけ、運ぶ糸が紐の外を通る読み（078〜081）の解である。**ほかの 4 つは内を通る読み（084）。`app.py` の `READING` に書いてある。
- `export.py` は、落ち着いた解（`done` が `settled`）だけから選ぶ。
