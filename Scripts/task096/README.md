# Task 096: 糸の太さを変えず、絹糸を 10 本から 19・37 本に増やす

指示書は `docs/tasks/096-more-silks.md`。製品コード（Swift）とは関係しない研究用の Python。
解く決まり（絹糸の長さの和が最小、重なり無し、曲げ無し、繰り返し、ねじの角は変数）と、点の持ち方は Task 095 のまま。
変えたのは 1 本の糸を表す絹糸の数だけで、糸の太さ D は同じ、絹糸の太さ d_f が D ÷ 外径(N) になる。
Task 075〜095 のスクリプトは読んで使う（書き換えない）。

## 入れ方

- Task 075 の venv（`.build/task075/venv`）をそのまま使う（`requirements.txt`）。
- C のコンパイラ（`/usr/bin/clang`、Xcode のコマンドラインツール）が要る。`kernel.c` は初めて読むときに `.build/task096/` へ組み立てられる。
- 出発点は Task 095 の解き（git の外、`.build/task095/runs/` の `maru2.4`・`yatsu2.75`・`hira2.5`）。

解き・ログ・絵は `.build/task096/` に出る（`runs/`、`logs/`、`peek/`）。

## 決めたこと（短く。詳しくは指示書の「結果」）

- **D の d_f**: 10 本 3.813、19 本 4.864、37 本 6.759。30 本を超える表は Task 081 の `packings.json`（Packomania）。
- **初めの形**: 095 の解いた絹糸 10 本から糸の芯を取り（長さの等分で平均、0.1 D でならす）、断面を芯に沿ってねじらずに運んで敷く。
  家に戻ったときに残る角は全長に均す。角には 360° の不定があるので、10 本の解で絹糸が芯のまわりに回る角に一番近いものを採る。
- **ねじらない束が八つ金剛の標準**（2026-12-15 に決定。`bundles.LEAST`）: 095 の 10 本の解は、束が 1 繰り返しに 317° 回っている
  （089 の敷き方から）。360° 引いた −43° が、いちばん回らない敷き方で、八つ金剛では何も言わなければこちらで敷く。糸どうしの巻き方は同じで、
  束の中だけが違う。解きの名前には `_least` が付く。`--no-least` で前の敷き方になる。丸源氏はどちらでも同じ。平源氏は 095 の回り方のまま（そちらの方が短い）。
- **太らせ方**: 芯どうしが当たらない太さ（D の 0.52〜0.69 倍）から 1.1 倍ずつ。点は初めから自由に動かす。
- **平源氏の横の糸**は 10 本のとき 7 本なので、同じ割合で 19 → 13 本、37 → 26 本。
- **C の核**: 重なりの力、巻き数、L-BFGS の 2 重の繰り返し、絵の下地だけを C にした。値は 095 の numpy 版と同じ（`check.py kernel`）。
- **八つ金剛の絵と W/T** は、087・089 の作りだと 19 本から 40 GB を超えるので、絵は C の下地から、W/T は重なりを数えずに出す
  （値は 095 の形と 19 本で前の作りと比べた）。
- **断面の和を揃えた λ**（`--lam`）: 10 本は外径の円を 54% しか埋めないが、19・37 本は 63〜64% 埋める。同じ D・同じ λ でも中身が 17% 多いので、
  断面の和の平方根で λ を揃えた解き（丸 2.6 D、八つ 2.98 D）も作る。

## コマンド

| コマンド | すること |
| --- | --- |
| `.build/task075/venv/bin/python Scripts/task096/check.py kernel` | C の核を 095 の numpy 版・093 の下地と突き合わせ、勾配を差分で確かめる |
| `.build/task075/venv/bin/python Scripts/task096/bundles.py` | 敷いた形の検査（閉じているか、重なり、N = 10 の解と糸どうし・束の中の巻き方が同じか） |
| `.build/task075/venv/bin/python Scripts/task096/solve.py maru2.4 37 [--lam 2.6] [--least / --no-least] [--threads 3] [--limit 3600]` | 1 本解く |
| `.build/task075/venv/bin/python Scripts/task096/check.py shapes` | 目のすぼまりの測りを、答えの分かる形で確かめる |
| `.build/task075/venv/bin/python Scripts/task096/check.py solves` | 解いた形のめり込みを別の作り（095 の `brute.py`）で確かめ、巻き方を敷いた形と比べる |
| `.build/task075/venv/bin/python Scripts/task096/eyes.py photo` | 写真の目（手でなぞった縁）のすぼまりと、なぞった線の確かめの絵 |
| `.build/task075/venv/bin/python Scripts/task096/eyes.py solves [組みの名前 …]` | 解いた形の目のすぼまり |
| `.build/task075/venv/bin/python Scripts/task096/maru.py [--pictures] [--runs …]` | 丸源氏の表・写真 a との比べ |
| `.build/task075/venv/bin/python Scripts/task096/yatsu.py [--runs …]` | 八つ金剛の表と検査 |
| `.build/task075/venv/bin/python Scripts/task096/yatsu.py --match --runs yatsu2.75_n10_least,yatsu2.75_n10_lam2.98_least,…` | 写真と合う λ（2 つの λ の解きのあいだをまっすぐ。軸のまわりの 8 方向から読む） |
| `.build/task075/venv/bin/python Scripts/task096/hira.py [--pictures] [--runs …]` | 平源氏の表・写真との比べ |
| `.build/task075/venv/bin/python Scripts/task096/draw.py yatsu` / `eyes` | 八つ金剛と写真の並べ絵 / 目の拡大。`twisted` を付けると、八つ金剛を前の敷き方で描く |

092 の `genji` と 094 の `maru_kit` は同じプロセスで読めないので、報告は組みごとに分けてある。

## ファイル

| ファイル | 中身 |
| --- | --- |
| `kernel.c`・`fast.py` | 095 の解き手の重い所を C にしたもの、太らせ方、絵の下地 |
| `bundles.py` | 芯を取り、新しい本数の束を敷く |
| `solve.py` | 1 本敷いて、太らせて、解く。外の繰り返しごとに保存する |
| `check.py` | 見なくてもできる確かめ |
| `eyes.py` | 目のすぼまり。写真も解いた形も同じ関数で測る |
| `draw.py` | 斜めの光の絵 |
| `maru.py`・`yatsu.py`・`hira.py` | 組みごとの表 |
| `requirements.txt` | 包みの版 |
