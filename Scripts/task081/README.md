# Task 081: 丸四つ組を、節を細かく・絹糸を多くして解き直す

指示書は `docs/tasks/081-maru-yotsu-finer-and-more-silks.md`。製品コード（Swift）とは関係しない研究用の Python。
Task 078 の解き方（`Scripts/task078/`）・079 の写し方（`Scripts/task079/handedness.py`）・080 の読み方（`Scripts/task080/`）を
読んで使う（書き換えない）。

## 入れ方

Task 075 の venv（`.build/task075/venv`）をそのまま使う。足りない包みは無い（`requirements.txt` は 080 と同じ）。

## 決めたこと（短く。詳しくは指示書の「結果」）

- **向きの既定は `text`**（教科書 p.52 の本文。上から見て縦の対が時計回り、横の対が反時計回り。078 の `MARU_YOTSU`）。
  `photo`（写真 b の向き）は 079 の `mirror` で写すだけで、解かない。
- **比べる写真の既定は、教科書 p.52 の頁頭の写真**（`.build/task080/pages/textbook-p052-r600-*.png`、縦の対が緑・横の対が紫）。
  レシピ本の写真 b は、`photo` に写した値と並べるときだけ使う。
- **D は変えない**。絹糸を増やすと絹糸が細くなる（d_f = D / R(N)、R は最密円充填の比）。コードの中は 075〜080 と同じく d_f = 1。
- **N = 37・61 の端**は Packomania の既知の最良（2026-12-13 に読んだ。`packings.py`・`packings.json`）。N ≤ 30 は 075 の表のまま。
- **一段目（管）は 078 の N = 10 の解を読む**。管の単位では N によらない（`check.py` の [1]）。面は 1手 24（078 と同じ 192 面）。
- **二段目の面**: s = d_f は 078 と同じ（`stations_of(braid, 6)`）。**s = 0.5 d_f はそのちょうど2倍**（`silks.silk_stations`）。
- **二段目の解き方は 078 のまま**（`lay_on_paths`・`growth_of`・076 の回の進め方・`Jammed`）。足したのは2つで、どちらも行き先を変えない:
  - **時間の上限**（二段目 45 分）。越えたら止めて `.timeout.npz` に途中を残し、表に「時間切れ」と書く。
    上限の前に手で止めた行は、キャッシュの横に `.stopped.txt`（理由を手で書く）を置くと、表に「時間切れ」と出る。
  - **近い組を4つに切って、スレッドで並べて測る**（`--threads`）。切り方と足す順はスレッドの数によらないので、数も同じ（`check.py` の [2]）。

## コマンド

| コマンド | すること | 時間 |
| --- | --- | --- |
| `.build/task075/venv/bin/python Scripts/task081/solve.py one --n 19 --lam 3 [--s 0.5] [--threads 2]` | 1行を解いて `.build/task081/cache/` に置く（回ごとの記録は `.build/task081/logs/`） | 二段目 8〜30 分（下） |
| `.build/task075/venv/bin/python Scripts/task081/solve.py rows --rows 10:0.5:2,19:1:2 --jobs 2 --threads 1` | 何行かを別々のプロセスで（`--rows` を省くと表の全行） | |
| `.build/task075/venv/bin/python Scripts/task081/measure.py` | 表（解かない。キャッシュを読み、解の絵に 080 の読みを掛ける） | 約 10 秒 |
| `.build/task075/venv/bin/python Scripts/task081/sheets.py` | 比較図2枚を `.build/task081/sheets/` に（off_screen） | 約 10 秒 |
| `.build/task075/venv/bin/python Scripts/task081/check.py` | 自己検査（解かない）。通れば終了コード 0 | 約 10 秒 |

二段目の時間（2026-12-13〜14、Apple M1。いくつか並べて走らせたので単独の時間ではない。詳しくは指示書の結果 8.）:

| 行 | スレッド | 二段目 |
| --- | --- | --- |
| N = 10・s = 0.5・λ = 2・3・4 D | 1・2・1 | 1027・497・748 秒 |
| N = 19・λ = 2・3・4 D | 1・2・1 | 1512・560・1148 秒 |
| N = 37・λ = 3・4 D | 2・4 | 1739・1058 秒 |
| N = 37・λ = 2 D | 4 | 31 分で手で止めた（重なり 3.4e-2 d_f から下がらない。`.stopped.txt`） |
| N = 37・s = 0.5・λ = 3 D | 4 | 1633 秒 |
| N = 61・λ = 3 D | 4 | 45 分の上限で時間切れ（2751 秒。14 回目で重なり 5.5e-4 d_f。`.timeout.npz`） |

**解き方を変えたら `.build/task081/cache/` を消すこと。**ファイル名は入力（N・λ・c・s・二段それぞれの面の数）だけで決まる。

## ファイル

- `packings.py`・`packings.json` — N = 37・61 の最密円充填（Packomania の座標を直径 1 の円にしたもの）。
- `silks.py` — どの N の束でも作る段（078 の `strands.Bundle` を継ぐ）、`make_braid`、二段それぞれの面。
- `solve.py` — 078 の二段の解き（一段目を読み、二段目に時間の上限）とキャッシュ。
- `measure.py` — 表・写真との比べ・行ごとの検査。教科書の写真の 1サイクル ÷ 紐幅（`textbook_period`、054 の読み）。
- `sheets.py` — 比較図。
- `check.py` — 自己検査。
