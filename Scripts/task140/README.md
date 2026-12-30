# Task 140: 十二金剛返し組を絹糸から解いて、アプリに載せる

指示書と結果は `docs/tasks/140-juni-kongo-gaeshi.md`。**`export/` が、この組みの正本である**（アプリへは `Scripts/task098/copy_sections.sh` が写す）。

作りは Task 137（十六金剛返し）と同じ: 半工程（S 6 段と持ち替え）だけを、終わりが始まりの鏡になる条件つきで解き、残りの半分はその鏡にする。違うのは手・鏡の軸・1段の長さ（1.85 D、Task 138 の `12A`）だけなので、解く道具と検査は 137・139 のものをそのまま読む。

| ファイル | すること |
| --- | --- |
| `hands.py` | 教科書 p.43 の手。1手ずつ台の上で回し、全部の糸が1工程で戻ること、図 [4]・[9] のスリット、鏡（スリット n → 24 − n）を確かめる |
| `base.py` | 137・139 の道具を、この手と `.build/task140/` に向けて読む。そのまま動かすと、継ぎ目・巻き方・勾配を確かめる |
| `read_photos.py` | 教科書 p.42 の頭の写真。返し目の所、1段 ÷ 幅、片道の段数。`marks` は読んだ目に輪を付けた絵 |
| `ends.py` | その写真の、どちらの端が天か（返し目の目の並びで） |
| `choose_colouring.py` | p.42「組みはじめ」の図の色を測り、S・Z の頁と比べる |
| `tubes.py` | 糸を1本の管とみて解く（5 → 3 D）。絹糸の始まりの形になる |
| `silks.py` | 絹糸で解く。`laid`（3 D）、`press`（2.6 → 2.2 → 1.85 D）、`loose`・`tight`（広げて・詰めて戻す）、`held 名前`（1段の角を 29.2° に保つ。139 の `turned.py`）、`on 名前`（途中で止めたものの続き）、`again 名前`（落ち着いた解をもう一度解く）、`table` |
| `judge.py` | 判定。`along`（返し目からの段ごとの太さ・切り口・角・空き）、`apart`（解どうしの隔たり）、`sides`・`beside`（絵、写真と並べる）、`others`・`back`（八つ・十六の返しと比べる。太さと断面、一様な形に戻るまでの段数）、`file`（書き出しを読んで） |
| `out.py` | 採った解を `export/` へ書く。`check` は書き出しだけを読んで確かめる（わざと壊したものが見つかることも） |

`.build/task075/venv/bin/python` で動かす。解は `.build/task140/runs/`、絵は `.build/task140/peek/`、頁の画像は `.build/task140/photo/`（どれも git の外。本のスキャンなので、git にもアプリにも入れない）。

```sh
P=.build/task075/venv/bin/python
$P Scripts/task140/hands.py; $P Scripts/task140/base.py                 # 合わせて1分ほど
$P Scripts/task140/tubes.py
$P Scripts/task140/silks.py laid --threads 5 && $P Scripts/task140/silks.py press --threads 5    # 32 分
$P Scripts/task140/silks.py loose --threads 3 & $P Scripts/task140/silks.py tight --threads 3 & wait
$P Scripts/task140/silks.py again silks_tight_lam1.85   # 採った解（silks_again_lam1.85）。3 分
$P Scripts/task140/silks.py table
$P Scripts/task140/judge.py along silks_again_lam1.85                   # 1解 16 秒
$P Scripts/task140/out.py && $P Scripts/task140/out.py check
sh Scripts/task098/copy_sections.sh && sh Scripts/task107/draw_pictures.sh
```
