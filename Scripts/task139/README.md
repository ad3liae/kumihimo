# Task 139: 十六金剛 S・Z・返しと十二金剛 S・Z を、測り直した形に差し替える

指示書と結果は `docs/tasks/139-kongo-reshape-app.md`。**`export/` が、この5つの組みの正本である**（`Scripts/task129/export/`・`task130/export/`・`task137/export/` は前の形の記録で、もう写さない）。

S・Z の形は Task 138 で解いたもの（十六は `16B19`、十二は `12A`）。返しだけを、ここで解いた: Task 137 の解から、1段を 2.13 D に詰め、一様な所の1段の角を 19.0° に保つ。

| ファイル | すること |
| --- | --- |
| `turned.py` | **1段の角を保つ条件**と、角の読み方。返し目の前後 1段ずつの糸を、S の両端で逆向きに、紐のまわりへ弱く押す（ねじる力を1組だけ足す）。間の4段には何も触らない。そのまま動かすと、読み方と勾配を確かめる（1分ほど） |
| `base139.py` | Task 137 の道具を、出し先を `.build/task139/` にして読む |
| `silks.py` | 返しを解く。`step`（137 の形から詰める）、`loose`・`tight`（広げて・詰めて戻す）、`free`（角を保たない）、`let-go`（137 の解をねじってから放す）、`on 名前`（途中で止めたものの続き）、`table` |
| `judge.py` | 返しの判定。`along`（返し目から1段ずつ離れた所の幅・切り口・帯の傾き・角）、`apart`（解どうしの隔たり）、`beside`・`close`（写真と並べる）、`file`（書き出しを読んで） |
| `out.py` | `129`・`130`・`137` の書き手と検査を、新しい解と `export/` に向けて動かす。`check` は書き出しだけを読む（壊したファイルが見つかることも確かめる）。`before` は前の書き出しとの比べ |
| `shoot139.sh`、`pictures.py` | 替える前と後のアプリを撮る。`same` は変えていない組みの画素の比べ、`beside` は前と後を並べた絵、`photo` は本の写真とも並べた絵 |

`.build/task075/venv/bin/python` で動かす。解は `.build/task139/runs/`、絵は `.build/task139/peek/`、撮ったものは `.build/task139/shots/`（どれも git の外。写真は本のスキャンなので、git にもアプリにも入れない）。

```sh
P=.build/task075/venv/bin/python
$P Scripts/task139/turned.py
$P Scripts/task139/silks.py step --threads 3                           # 1本の限りは 75 分
$P Scripts/task139/silks.py loose --threads 2 & $P Scripts/task139/silks.py tight --threads 2 & wait
$P Scripts/task139/silks.py free --threads 2; $P Scripts/task139/silks.py table
$P Scripts/task139/judge.py along silks_step_lam2.13                   # 1解 40 秒ほど
$P Scripts/task139/out.py 129; $P Scripts/task139/out.py 130; $P Scripts/task139/out.py 137
$P Scripts/task139/out.py 129 check; $P Scripts/task139/out.py 130 check; $P Scripts/task139/out.py 137 check
sh Scripts/task098/copy_sections.sh && sh Scripts/task107/draw_pictures.sh
```
